# North star

**A developer replaces a Photon deployment for their countries in under ten
minutes, on a small VPS, and their users do not notice.**

How we know:

| Measure | Target | Today |
|---|---|---|
| Install a mid-size country on a 2 GB VPS | works | Austria builds in 0.8 GB; Germany needs about 5 GB |
| Index size | a few countries under 1 GB | Austria, Germany, Switzerland, Luxembourg: about 0.65 GB |
| Same client code as Photon | `/api`, `/reverse` unchanged | not yet compared field by field |
| Accuracy | at least Photon's on an independent question set | only measured on questions sampled from our own input |
| Speed | p95 under 100 ms for several countries | met for Austria, not for Germany-sized sets |

Rules that keep it honest:

- Publish the question sets and how they were drawn.
- Never claim parity that was not measured.
- Small and boring beats clever: a section file you can read with `peek`.
