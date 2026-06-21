# Session Handoff - Real-Sample Library QC - 2026-06-21

## Objective

Implement and execute the real-sample FASTQ -> minimap2 -> BAM-QC -> library-QC comparison plan, using the two exploratory samples as in-batch baselines.

## Local Changes

Implemented:

- `configs/minimap2_qc_real_samples.tsv`
- `configs/minimap2_qc_real_pilot_samples.tsv`
- `configs/minimap2_qc_real_config.yaml`
- `configs/minimap2_qc_real_pilot_config.yaml`
- `workflow/qsub/dry_run_minimap2_qc_real.sh`
- `workflow/qsub/run_minimap2_qc_real_pilot.sh`
- `workflow/qsub/run_minimap2_qc_real.sh`
- `workflow/scripts/aggregate_library_qc.py`
- `workflow/Snakefile.minimap2_qc`
- `tests/test_aggregate_library_qc.py`
- `reports/real_sample_library_qc_summary_20260621.md`

The library aggregation now emits `real_sample_library_qc_comparison.tsv` and includes alignment-side `unmapped_rate`, `secondary_rate`, and `supplementary_rate`.

## Remote Execution

Remote mirror:

```text
/sg2/33.chenjiucheng/project/nano-cnvseq
```

Real-sample output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621
```

Pilot output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_pilot_20260621
```

qsub evidence:

| Job | Purpose | Result |
| --- | --- | --- |
| `4160772` | red test for real-sample comparison columns | failed as expected before implementation |
| `4160823` | focused aggregation test after implementation | passed |
| `4160847` | real-sample workflow dry-run | 64-job DAG built |
| `4160849` | one-real-sample pilot | completed 16/16 steps |
| `4161194` | full real-sample + baseline run | completed 64/64 steps |

Logs:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.out
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.err
```

## Result Summary

The full run generated all expected tables:

- `fastq_qc.tsv`
- `alignment_qc.tsv`
- `library_qc_summary.tsv`
- `real_sample_library_qc_comparison.tsv`
- `sample_bam_qc.tsv`
- `chromosome_coverage.tsv`
- `bin_coverage.tsv`
- `bin_uniformity_summary.tsv`
- `gc_bias_summary.tsv`
- `qc_decisions.tsv`
- `multi_sample_qc_summary.tsv`

Quickcheck outputs are `OK` for all five samples.

Real-sample comparison:

| sample_id | primary mapping | mapped-base conversion | depth | 1000kb zero bins | decision |
| --- | ---: | ---: | ---: | ---: | --- |
| `20260609_real1` | 0.871646 | 0.627856 | 1.684956 | 0 | WARN / needs review |
| `20260610_real2` | 0.820660 | 0.602708 | 0.847974 | 0 | WARN / needs review |
| `20260610_real3` | 0.873987 | 0.645313 | 0.599905 | 0 | WARN / needs review |

Baseline medians:

- primary mapping: 0.965322
- estimated autosome depth: 2.174638
- mapped-base conversion: 0.889423
- 1000kb MAD ratio: 0.024166

## Interpretation

The real samples are not failed. They are usable for exploratory downstream CNV signal review because estimated depth and 1000kb zero-bin rate pass. They are not cleanly CNV-ready because primary mapping is below 90% and mapped-base conversion is much lower than baseline.

Chromosome WARN rows should be handled as CNV-signal review inputs. `20260610_real3` has a strong chr6 high-coverage signal and should be inspected separately before treating it as either a biological event or a technical artifact.

## Next Step

Run a review-only downstream CNV pass on the three real-sample BAMs:

1. Produce chromosome-level aneuploidy z-scores and genome-wide CNV plots.
2. Review `20260610_real3` chr6 high-coverage behavior.
3. Investigate real-sample library loss with unmapped read composition and optional NanoPlot reports.

Continue to obey project boundaries: local edits/Git only, BS login node only for qsub and log/result inspection, compute nodes for analysis and tests.
