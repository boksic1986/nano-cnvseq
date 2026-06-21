# Real-Sample Library QC Summary - 2026-06-21

## Scope

This report summarizes the first full real-sample FASTQ -> minimap2 -> BAM-QC -> library-QC comparison run. The run keeps the two exploratory samples as in-batch baselines and adds three currently discoverable real low-depth FASTQ directories.

Remote output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621
```

Workflow:

```text
workflow/Snakefile.minimap2_qc
```

Manifest:

```text
configs/minimap2_qc_real_samples.tsv
```

## qsub Evidence

| Job | Purpose | Result |
| --- | --- | --- |
| `4160823` | focused `tests.test_aggregate_library_qc` after adding real-sample comparison logic | passed |
| `4160847` | full real-sample Snakemake dry-run | 64-job DAG built |
| `4160849` | one-real-sample pilot run | completed 16/16 steps |
| `4161194` | full real-sample + baseline run | completed 64/64 steps |

Full-run logs:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.out
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.err
```

The workflow generated BAM/BAI files for all five manifest samples and all expected summary tables under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/tables
```

## Decision Summary

| sample_id | role | primary mapping | mapped-base conversion | depth | 1000kb zero bins | 1000kb MAD ratio | decision | reason |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `20260604_500bp` | baseline | 0.970740 | 0.880068 | 1.304840 | 0 | 0.024194 | PASS | baseline |
| `20260605_1000bp` | baseline | 0.959904 | 0.898779 | 3.044437 | 0 | 0.024138 | PASS | baseline |
| `20260609_real1` | real | 0.871646 | 0.627856 | 1.684956 | 0 | 0.031056 | WARN / needs review | primary mapping below 90% |
| `20260610_real2` | real | 0.820660 | 0.602708 | 0.847974 | 0 | 0.037037 | WARN / needs review | primary mapping below 90% |
| `20260610_real3` | real | 0.873987 | 0.645313 | 0.599905 | 0 | 0.038462 | WARN / needs review | primary mapping below 90% |

No real sample failed the current hard depth or zero-bin gates. None should be called fully CNV-ready yet because all three real samples lose substantially more raw FASTQ signal before primary mapped BAM signal than the two baselines.

## FASTQ Layer

| sample_id | reads | bases | mean length | N50 | Q20 % | Q30 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `20260604_500bp` | 11,708,029 | 4,262,643,538 | 364.1 | 392 | 79 | 40 |
| `20260605_1000bp` | 23,074,392 | 9,738,498,624 | 422.0 | 483 | 77 | 39 |
| `20260609_real1` | 20,447,150 | 7,715,549,707 | 377.3 | 412 | 70 | 29 |
| `20260610_real2` | 11,788,907 | 4,044,957,545 | 343.1 | 387 | 66 | 25 |
| `20260610_real3` | 6,607,993 | 2,672,697,572 | 404.5 | 429 | 61 | 23 |

The real samples have enough raw yield for exploratory coverage analysis, but Q20/Q30 are lower than both baselines, especially `20260610_real3`.

## Alignment And Coverage Layer

The in-batch baseline median primary mapping rate is 0.965322, and median mapped-base conversion is 0.889423. Real samples are lower:

- `20260609_real1`: primary mapping 0.871646 and mapped-base conversion 0.627856.
- `20260610_real2`: primary mapping 0.820660 and mapped-base conversion 0.602708.
- `20260610_real3`: primary mapping 0.873987 and mapped-base conversion 0.645313.

All three real samples still have estimated autosome depth well above the current 0.15X PASS gate and have zero 1000kb zero bins. This supports continued exploratory CNV coverage work, but the library-quality loss must be reviewed before calling these samples production-ready.

## CNV-Signal Review Items

Chromosome-level WARN rows should not be treated as library hard failures. They may reflect sex chromosomes, true CNV signal, GC/mappability behavior, or local coverage artifacts.

Notable real-sample items:

- `20260609_real1`: chr9, chr13, chr14, chr15, chr20, chr22, chrX, and chrY are flagged for chromosome-signal review.
- `20260610_real2`: chr9, chr14, chr15, chr22, chrX, and chrY are flagged.
- `20260610_real3`: chr6 shows a strong high-coverage signal, while chr9, chr14, chr15, chr22, chrX, and chrY are flagged.

These rows are inputs for the next CNV interpretation step, not proof of validated CNV calls.

## Interpretation

The real-sample libraries are not failed. They are also not cleanly CNV-ready under the current PASS definition because primary mapping is consistently in the 80%-90% WARN band.

The practical next step is to keep these BAMs for exploratory CNV signal review while investigating why real-sample FASTQ-to-primary-mapped-base conversion is roughly 0.60-0.65 versus about 0.88-0.90 in the two baselines.

## Caveats

- This report is an R&D QC summary, not clinical validation.
- Duplicate rate is flag-based only. The v1 workflow does not run duplicate marking, so duplicate flags are not a full library duplicate estimate.
- Expected sex is unknown in the manifest; chrX/chrY findings are review signals, not pass/fail calls.
- NanoPlot is installed but was not required for this first real-sample cohort run.
- The current PASS/WARN/FAIL gates are operational QC gates and should not be treated as locked CNV calling thresholds.

## Recommended Next Step

For CNV analysis, proceed with a review-only downstream pass on the three real BAMs:

1. Generate chromosome-level aneuploidy z-score and genome-wide bin CN plots for the three real samples.
2. Inspect `20260610_real3` chr6 high-coverage behavior separately to distinguish a real large event from mapping or coverage artifacts.
3. Add a focused library-loss review comparing unmapped read composition, read quality/length distributions, and optional NanoPlot reports for real samples versus baselines.
