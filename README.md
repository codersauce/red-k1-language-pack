# K1 for Red

This language pack adds syntax highlighting, `//` comments and two-space
indentation for `.k1` files in [Red](https://github.com/codersauce/red).
It includes its own [Tree-sitter grammar](grammar.js). Highlighting works
without the K1 compiler or language server.

## Install

Use a persistent directory for the pack. Red loads a local package from
that directory each time it starts.

- **Prebuilt archive** — Extract the archive for your operating system and
  CPU. Open the directory containing `red-plugin.toml`.
- **Source checkout** — From the repository root, run `./build-grammar.sh`.
  You need a C compiler and the Tree-sitter CLI. The build uses the CLI's
  native JavaScript runtime and needs no network access. Tested with
  Tree-sitter 0.27.2 on Apple Silicon.

Install from the pack directory with a Red build that supports host API
`^0.12.0` (tested with Red 0.16.3).

```sh
red plugin install --path .
```

The grammar is native code. If you trust this build, approve it and try
the example.

```sh
red language trust k1
red example/main.k1
```

Use `:syntax` in Red to check the active highlighter. Rebuilding or replacing
`grammars/k1.so` can change its digest. Review the new build before approving
it again. Red's GitHub source installer does not run the build script.

## Language server

For hover, go-to-definition and diagnostics, put the directory containing
`k1lsp` from your [K1 toolchain](https://github.com/kolemannix/k1) on `PATH`
before starting Red. The pack uses `build.k1` to locate the project root.
Try `K` and `gd` on the call to `greet` in [the example](example/main.k1).
The pack does not configure a formatter.

## Development

The grammar recognizes declarations, calls, type parameters, records, variants,
directives and string interpolation. For example, it distinguishes a namespace
path like `i64/from-string` from division like `n / 2`. It leaves macro expansion
and type checking to K1.

Rebuild after editing the grammar. Set `TREE_SITTER` to select a specific
Tree-sitter executable. The tests use Python 3.11 or later and its standard
library.

```sh
./build-grammar.sh
python3 tests/check.py
```

Run `python3 tests/check.py --red red` to also install and approve the grammar
in a temporary profile, check file detection and run the indentation cases.
Use `k1 test example/main.k1` to run the example's K1 test.

## Remove

```sh
red language untrust k1
red plugin remove k1-language
```
