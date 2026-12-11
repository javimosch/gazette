<p align="center"><img src="docs/icon.svg" width="112" alt="gazette: a map pin over a grid"></p>

# gazette

[Website](https://javimosch.github.io/gazette/) · [Live demo, France](https://demo.gazette.intrane.fr/)

A small geocoder you run yourself: address and place search over OpenStreetMap,
with a Photon-compatible HTTP API, in one binary. Written in
[machin](https://github.com/javimosch/machin).

Install only the countries your product needs.

## Quick start

Linux, with `curl`, `zstd` and `bash`. Building needs machin 0.151 or newer and
a C compiler.

    git clone https://github.com/javimosch/gazette && cd gazette
    sh build.sh

    ./gazette add at                  # download Austria and build its index
    ./gazette add ch
    ./gazette query ~/.gazette/data "getreidegasse 9 salzburg"
    ./gazette daemon start            # 127.0.0.1:2322, serves every country installed

    curl 'http://127.0.0.1:2322/api?q=getreidegasse+9+salzburg&lang=en'
    curl 'http://127.0.0.1:2322/reverse?lat=48.2085&lon=16.3721'

`add` takes a country code or a folder of
[download1.graphhopper.com](https://download1.graphhopper.com/public/) such as
`europe/austria`. `add <code> --update` rebuilds and keeps the previous index
beside the new one. Data lives in `~/.gazette/data` (`--data` or `GAZETTE_DATA`).

## France only: what it takes

    ./gazette add fr
    ./gazette daemon start

Measured on 2026-12-11 for France with Monaco (OpenStreetMap), on a 6-core
container that was busy with other work:

| | |
|---|---|
| Download | 1.6 GB (`add` streams it: the dump is not kept) |
| Build | 14 minutes |
| Peak memory while building | 4.3 GB: give the machine more than that |
| Index on disk | 440 MB (5.6 million places, 12.8 million house numbers) |
| Memory while serving | worked under a 40 MB limit; 75 to 90 MB resident without one, nearly all of it cached index pages |

In 30 mixed searches the median was 2 to 5 ms; very common words ("rue de la")
took about 50 ms. The [demo](https://demo.gazette.intrane.fr/) shows the time of
each search. Its page and proxy are in [demo/](demo/).

On Linux with glibc, set these where you start `gazette serve`, so that freed
memory goes back to the system (`gazette daemon start` and the Docker image
already do):

    MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 MALLOC_MMAP_THRESHOLD_=131072

A machine that cannot build can still serve: build elsewhere and copy the
country's folder into its data directory.

## API

`/api` takes `q`, `limit`, `lang` (en, de, fr, it), `lat`, `lon`, `bbox`,
`osm_tag`, `layer` and `countrycode`. `/reverse` takes `lat`, `lon`, `limit`,
`radius`, `lang`, `osm_tag`, `layer`. Also `/status`, `/_health`, `/guide` and
`/llms.txt`. The whole API is described in OpenAPI 3.0 at `/openapi.json`
([file](docs/openapi.json)). `/api` and `/reverse` answer with a `Server-Timing` header giving
the search time in milliseconds.

Not covered: `/structured`; `zoom` and `location_bias_scale` are ignored.
Responses have not been compared field by field with a Photon server, so test
your client. There is no authentication: keep it on loopback or put a proxy in
front.

## For agents

    gazette guide        # what it is and how to use it
    gazette help-json    # every command, flag and exit code

Follows the [agent-first CLI specs](https://cli-specs.intrane.fr/) for output,
guide and daemon.

## Size, compared

Disk space is where a small format pays off.

| on disk | [Photon](https://github.com/komoot/photon) | [tachyon](https://github.com/marselnenaj/tachyon) | gazette |
|---|---|---|---|
| Whole planet | about 95 GB (its README) | 9.57 GiB (its author) | **6–7 GB (estimate, not built yet)** |
| Austria | 1.37 GB (we measured) | not measured by us | **81 MB (we measured)** |
| Luxembourg | 92 MB (we measured) | not measured by us | **5.4 MB (we measured)** |

For Austria and Luxembourg, Photon's prebuilt database of 2026-12-06, unpacked,
is 17 times the size of the gazette index built from the same export date. Part
of that gap is because gazette stores less: names in four languages (en, de, fr,
it) and fewer Photon features.

The planet figure applies the ratio of index size to compressed export size seen
on our four countries (0.21 to 0.28) to the planet export (27.2 GB). It is a
projection: we have not built the planet, and the builder cannot yet do so on a
small machine.

This is about size only. We have not compared speed or accuracy against a running
Photon or tachyon. tachyon publishes planet-wide benchmarks, builds the planet
today and covers more of Photon's API than gazette does.

## Speed, next to the public OSM geocoders

20 French searches sent one at a time from a server in Germany on 2026-12-11,
connection setup excluded:

| | median | 90th percentile | slowest |
|---|---|---|---|
| [Nominatim](https://nominatim.openstreetmap.org/) public server | 542 ms | 4.5 s | 4.9 s |
| [Photon](https://photon.komoot.io/) public server | **24 ms** | 104 ms | 467 ms |
| [gazette demo](https://demo.gazette.intrane.fr/), as a visitor gets it | 89 ms | 140 ms | 152 ms |
| gazette's search alone (`Server-Timing`) | 6.5 ms | | 57 ms |

All three returned results for all 20. The public Photon server answered sooner
than the demo, whose time is mostly the network between its two machines. The
last row is not comparable with the others, which include a network round trip.
This is one place, 20 searches and no parallel load; the public servers cover
the whole planet and are shared with everyone, while the demo serves France
only. Quality of results was not compared.

## France: compared with Addok

[Addok](https://github.com/addok/addok) is the geocoder built around the French
national address base (BAN). One department (Savoie, 185,000 addresses), both
fed from BAN, asked the same questions:

| Savoie | gazette | Addok 1.3.2 + addok-france |
|---|---|---|
| Right answer first | 98.8% | 96.9% |
| On disk | **2.5 MB** | 22 MB (Redis dump) |
| Memory while serving | **5 MB** | 79 MB Redis + 44 MB server |
| Build or import | **1–2 s**, 29 MB peak | about 15 s |

| first answer right, by question | gazette | Addok |
|---|---|---|
| full address | 100% | 99.2% |
| without postcode | 99.2% | 96.7% |
| street and town | 100% | 100% |
| letters swapped | 94.2% | 94.2% |
| abbreviated (av, bd, ch, imp, r) | 99.2% | 95.0% |
| town cut short | 100% | 96.7% |

Read this narrowly. The questions are generated from the indexed file in six
shapes, and gazette was fixed using one set of them (seed 7), where it first
scored 91.1%. The figures above are the average of two other sets (seeds 101 and
202, 360 questions each). Real users type things these shapes do not cover, so
this shows gazette keeps up with Addok here, not that it is more accurate.
gazette also keeps less (no BAN identifiers or town codes), speed was not
compared (the machine was heavily loaded), and one department says little about
the whole country. gazette has no Addok-compatible API.

Importing BAN is still a script, not a command:

    curl -O https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-73.csv.gz
    gunzip adresses-73.csv.gz
    python3 bench/ban2dump.py < adresses-73.csv | ./gazette build ban73
    ./gazette serve --index ban73 &
    python3 bench/ban_eval.py adresses-73.csv gazette http://127.0.0.1:2322

## Measured

Dumps of 2026-12-06, one shared 6-core machine under load.

| country | index | build | peak build memory |
|---|---|---|---|
| Luxembourg | 5 MB | 5 s | 57 MB |
| Switzerland + Liechtenstein | 68 MB | 74 s | 0.7 GB |
| Austria | 81 MB | 96 s | 0.8 GB |
| Germany (21 M house numbers) | 499 MB | 26 min | 4.9 GB |

With all four installed, on 360 questions per country sampled from the same data
that is indexed (so they measure finding, not coverage):

| questions | right answer first | in the first five |
|---|---|---|
| Austria | 86% | 94% |
| Germany | 92% | 97% |

Query times need a quiet machine to be quoted; under heavy load the median was
about 35 ms and the 95th percentile about 160 ms. Conformance with the CLI specs
(output, guide, daemon): 34/34.

See [docs/](docs/) for the vision, north star and roadmap.

## Credits and licence

Code: MIT. Data: © OpenStreetMap contributors,
[ODbL](https://www.openstreetmap.org/copyright), through the
[Photon](https://github.com/komoot/photon) dumps published by GraphHopper. If you
serve results, you must credit OpenStreetMap. The idea of one small per-country
geocoder owes much to [tachyon](https://github.com/marselnenaj/tachyon).
