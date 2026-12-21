# K1 for Red

This language pack adds syntax highlighting, `//` comments and two-space
indentation for `.k1` files in [Red](https://github.com/codersauce/red).
It includes its own [Tree-sitter grammar](grammar.js). Highlighting works
without the K1 compiler or language server.

## Install from GitHub

Use Red with host API `^0.12.0` (tested with Red 0.16.3). Once the
[first release](https://github.com/codersauce/red-k1-language-pack/releases)
is published, install the pack with this command.

```sh
red plugin install codersauce/red-k1-language-pack
```

Red downloads the grammar for your platform and verifies the SHA-256 digest
in `red-plugin.toml`. Releases cover Apple Silicon and Intel Macs, Linux x86-64
with glibc, and Windows x86-64. To pin a release, append its tag to the
repository name, for example `codersauce/red-k1-language-pack@v0.1.0`.

The grammar runs native code. If you trust the downloaded build, approve
those bytes and open a K1 file.

```sh
red language trust k1
red main.k1
```

Use `:syntax` to check the highlighter. Review a new grammar before approving
it again after an update.

## Build and install locally

From the repository root, run these commands with a C compiler and
Tree-sitter CLI 0.27.2. The build uses the CLI's native JavaScript runtime
and needs no network access.

```sh
./build-grammar.sh
red plugin install --path ./dist/k1
```

Keep `dist/k1` in place. It has its own local manifest so Red uses the library
you built. If you trust it, run `red language trust k1` and try
`red example/main.k1`.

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
python3 -m unittest discover -s tests
```

Run `python3 tests/check.py --red red` to also install and approve the grammar
in a temporary profile, check file detection and run the indentation cases.
Use `k1 test example/main.k1` to run the example's K1 test.

## Release

For the first release, push the workflow and the updated manifest to `main`.
For subsequent releases, bump `plugin.version` in `red-plugin.toml` and push
the change to `main`. Leave the generated section at the end of that file.
The workflow also supports manual runs from `main` for an unpublished version.

Each runner builds and tests its own library. After all four pass, the
workflow tags a commit containing the new URLs and digests, publishes the
libraries and `SHA256SUMS`, then downloads and verifies them before advancing
`main`. Pull the release commit with `git pull --ff-only` before starting
the next change. If the tag already exists, the workflow will not replace it.

## Remove

```sh
red language untrust k1
red plugin remove k1-language
```
