# Session Handoff - Barcode-Level Library QC - 2026-06-22

## Summary

Implemented and executed barcode-level minimap2 library QC for merged `BC89`-`BC96` samples. The previous `20260609_real1 / 20260610_real2 / 20260610_real3` inputs were run-level chip inputs, not final biological sample units. The new workflow path uses three pass `BCxx.fastq` files per barcode and records `_fail.fastq` components only for FASTQ diagnostics.

## Code And Config Changes

- Added explicit multi-FASTQ input support through `workflow/scripts/write_fastq_file_list.py`.
- Updated `workflow/Snakefile.minimap2_qc` to use explicit `fastq_paths`, barcode component stats, and barcode alias output tables.
- Extended `workflow/scripts/aggregate_library_qc.py` to write:
  - `barcode_component_fastq_qc.tsv`
  - `barcode_library_qc_summary.tsv`
  - `barcode_library_qc_comparison.tsv`
- Added barcode manifests and qsub scripts:
  - `configs/minimap2_qc_barcode_samples.tsv`
  - `configs/minimap2_qc_barcode_components.tsv`
  - `configs/minimap2_qc_barcode_pilot_samples.tsv`
  - `configs/minimap2_qc_barcode_pilot_components.tsv`
  - `configs/minimap2_qc_barcode_config.yaml`
  - `configs/minimap2_qc_barcode_pilot_config.yaml`
  - `workflow/qsub/dry_run_minimap2_qc_barcode.sh`
  - `workflow/qsub/run_minimap2_qc_barcode_pilot.sh`
  - `workflow/qsub/run_minimap2_qc_barcode.sh`
- Added tests for explicit FASTQ path filtering and barcode component aggregation.

## Remote Verification

All remote work followed the BS boundary: submit from `node005`, execute on compute node.

- Focused unit tests: qsub job `4162083`, passed 5 tests.
- Barcode dry-run: qsub job `4162084`, built a 125-job DAG.
- Barcode pilot: qsub job `4162086`, completed `BC89` plus two baselines.
- Full barcode run: qsub job `4162119`, completed `125 of 125 steps`.

Full output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622
```

## Output Validation

- 10 sorted BAM files exist.
- 10 quickcheck files report `OK`.
- `barcode_component_fastq_qc.tsv` has 49 lines: one header plus 48 component rows.
- `barcode_library_qc_summary.tsv` has 11 lines.
- `barcode_library_qc_comparison.tsv` has 9 lines.
- Every barcode has exactly three pass and three fail component rows.
- The BC main `fastq_files.txt` lists contain zero `_fail` or `none` FASTQ references.
- Every manifest sample has 100kb, 500kb, and 1000kb uniformity summaries.

## Current Results

Run-level baselines:

- `20260604_500bp`: PASS, primary mapping 0.970740, autosome depth 1.30484X.
- `20260605_1000bp`: PASS, primary mapping 0.959904, autosome depth 3.044437X.

Barcode samples:

- `BC89`: `CNV-ready`, primary mapping 0.907036, autosome depth 0.379916X.
- `BC93`: `CNV-ready`, primary mapping 0.904639, autosome depth 0.365586X.
- `BC90`, `BC91`, `BC92`, `BC94`, `BC95`, `BC96`: `needs review`, with primary mapping rates 0.886144-0.898945, all above the hard FAIL threshold and with 1000kb zero-bin rate 0.

## Next Recommended Work

Run a downstream review-only CNV signal pass for all eight barcode samples:

1. chromosome-level z-score and sex-chromosome review
2. 100kb/500kb/1000kb genome-wide CN profiles
3. de-identified comparison for `BC92`-`BC96` against `ncnv.xlsx` report categories
4. focused mapping-loss review for the six mapping-WARN samples

Keep conclusions at exploratory QC/CNV-signal-review level until formal validation is defined.
