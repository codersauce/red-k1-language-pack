# K1 for Red

This language pack adds syntax highlighting, `//` comments and two-space
indentation for `.k1` files in [Red](https://github.com/codersauce/red).
It includes its own [Tree-sitter grammar](grammar.js). Highlighting works
without the K1 compiler or language server.

## Install from GitHub

Use Red with host API `^0.12.0` (tested with Red 0.16.3). The grammar runs
native code inside Red. If you trust this [release](https://github.com/codersauce/red-k1-language-pack/releases),
install and approve it in one step.

```sh
red plugin install codersauce/red-k1-language-pack --trust-native-grammars
```

Red downloads the grammar for your platform and verifies the SHA-256 digest
in `red-plugin.toml`. Releases cover Apple Silicon and Intel Macs, Linux x86-64
with glibc, and Windows x86-64. To pin a release, append its tag to the
repository name, for example `codersauce/red-k1-language-pack@v0.1.0`.

Red builds with interactive grammar approval let you omit the flag at the
terminal. Use `--no-trust-native-grammars` on those builds to inspect the
package first. On Red 0.16.3, omit the trust flag to defer approval.

Use `:syntax` to check the highlighter. Review a new grammar before approving
it again after an update.

## Build and install locally

From the repository root, run these commands with a C compiler and
Tree-sitter CLI 0.27.2. The build uses the CLI's native JavaScript runtime
and needs no network access.

```sh
./build-grammar.sh
red plugin install --path ./dist/k1 --trust-native-grammars
```

Use the trust flag only for a build you trust. Keep `dist/k1` in place.
It contains the local manifest, tool metadata and library. Try `red example/main.k1`.

## Language server

On Red builds with language tools, use `red language tools k1` to inspect
the server. [red-tools.toml](red-tools.toml) pins official K1 bundles for
Apple Silicon and Linux x86-64, with separate archive and executable hashes.
The shell build and grammar approval do not install the language server.

Older Red builds ignore this file. Put the directory containing
`k1lsp` from your [K1 toolchain](https://github.com/kolemannix/k1) on `PATH`
before starting Red, or set `command` and `root_markers = ["build.k1"]` under
`[lsp.servers.k1]` in your Red config. Keep the toolchain intact so the
server can find its modules. The pack uses `build.k1` to locate the project root.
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

For a server update, check the release, both hashes, the executable paths
and the modules in each bundle. Test initialization on the target hosts and
update `red-tools.toml`. It ships at the same Git revision as the pack.
The pack and the toolchain have independent version numbers. The build jobs
run `python3 tests/check_bundle.py <target>` to check the published archive
and server bytes without executing the server.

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
