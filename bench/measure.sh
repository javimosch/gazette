#!/bin/sh
# Size of each index section: raw, zstd as one stream, and zstd in independent
# 16 KiB blocks with a trained dictionary. Temp files stay under the work dir.
set -e
idx=$1
tmp=$2
printf 'section\traw\tzstd_stream\tzstd_16k_dict\n'
for f in "$idx"/*; do
  n=$(basename "$f")
  raw=$(stat -c%s "$f")
  stream=$(zstd -19 -q -c "$f" | wc -c)
  work=$(mktemp -d -p "$tmp")
  mkdir "$work/b"
  split -b 16384 -a 6 "$f" "$work/b/"
  dict=""
  extra=0
  if zstd --train -q -r "$work/b" -o "$work/dict" 2>/dev/null; then
    dict="-D $work/dict"
    extra=$(stat -c%s "$work/dict")
  fi
  blocks=$(for b in "$work"/b/*; do zstd -19 -q -c $dict "$b" | wc -c; done | awk '{s+=$1} END{print s}')
  printf '%s\t%s\t%s\t%s\n' "$n" "$raw" "$stream" "$((blocks + extra))"
done
