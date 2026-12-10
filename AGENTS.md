# gazette: notes for agents

Geocoder written in machin (MFL). `machin guide` documents the language.

    sh build.sh                    # needs machin >= 0.151
    ./gazette guide

Layout: `src/build.src` (dump -> sections), `src/store.src` (raw-memory vectors,
maps, string pool), `src/search.src` (lookup, scoring, reverse), `src/api.src`
(Photon API), `src/daemon.src`, `src/areas.src` (add, countries), `src/doc.src`
(guide, help-json), `bench/` (question sets, size and latency scripts).

Rules:

- The builder keeps persistent data in raw buffers and frees temporaries with
  `arena {}` per line. Appending to a slice inside that loop reintroduces
  gigabytes of retained memory.
- A change meant only to speed up search must give identical results:
  `sh bench/latency.sh OLD NEW DATA_DIR WORK_DIR`.
- Score changes: `bench/eval.py`, tune on one seed, report another.
- Update `guide` and `help-json` in the same change as the feature.
