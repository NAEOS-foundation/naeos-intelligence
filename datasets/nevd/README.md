# NEVD dataset

## Package

- Archive: `NEVD_v0.2_foundation.zip`
- SHA-256: `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`
- Version: `v0.2` foundation package

The archive is retained as the source package. Do not modify its contents in place without producing a versioned replacement and recording the new digest.

## Automated validation

The GitHub Actions workflow `.github/workflows/nevd-validation.yml`:

1. Checks ZIP CRC integrity.
2. Rejects archive members whose resolved paths escape the extraction directory.
3. Requires exactly one `validate_nevd.py`.
4. Runs the packaged validator from its containing directory.
5. Publishes the validation log as a workflow artifact.

Latest recorded validation for the current PR head:
- Workflow run: [NEVD Dataset Validation #50829201973](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50829201973)
- Result: **success**

## Validation boundary

A successful archive and packaged-validator run is a structural/reproducibility signal only. It does not establish semantic label correctness, independent human adjudication, benchmark validity, production representativeness, or patent novelty. Those require separate documented review gates before the dataset is described as research-validated.
