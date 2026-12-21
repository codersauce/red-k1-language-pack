#!/bin/sh
set -eu
unset NO_COLOR

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ts=${TREE_SITTER:-tree-sitter}
if ! command -v "$ts" >/dev/null 2>&1; then
    echo "Install Tree-sitter CLI 0.27.2 or set TREE_SITTER to its path." >&2
    exit 1
fi
case $ts in
    /*) ;;
    */*) ts=$PWD/$ts ;;
esac

# Keep generated C out of the checkout and replace the live library only
# after the sample parses and both Red queries compile against this build.
pack="$root/dist/k1"
mkdir -p "$pack/grammars" "$pack/queries"
work=$(mktemp -d "$pack/.build.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM
cp "$root/grammar.js" "$root/tree-sitter.json" "$work/"
(
    cd "$work"
    "$ts" generate --abi 15 --js-runtime native
    "$ts" build --output "$work/k1.so" .
    "$ts" parse --quiet --lib-path "$work/k1.so" --lang-name k1 "$root/example/main.k1"
    for query in highlights indents; do
        "$ts" query --quiet --lib-path "$work/k1.so" --lang-name k1 \
            "$root/queries/$query.scm" "$root/example/main.k1"
    done
)
# Red resolves a GitHub release URL even for --path installs. Give local
# builds their own manifest so testing never downloads a published binary.
grep -q '^# Native artifacts ' "$root/red-plugin.toml"
sed '/^# Native artifacts /,$d' "$root/red-plugin.toml" > "$work/red-plugin.toml"
printf '%s\n' 'path = "grammars/k1.so"' >> "$work/red-plugin.toml"
cp "$root/queries/highlights.scm" "$root/queries/indents.scm" "$pack/queries/"
cp "$root/LICENSE" "$root/THIRD_PARTY_NOTICES.md" "$root/red-tools.toml" "$pack/"
mv -f "$work/k1.so" "$pack/grammars/k1.so"
mv -f "$work/red-plugin.toml" "$pack/red-plugin.toml"
printf 'Built local package at %s\n' "$pack"
