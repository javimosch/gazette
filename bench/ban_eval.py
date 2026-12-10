#!/usr/bin/env python3
"""ban_eval.py CSV gazette|addok BASE_URL [SEED] [--misses]: the same seeded questions to either engine.
Tune on one seed (7 is the default), report another."""
import csv, json, random, sys, unicodedata, urllib.parse, urllib.request

def fold(s):
    s = unicodedata.normalize("NFD", s.lower())
    return " ".join("".join(c if c.isalnum() else " " for c in s if not unicodedata.combining(c)).split())

path, engine, base = sys.argv[1:4]
rows = [r for r in csv.DictReader(open(path, encoding="utf-8"), delimiter=";")
        if r["numero"] not in ("", "0", "99999") and len(r["nom_voie"]) > 6]
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 7)
SHORT = {"Avenue": "av", "Boulevard": "bd", "Chemin": "ch", "Impasse": "imp", "Route": "rte", "Place": "pl", "Rue": "r"}

def typo(s):
    i = rng.randrange(len(s) // 2, len(s) - 1)
    return s[:i] + s[i + 1] + s[i] + s[i + 2:]

def ask(kind, r):
    num, way, town, code = r["numero"] + r["rep"], r["nom_voie"], r["nom_commune"], r["code_postal"]
    if kind == "full": return f"{num} {way} {code} {town}"
    if kind == "no_postcode": return f"{num} {way} {town}"
    if kind == "street": return f"{way} {town}"
    if kind == "typo": return f"{num} {typo(way)} {town}"
    if kind == "short":
        first, _, rest = way.partition(" ")
        return f"{num} {SHORT[first]} {rest} {town}" if first in SHORT else None
    if kind == "prefix": return f"{num} {way} {town[:max(3, len(town) - 3)]}"

total = [0, 0, 0]
for kind in ["full", "no_postcode", "street", "typo", "short", "prefix"]:
    done = top1 = top5 = 0
    for r in rng.sample(rows, len(rows)):
        if done == 60: break
        q = ask(kind, r)
        if q is None: continue
        done += 1
        route = "/api" if engine == "gazette" else "/search"
        with urllib.request.urlopen(base + route + "?" + urllib.parse.urlencode({"q": q, "limit": 5}), timeout=60) as f:
            found = [x["properties"] for x in json.load(f)["features"]]
        def right(p):
            street = p.get("street") or p.get("name", "")
            if fold(street) != fold(r["nom_voie"]) or fold(p.get("city", "")) != fold(r["nom_commune"]):
                return False
            return kind == "street" or fold(p.get("housenumber", "")).replace(" ", "") == fold(r["numero"] + r["rep"]).replace(" ", "")
        hits = [right(p) for p in found]
        top1 += bool(hits[:1] and hits[0]); top5 += any(hits)
        if "--misses" in sys.argv and not any(hits[:1]):
            got = [(p.get("street") or p.get("name"), p.get("housenumber"), p.get("city")) for p in found[:2]]
            print("  miss", kind, repr(q), "->", got, file=sys.stderr)
    print(f"{kind:12s} top1 {100*top1/done:5.1f}%  top5 {100*top5/done:5.1f}%  n={done}")
    total = [total[0] + done, total[1] + top1, total[2] + top5]
print(f"{'ALL':12s} top1 {100*total[1]/total[0]:5.1f}%  top5 {100*total[2]/total[0]:5.1f}%  n={total[0]}")
