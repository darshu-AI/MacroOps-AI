# Stage 1 Raw Preflight — PASS

- Stage: Stage 1 — Data Foundation and Curated Analytical Layer
- Generated (UTC): 2026-12-03T06:38:36.442903+00:00
- Data classification: SYNTHETIC_DEMONSTRATION_DATA
- Raw directory: `Datasets/Dummy Data _Phase 03`
- Manifest: `docs/data/raw_manifest.sha256`

## Checksum verification

- Manifest entries: 6
- Actual files: 6
- Missing files: none
- Unexpected files: none
- All checksums match: True

| File | Match | SHA-256 |
| --- | --- | --- |
| `README.txt` | True | `ce38494699038ca440d40217c6bc74ccf97097d09be32098da9b6d8e2cb370de` |
| `delivery.csv` | True | `f4c19c0f846e79a14fbff23e29fb313bf0ee2cf5f0529feeb1220b00ed4271e3` |
| `inventory.csv` | True | `718d07e1b0a99de197c1d5ea36fa369a2ba89d3bdd433ab5d4ef3fcdd73b015e` |
| `orders.csv` | True | `062d3bd398745301ee9cda59d2e6b156f8ff37715f4644c41c50e14f163dfb5b` |
| `picking.csv` | True | `650944cb3b08774a80f7e22b66bfd2fa816ed36b62e0290d96534581b9c57a55` |
| `workforce.csv` | True | `8b65f6091eec1208f3f35fac345904b3996ef8b4872382be3aeb3ce01115c813` |

## Schema and value checks

| Dataset | Status | Rows | Columns | Empty cells | Full-row duplicates | Identifier violations | Timestamp parse failures |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `orders` | PASS | 100,000 | 10 | 0 | 0 | 0 | 0 |
| `inventory` | PASS | 40,000 | 7 | 0 | 0 | 0 | 0 |
| `picking` | PASS | 25,000 | 7 | 0 | 0 | 0 | 0 |
| `delivery` | PASS | 25,000 | 7 | 0 | 0 | 0 | 0 |
| `workforce` | PASS | 10,000 | 6 | 0 | 0 | 0 | 0 |

## Summary

- Overall preflight status: **PASS**
- Total empty cells: 0
- Total full-row duplicates: 0
- Total identifier violations: 0
- Total timestamp parse failures: 0

All data remains SYNTHETIC_DEMONSTRATION_DATA. This check is read-only; no raw file was modified. Scope: Stage 1 — Data Foundation and Curated Analytical Layer.
