# NEVD dataset

## Package

- Archive: `NEVD_v0.2_foundation.zip`
- SHA-256: `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`
- Version: `v0.2` foundation package

The archive is retained as the immutable source package. Do not modify its contents in place without producing a versioned replacement and recording the new digest.

## Automated validation

The GitHub Actions workflow `.github/workflows/nevd-validation.yml`:

1. Checks ZIP CRC integrity and rejects archive member paths that escape the extraction directory.
2. Requires exactly one packaged `validate_nevd.py` and runs it from its containing directory.
3. Generates read-only record, nested-field, and array inventories.
4. Checks all source records against the explicitly non-normative v0.3 observed-shape proposal using a bounded keyword checker.
5. Generates an aggregate semantic consistency profile and a separate row-level review queue on the ephemeral runner.
6. Runs a regression test proving structural invariant failures return a non-zero exit.
7. Verifies the CPython 3.14 / Linux x86_64 runtime and installs 20 pinned runtime distributions using SHA-256 hashes (`--require-hashes --only-binary=:all:`).
8. Runs synthetic-only Draft 2020-12 manifest-schema, supersession, and RFC 8785/SHA-256 integrity fixtures.
9. Publishes the validation log and aggregate reports only. The row-level semantic review queue is excluded from uploaded artifacts.

ZIP extraction is bounded: archive ≤25 MiB, ≤10,000 members, each member ≤25 MiB, total uncompressed content ≤100 MiB, and compression ratio ≤200:1. Traversal paths, duplicate targets, symlinks, and invalid member names are rejected before extraction.

The [NEVD validation PR](https://github.com/NAEOS-foundation/naeos-intelligence/pull/93) is the source of truth for the latest head commit, workflow run IDs, artifact identifiers, and verification status.

The updated workflow artifact contains six aggregate/report files and no row-level review queue. An earlier artifact from run [#51016412600](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51016412600) exposed the row-level queue and remains accessible until 2027-01-05; the current workflow change does not retroactively remove it.

## Validation boundary

Passing CI establishes only that the listed checks completed for the tested commit. It does not establish semantic label correctness, independent human adjudication, source-owner qualification, verified temporal provenance, benchmark validity, production representativeness, or patent novelty. The model-input allowlist remains empty (0/55 observed paths); training, scoring, and benchmark release remain unauthorized until their separate evidence gates are met.
