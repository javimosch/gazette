#!/usr/bin/env python3
"""Question set sampled from a Photon dump, scored on gazette and optionally Photon.

  zstd -dc dump.jsonl.zst | python3 -I eval.py make SEED > q.json
  python3 -I eval.py gazette BIN IDX q.json [--misses]
  python3 -I eval.py photon q.json answers.json      # public API, 1 request/s
"""
import json, math, random, subprocess, sys, time, urllib.parse, urllib.request

N = 60
AT_BBOX = "9.5,46.3,17.2,49.1"
NOT_STREETS = {"bus_stop", "platform", "services", "rest_area", "elevator"}


def make(seed):
    rng = random.Random(seed)
    pools = {k: [] for k in ("street", "address", "poi", "typo", "prefix", "reverse")}
    seen = {k: 0 for k in pools}

    def offer(kind, item):  # reservoir sample
        seen[kind] += 1
        if len(pools[kind]) < N:
            pools[kind].append(item)
        else:
            j = rng.randrange(seen[kind])
            if j < N:
                pools[kind][j] = item

    for line in sys.stdin:
        if '"type":"Place"' not in line:
            continue
        p = json.loads(line)["content"][0]
        a = p.get("address", {})
        city, name = a.get("city"), p.get("name", {}).get("name")
        c = p.get("centroid")
        if not city or not c:
            continue
        base = {"lat": c[1], "lon": c[0]}
        hn, street = p.get("housenumber"), a.get("street")
        if hn and street:
            offer("address", dict(base, q=f"{street} {hn} {city}", tol=100))
            offer("reverse", dict(base, tol=50))
        if not name:
            continue
        if p["osm_key"] == "highway" and p["osm_value"] not in NOT_STREETS:
            street_q = dict(base, name=name, tol=1500)
            offer("street", dict(street_q, q=f"{name} {city}"))
            if len(name) >= 7:
                offer("typo", dict(street_q, q=f"{name} {city}"))
                offer("prefix", dict(street_q, q=f"{city} {name[:max(5, len(name) * 2 // 3)]}"))
        elif p["osm_key"] in ("amenity", "tourism", "shop", "leisure", "historic"):
            offer("poi", dict(base, q=f"{name} {city}", name=name, tol=300))

    for item in pools["typo"]:  # one edit inside the street name
        q = item["q"]
        i = rng.randrange(1, len(item["name"]) - 2)
        op = rng.choice(("swap", "drop", "double"))
        if op == "swap":
            q = q[:i] + q[i + 1] + q[i] + q[i + 2:]
        elif op == "drop":
            q = q[:i] + q[i + 1:]
        else:
            q = q[:i] + q[i] + q[i:]
        item["q"] = q
    json.dump([dict(x, kind=k) for k, v in pools.items() for x in v], sys.stdout, ensure_ascii=False)


def metres(a, b, c, d):
    return math.hypot((a - c) * 111320, (b - d) * 111320 * math.cos(math.radians(a)))


def good(q, hit):
    """hit = (name, lat, lon) or None"""
    if hit is None or metres(q["lat"], q["lon"], hit[1], hit[2]) > q["tol"]:
        return False
    return "name" not in q or hit[0].casefold() == q["name"].casefold()


def report(questions, answers, misses=False):
    kinds, total = {}, [0, 0, 0]
    for q, hits in zip(questions, answers):
        row = kinds.setdefault(q["kind"], [0, 0, 0])
        first = good(q, hits[0] if hits else None)
        any5 = any(good(q, h) for h in hits[:5])
        for t in (row, total):
            t[0] += first
            t[1] += any5
            t[2] += 1
        if misses and not first:
            print("MISS", q["kind"], q.get("q", (q["lat"], q["lon"])), "->", hits[0] if hits else None, file=sys.stderr)
    for k, (a, b, n) in list(kinds.items()) + [("ALL", total)]:
        print(f"{k:8} top1 {100 * a / n:5.1f}%  top5 {100 * b / n:5.1f}%  n={n}")


def gazette(binary, idx, path, misses):
    qs = json.load(open(path))
    lines = "".join((f"reverse\t{q['lat']}\t{q['lon']}" if q["kind"] == "reverse" else q["q"]) + "\n" for q in qs)
    out = subprocess.run([binary, "batch", idx], input=lines, capture_output=True, text=True, timeout=240, check=True)
    res = [json.loads(l) for l in out.stdout.splitlines()]
    assert len(res) == len(qs), (len(res), len(qs))
    report(qs, [[(h["name"], h["lat"], h["lon"]) for h in r["results"]] for r in res], misses)
    ms = sorted(r["ms"] for r in res)
    print(f"query ms: median {ms[len(ms) // 2]}  p95 {ms[len(ms) * 95 // 100]}  max {ms[-1]}")


def photon(path, save):
    qs, answers = json.load(open(path)), []
    for q in qs:
        if q["kind"] == "reverse":
            url = "https://photon.komoot.io/reverse?" + urllib.parse.urlencode({"lat": q["lat"], "lon": q["lon"], "limit": 5})
        else:
            url = "https://photon.komoot.io/api?" + urllib.parse.urlencode({"q": q["q"], "limit": 5, "bbox": AT_BBOX})
        req = urllib.request.Request(url, headers={"User-Agent": "geocoder-bench"})
        feats = json.load(urllib.request.urlopen(req, timeout=20))["features"]
        answers.append([(f["properties"].get("name", ""), f["geometry"]["coordinates"][1], f["geometry"]["coordinates"][0]) for f in feats])
        time.sleep(1)
    json.dump(answers, open(save, "w"))
    report(qs, answers)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "make":
        make(int(sys.argv[2]))
    elif cmd == "gazette":
        gazette(sys.argv[2], sys.argv[3], sys.argv[4], "--misses" in sys.argv)
    else:
        photon(sys.argv[2], sys.argv[3])
