# Barcode-Level Library QC Summary - 2026-06-22

## Technical Summary

The barcode-level FASTQ -> minimap2 -> BAM-QC run completed successfully for 10 manifest samples: two run-level baselines and merged barcode samples `BC89` through `BC96`. The main sample-unit correction is now in place: each barcode sample uses exactly three pass FASTQ files, one from each real-sample chip/run, while `BCxx_fail.fastq`, `none.fastq`, and `none_fail.fastq` are excluded from minimap2 and retained only for component QC.

`BC89` and `BC93` are currently `CNV-ready` by the first-pass library QC gates. `BC90`, `BC91`, `BC92`, `BC94`, `BC95`, and `BC96` are `needs review`, driven by primary mapping rates just below the 90% PASS threshold. None of the barcode samples failed hard QC. All barcode samples have estimated autosome depth above 0.34X, 1000kb zero-bin rate of 0, and usable 1000kb bin uniformity for exploratory CNV review.

## Key Findings

### Barcode sample unit is now corrected

Each of `BC89` through `BC96` used exactly three pass FASTQ files in its main analysis input list. Validation found zero `_fail` or `none` FASTQ references in the barcode main FASTQ lists. The component table contains 48 data rows, with three pass and three fail components for every barcode sample.

### Baselines remain run-level controls

`20260604_500bp` and `20260605_1000bp` completed as high-quality run-level baselines. They are technical references only because they have no barcode FASTQ layer. Their primary mapping rates were 0.970740 and 0.959904, with estimated autosome depth of 1.30484X and 3.044437X.

### Barcode samples are depth-ready but mapping-review-limited

| Sample | Reads | Primary mapping rate | Autosome depth | 1000kb zero-bin rate | 1000kb MAD ratio | Status |
|---|---:|---:|---:|---:|---:|---|
| BC89 | 4,338,291 | 0.907036 | 0.379916 | 0 | 0.081081 | CNV-ready |
| BC90 | 4,661,229 | 0.886144 | 0.386679 | 0 | 0.027027 | needs review |
| BC91 | 4,086,898 | 0.898253 | 0.342925 | 0 | 0.060606 | needs review |
| BC92 | 4,480,621 | 0.890242 | 0.353537 | 0 | 0.029412 | needs review |
| BC93 | 4,291,698 | 0.904639 | 0.365586 | 0 | 0.029412 | CNV-ready |
| BC94 | 4,392,619 | 0.898945 | 0.354094 | 0 | 0.030303 | needs review |
| BC95 | 4,980,179 | 0.894093 | 0.397609 | 0 | 0.026316 | needs review |
| BC96 | 4,337,064 | 0.896205 | 0.364998 | 0 | 0.028571 | needs review |

The median barcode primary mapping rate is 0.897229, below the two-baseline median, but all barcode samples are comfortably above the 0.80 FAIL threshold. The first CNV-signal pass should therefore include all eight barcodes, with explicit mapping-rate caveats for the six `needs review` samples.

## Scope And Definitions

Barcode samples are merged from three chip/run components with the same barcode name. Main alignment input uses pass reads only. Fail reads are measured in `barcode_component_fastq_qc.tsv` for read-loss diagnosis but are not aligned in the main workflow.

The first-pass decision rules are:

- `CNV-ready`: primary mapping rate >= 0.90, estimated autosome depth >= 0.15X, 1000kb zero-bin rate <= 0.01, and no major bin-uniformity warning.
- `needs review`: primary mapping rate 0.80-0.90, depth 0.10X-0.15X, or notable bin-uniformity concern that does not block exploratory review.
- `not ready`: primary mapping rate < 0.80, depth < 0.10X, or broad zero-bin/coverage failure.

## Methods

The workflow ran through BS qsub on compute nodes, not directly on the login node:

- Remote mirror: `/sg2/33.chenjiucheng/project/nano-cnvseq`
- Output root: `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622`
- Dry-run job: `4162084`
- Pilot job: `4162086`
- Full run job: `4162119`
- Focused unit-test job: `4162083`

The full run generated FASTQ QC, minimap2 BAMs, samtools QC, chromosome coverage, 100kb/500kb/1000kb bin coverage, library summaries, barcode component FASTQ QC, and barcode comparison tables.

## Validation Checks

- Full Snakemake run completed `125 of 125 steps (100%)`.
- 10 sorted BAM files were generated.
- 10 `samtools quickcheck` files reported `OK`.
- `barcode_component_fastq_qc.tsv` has 49 lines: one header plus 48 component rows.
- `barcode_library_qc_summary.tsv` has 11 lines: one header plus 10 manifest samples.
- `barcode_library_qc_comparison.tsv` has 9 lines: one header plus 8 barcode samples.
- Each barcode sample has three pass and three fail component rows.
- Each manifest sample has 100kb, 500kb, and 1000kb uniformity summaries.

## Limitations

These are exploratory QC decisions, not clinical CNV validation claims. The 90% primary mapping threshold is an initial operational gate, and the six `needs review` barcode samples are close to the threshold rather than failed. Duplicate rate remains flag-based because the workflow does not yet run a dedicated duplicate-marking step.

## Recommended Next Steps

1. Run chromosome-level z-score and sex-chromosome review for `BC89` through `BC96`, keeping the six mapping-WARN samples clearly marked.
2. Generate 100kb/500kb/1000kb genome-wide CN profiles for all eight barcodes and compare signal stability across bin sizes.
3. Compare `BC92` through `BC96` against the de-identified report categories from `ncnv.xlsx`, without copying personal identifiers.
4. Investigate why six barcode samples sit just below 90% primary mapping despite passing depth and zero-bin gates.

## Further Questions

- Should the PASS threshold remain fixed at 90% after barcode-level empirical results, or should it become a two-tier threshold tied to CNV size and bin stability?
- Do the mapping-WARN samples show concentrated losses in unmapped, secondary, supplementary, or low-MAPQ reads?
- Which barcode samples should define the first normal/reference set for chromosome-level z-score calibration?
