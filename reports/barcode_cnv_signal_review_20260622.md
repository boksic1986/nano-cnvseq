# Barcode CNV Signal Review - 2026-06-22

## Technical Summary

The barcode-level downstream CNV signal review completed for `BC89` through `BC96` using the already generated barcode QC outputs under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622
```

This run did not realign FASTQ and did not rerun BAM-QC. It reused existing `bin_coverage.tsv`, `chromosome_coverage.tsv`, `barcode_library_qc_comparison.tsv`, `sample_bam_qc.tsv`, `bin_uniformity_summary.tsv`, and `barcode_component_fastq_qc.tsv` to produce review-only CNV signal tables, genome-wide CN SVG plots, and barcode QC SVG summaries under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622
```

All conclusions here are exploratory signal review results. They are not clinical CNV calls and do not lock formal sensitivity, specificity, or reportability thresholds.

## Core Outputs

The workflow generated six core tables, 24 genome-wide CN SVG plots, and five QC SVG plots:

| Output | Lines | Notes |
|---|---:|---|
| `bin_cn_profile.tsv` | 321473 | 100kb, 500kb, and 1000kb bin-level depth ratio, log2 ratio, CN estimate, and bin call |
| `chromosome_signal_summary.tsv` | 193 | Per-sample chromosome fold, log2 ratio, robust z, and signal flags |
| `sex_chromosome_review.tsv` | 9 | Per-sample chrX/chrY ratio and sex review status |
| `segment_candidates.tsv` | 2131 | Exploratory segment candidates across 100kb, 500kb, and 1000kb bins |
| `report_category_comparison.tsv` | 6 | Header plus de-identified `BC92`-`BC96` expected-category comparison |
| `mapping_loss_triage.tsv` | 9 | Header plus `BC89`-`BC96` mapping-loss review |
| `plots/*.svg` | 24 files | 8 samples x 3 bin sizes |
| `qc_plots/*.svg` | 5 files | Library overview, mapping-loss composition, bin uniformity, sex-chromosome ratios, and pass/fail component yield |

The refreshed genome-wide SVGs are WisecondorX-style review plots: log2 ratio on a fixed -1.25 to 1.0 y-axis, horizontal bin marks rather than continuous CN polylines, 1n/2n/3n reference lines, clipping markers for out-of-range bins, and horizontal segment overlays.

## Library Caveat

The CNV review uses the barcode-level QC statuses from the prior minimap2 workflow:

| Sample | CNV-ready status | Primary mapping rate | Mapping-loss review |
|---|---|---:|---|
| BC89 | CNV-ready | 0.907036 | PASS |
| BC90 | needs review | 0.886144 | REVIEW |
| BC91 | needs review | 0.898253 | REVIEW |
| BC92 | needs review | 0.890242 | REVIEW |
| BC93 | CNV-ready | 0.904639 | PASS |
| BC94 | needs review | 0.898945 | REVIEW |
| BC95 | needs review | 0.894093 | REVIEW |
| BC96 | needs review | 0.896205 | REVIEW |

The six `needs review` samples remain above the hard FAIL threshold but below the 0.90 first-pass mapping PASS line. Their CNV signals are interpretable only with this mapping caveat.

## Sex Chromosome Review

`BC89`, `BC90`, and `BC91` have expected sex metadata and pass the sex review:

| Sample | Expected sex | Inferred sex | chrX/autosome | chrY/autosome | Status |
|---|---|---|---:|---:|---|
| BC89 | male | male | 0.500000 | 0.388889 | PASS |
| BC90 | female | female | 0.958904 | 0.027397 | PASS |
| BC91 | female | female | 0.968750 | 0.031250 | PASS |

`BC92` through `BC96` have unknown expected sex in the manifest and are therefore marked `REVIEW` rather than PASS/FAIL for sex metadata consistency. Their inferred patterns were:

| Sample | Inferred sex | chrX/autosome | chrY/autosome | Status |
|---|---|---:|---:|---|
| BC92 | male | 0.500000 | 0.558824 | REVIEW |
| BC93 | female | 1.000000 | 0.029412 | REVIEW |
| BC94 | female | 1.000000 | 0.030303 | REVIEW |
| BC95 | female | 0.657895 | 0.026316 | REVIEW |
| BC96 | male | 0.485714 | 0.485714 | REVIEW |

Sex chromosome signals are reviewed separately and are not mixed into autosomal segment calling.

## De-identified Report Category Comparison

The expected-category table contains only `BC92` through `BC96` and does not include patient names or report free text.

| Sample | Expected category | Expected locus | Observed signal | Match status | Notes |
|---|---|---|---|---|---|
| BC92 | VUS duplication | chr22q11.23 | gain | consistent | Expected-locus signal observed |
| BC93 | pathogenic deletion | chr15q11.2 | loss | consistent | Expected-locus chromosome signal observed |
| BC94 | pathogenic trisomy | chr21 | gain | consistent | Expected-locus signal observed |
| BC95 | pathogenic 45,X mosaic | sex chromosome | loss | consistent | Expected-locus chromosome signal observed |
| BC96 | negative/no detected CNV | NA | gain;loss | review | Low-confidence or nonspecific segment candidates require review |

`BC96` is not called inconsistent in this exploratory pass. It is marked `review` because the negative expected category coexists with exploratory gain/loss candidates, many of which are low-confidence single-bin events.

## Interpretation

The review pass can explain the de-identified report categories for `BC92` through `BC95` at a coarse signal level. `BC92` and `BC94` have expected-locus gain signals, `BC93` has a chr15 loss signal, and `BC95` has sex-chromosome loss signal compatible with the de-identified 45,X category.

The segment candidate table is deliberately permissive. It is useful for signal discovery and plotting, but it includes many low-confidence single-bin candidates, especially at 100kb. These should not be promoted to formal sub-chromosomal CNV calls without additional filtering, reference normalization, and validation.

## Methods And Verification

Remote execution followed the BS boundary: submit from `node005`, execute through qsub on compute nodes.

Latest verification jobs:

- Unit tests: qsub job `4162703`, `Ran 7 tests ... OK`, including plot-shape and QC-plot regression tests.
- Dry-run: qsub job `4162706`, DAG contained 24 genome-wide SVG outputs and five `qc_plots/*.svg` outputs.
- Full refreshed plot run: qsub job `4162709`, completed `2 of 2 steps`.

Earlier red/green evidence during development:

- Initial missing-script test failed as expected in qsub job `4162168`.
- Zero-depth segment regression failed before the fix in qsub job `4162193` and passed after the fix in qsub job `4162195`.
- The WisecondorX-style plot regression failed before the fix in qsub job `4162690` because the genome-wide SVG still contained `<polyline>` and the QC plot interface was missing.

Remote output validation after qsub job `4162709`:

- Genome-wide SVG count: 24.
- QC SVG count: 5.
- Core table count: 6.
- `<polyline>` hits in `plots/*.genome_wide_cn.svg`: 0.
- Local synced overview: `D:\pipeline\Nano-cnvseq_results\cnv_review_barcode_20260622\index.html`.

## Limitations

- This is review-only CNV signal analysis, not a clinical caller.
- Chromosome robust z uses the current exploratory chromosome coverage tables; no formal reference-set calibration has been locked.
- Segment thresholds are intentionally broad and require refinement.
- Six samples carry primary-mapping caveats.
- Duplicate and low-MAPQ decomposition are not yet fully evaluated.

## Recommended Next Step

Use this review output to design the first stricter CNV candidate filter set:

1. prioritize expected-category loci and chromosome-level events;
2. down-rank isolated single-bin calls, especially at 100kb;
3. compare 100kb, 500kb, and 1000kb support for candidate stability;
4. perform focused mapping-loss triage for the six mapping-WARN samples before any formal CNV-calling threshold is proposed.
