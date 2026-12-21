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
mkdir -p "$root/grammars"
work=$(mktemp -d "$root/grammars/.build.XXXXXXXX")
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
mv -f "$work/k1.so" "$root/grammars/k1.so"
printf 'Built %s/grammars/k1.so\n' "$root"
