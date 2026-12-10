# Vision

Address search should be something a product can run itself, the way it runs
SQLite: one binary, a few files, no cluster.

Most products need a handful of countries, not the planet. gazette is built
around that: install the countries you serve, start one process, and keep your
users' queries on your own machine.

Agents are first-class users. Everything is a command with JSON output and typed
errors, and the binary explains itself (`gazette guide`, `gazette help-json`).

## What gazette is not

- not a map renderer or a router
- not a data source: it indexes OpenStreetMap through Photon's public dumps
- not a hosted service
