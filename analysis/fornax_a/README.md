# Fornax A analysis scripts

The working scripts behind the M2 results in `docs/ngc1316-known-features.md`. They were written quickly and are kept so the numbers can be reproduced. They are **not** part of the tested pipeline in `src/`.

Run them from the repo root, in number order (05 stands alone). Each file starts with how to run it. They read and write `data/` and `outputs/`, which are not in Git.

03 and 04 need the wide map (9.7 MB, not in Git). Make it with `uv run python -m exploratores.wide`, which streams about 12 GB, or use the owner's copy from 2026-12-23.
