#!/bin/sh
# Runs the same queries on two binaries: timings, and whether the results differ.
# usage: latency.sh OLD NEW DATA_DIR WORK_DIR
q="$4/latency.q"
printf '%s\n' hauptstrasse "hauptstrasse 5 berlin" berlin "münchen marienplatz 1" "bahnhofstr hamburg" geneva "bahnhofstrasse 1 zürich" "getreidegasse 9 salzburg" "schulstrasse" "am sportplatz" > "$q"
for b in "$1" "$2"; do
  "$b" batch "$3" < "$q" > "$4/latency.$(basename "$b").out"
  echo "$(basename "$b") ms: $(grep -o '"ms":[0-9]*' "$4/latency.$(basename "$b").out" | cut -d: -f2 | tr '\n' ' ')"
done
a="$4/latency.$(basename "$1").res"; c="$4/latency.$(basename "$2").res"
sed 's/"ms":[0-9]*,//' "$4/latency.$(basename "$1").out" > "$a"
sed 's/"ms":[0-9]*,//' "$4/latency.$(basename "$2").out" > "$c"
if cmp -s "$a" "$c"; then echo "results identical"; else echo "results differ on lines: $(cmp "$a" "$c" | head -1)"; fi
