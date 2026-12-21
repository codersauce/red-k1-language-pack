"""Check the built K1 grammar and optionally exercise an installed Red binary."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "dist/k1"
SAMPLE = ROOT / "example/main.k1"
CAPTURE = re.compile(
    r"capture: \d+ - ([\w.-]+), start: \((\d+), (\d+)\), end: \((\d+), (\d+)\)"
)


def check_highlights():
    if not (PACK / "red-plugin.toml").is_file():
        raise SystemExit("Run ./build-grammar.sh first.")
    if (PACK / "red-tools.toml").read_bytes() != (ROOT / "red-tools.toml").read_bytes():
        raise SystemExit("Local package has stale K1 tool metadata. Run ./build-grammar.sh.")
    manifest = tomllib.loads((PACK / "red-plugin.toml").read_text(encoding="utf-8"))
    grammar = manifest["languages"]["k1"]["grammar"]
    expected = tomllib.loads((ROOT / "tests/highlights.toml").read_text(encoding="utf-8"))
    library = PACK / grammar["path"]
    if not library.is_file():
        raise SystemExit("Run ./build-grammar.sh first.")

    # Tree-sitter uses byte columns. Read the actual source ranges even for
    # multiline captures, whose text spans several lines of CLI output.
    source = SAMPLE.read_bytes()
    starts = [0] + [m.end() for m in re.finditer(b"\n", source)]
    captures = set()
    for query in grammar["highlights"]:
        output = subprocess.check_output(
            [os.environ.get("TREE_SITTER", "tree-sitter"), "query", "--captures",
             "--lib-path", library, "--lang-name", "k1", PACK / query, SAMPLE],
            encoding="utf-8",
        )
        for name, row, col, end_row, end_col in CAPTURE.findall(output):
            start = starts[int(row)] + int(col)
            end = starts[int(end_row)] + int(end_col)
            captures.add((name, source[start:end], start))

    missing = set(expected["required_captures"]) - {name for name, _, _ in captures}
    if missing:
        raise SystemExit(f"Missing highlight scopes: {sorted(missing)}")
    cases = expected["capture_assertions"]
    for case in cases:
        text = case["text"].encode()
        position = None
        if "row" in case:
            position = starts[case["row"]] + case["column"]
            if not source.startswith(text, position):
                raise SystemExit(f"Stale sample position: {case}")
        found = any(
            name == case["capture"] and content == text and (position is None or position == start)
            for name, content, start in captures
        )
        if found != case.get("must_exist", True):
            raise SystemExit(f"Highlight assertion failed: {case}")
    print(f"Passed {len(cases)} highlight assertions")


def check_red(binary):
    # Red installs local packages in place. Keep all registration and native
    # grammar approvals inside this test's disposable home.
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        for key in ("CONFIG", "CACHE", "DATA", "STATE"):
            env[f"XDG_{key}_HOME"] = str(Path(home) / key.lower())

        def red(*args):
            return subprocess.check_output([binary, *args], cwd=home, env=env, text=True)

        red("plugin", "install", "--path", PACK)
        red("language", "trust", "k1")
        red("--check-config")
        result = json.loads(red("language", "detect", "--json", SAMPLE))
        if result["filetype"] != "k1" or result["highlighter"] != "k1":
            raise SystemExit(f"Unexpected language detection: {result}")
        print(red("language", "check-indent", ROOT / "tests/indent.json").strip())


if __name__ == "__main__":
    os.environ.pop("NO_COLOR", None)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--red", help="Red executable for isolated installation and indentation tests")
    args = parser.parse_args()
    check_highlights()
    if args.red:
        check_red(str(Path(args.red).resolve()) if os.path.dirname(args.red) else args.red)
