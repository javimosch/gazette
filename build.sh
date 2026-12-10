#!/bin/sh
set -e
cd "$(dirname "$0")"
machin encode framework/machweb.src src/*.src > gazette.mfl
machin build gazette.mfl -o gazette
