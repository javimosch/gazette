#!/usr/bin/env python3
"""BAN address CSV on stdin -> the Photon dump lines gazette builds from."""
import csv, json, sys

def place(**kw):
    print(json.dumps({"type": "Place", "content": [kw]}, ensure_ascii=False, separators=(",", ":")))

towns = {}
for n, r in enumerate(csv.DictReader(sys.stdin, delimiter=";"), 1):
    lon, lat = float(r["lon"]), float(r["lat"])
    town, code = r["nom_commune"], r["code_postal"]
    t = towns.setdefault((town, code), [0.0, 0.0, 0])
    t[0] += lon; t[1] += lat; t[2] += 1
    if r["numero"] in ("", "0", "99999"):
        continue
    place(object_type="N", object_id=n, osm_key="place", osm_value="house", address_type="house",
          housenumber=r["numero"] + r["rep"], postcode=code, country_code="fr",
          address={"city": town, "street": r["nom_voie"]}, centroid=[lon, lat])
for i, ((town, code), (lon, lat, count)) in enumerate(towns.items(), 1):
    place(object_type="R", object_id=i, osm_key="place", osm_value="village", address_type="city",
          importance=min(0.6, 0.2 + count / 100000), postcode=code, country_code="fr",
          name={"name": town}, address={}, centroid=[lon / count, lat / count])
