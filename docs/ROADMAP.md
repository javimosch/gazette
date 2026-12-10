# Roadmap

## Done

- M0: index and search one country
- M1: typo tolerance, merged streets, ranking, reverse lookup, question set
- M2: Photon-compatible `/api` and `/reverse`, daemon, CLI specs
- M3: per-country install, multi-country search, low-memory builder

## Next

1. Releases with static binaries, then `update`, `feedback` and opt-in
   telemetry as in the CLI specs.
2. Prebuilt per-country indexes, so installing does not require building.
3. Compare with a real Photon on the same dump: response fields and accuracy,
   with questions not drawn from the input.
4. `/structured`, `zoom` and `location_bias_scale`.
5. Smaller build memory for large countries.
6. zstd blocks for cold sections (measured on an early index: about 40% smaller).
7. Parquet export of an index.

## France

BAN import as a command, French abbreviations, then an Addok-compatible
`/search`, `/reverse` and `/search/csv`.

## Not planned

- Updating an index in place: rebuild and swap.
