# minimap2 Library QC

## Purpose

This workflow estimates how much raw FASTQ library signal survives into usable genome-wide BAM signal before downstream CNV analysis. It complements the BAM-QC slice by adding the upstream FASTQ -> minimap2 -> sorted BAM path.

This is an exploratory R&D workflow. It is not a clinical validation protocol.

## Execution Boundary

- Local Windows: edit files, manage Git, inspect docs only.
- BS `node005`: sync mirror, submit qsub, inspect logs and outputs.
- Compute nodes: install environment packages, run minimap2, run Snakemake checks.
- Exploratory pilot output root: `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc`.
- Real-sample comparison output root: `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621`.
- Barcode-level comparison output root: `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622`.

Do not run analysis directly on `node005`.

## Remote Environment

The workflow uses the `nipttest` conda environment:

```text
/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest
```

Confirmed tools:

- minimap2 2.31-r1302
- samtools 1.23
- mosdepth 0.3.13
- bedtools 2.31.1
- seqkit 2.13.0
- snakemake 7.32.4
- Rscript 4.3.3
- NanoPlot 1.47.1

`NanoPlot` was added by `workflow/qsub/install_nanoplot.sh`. The v1 workflow records FASTQ metrics with `seqkit stats`; NanoPlot is available for optional per-sample visual reports.

## Inputs

Manifest:

```text
configs/minimap2_qc_samples.tsv
```

Required columns:

- `sample_id`
- `fragment_class`
- `fastq_dir`
- `fastq_paths`, optional semicolon-delimited explicit FASTQ list
- `reference_fasta`
- `reference_fai`
- `expected_sex`
- `expected_depth_class`

Current pilot inputs:

- `20260604_500bp`
- `20260605_1000bp`

Real-sample comparison manifest:

```text
configs/minimap2_qc_real_samples.tsv
```

Additional real-sample inputs:

- `20260609_real1`
- `20260610_real2`
- `20260610_real3`

The real-sample manifest adds `sample_role` so the aggregation layer can keep `baseline` and `real` samples separate.

Barcode-level manifests:

```text
configs/minimap2_qc_barcode_samples.tsv
configs/minimap2_qc_barcode_components.tsv
```

The barcode-level run keeps `20260604_500bp` and `20260605_1000bp` as run-level baselines and creates eight merged barcode samples, `BC89` through `BC96`. Each barcode sample uses the three pass `BCxx.fastq` files from the real-sample chip/runs. `BCxx_fail.fastq`, `none.fastq`, and `none_fail.fastq` are excluded from minimap2 and tracked only in `barcode_component_fastq_qc.tsv`.

Reference:

```text
/sg2/31.hanyue/genome/human_GRCh38_no_alt_analysis_set/human_GRCh38_no_alt_analysis_set.fasta
```

## Workflow

Entrypoint:

```text
workflow/Snakefile.minimap2_qc
```

Main steps:

1. Discover FASTQ files per sample directory, or write explicit `fastq_paths` into the sample file list.
2. Stream FASTQ files into `seqkit stats -a -T -`.
3. Stream FASTQ files into `minimap2 -ax map-ont`.
4. Sort and index alignments with `samtools sort/index`.
5. Run `samtools quickcheck`, `flagstat`, `stats`, and `idxstats`.
6. Run `mosdepth` over chromosomes and 100kb, 500kb, and 1000kb bins.
7. Reuse `workflow/scripts/aggregate_bam_qc.py` for BAM-QC tables.
8. Use `workflow/scripts/aggregate_library_qc.py` to join FASTQ, alignment, and bin-uniformity metrics.

## Output Tables

The workflow emits:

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
- `barcode_component_fastq_qc.tsv`
- `barcode_library_qc_summary.tsv`
- `barcode_library_qc_comparison.tsv`

The library summary focuses on:

- FASTQ read count and total bases.
- FASTQ mean read length, N50, Q20, and Q30.
- Primary mapping rate.
- Mapped primary reads and bases.
- Estimated autosome depth.
- 1000kb zero-bin rate and MAD ratio.
- Final sample/library QC status.

`real_sample_library_qc_comparison.tsv` focuses on real samples only and compares them with in-batch baseline medians for mapping, mapped-base conversion, depth, and 1000kb bin uniformity.

`barcode_library_qc_comparison.tsv` is the barcode-level alias of the same comparison contract. In the barcode run, real samples are `BC89` through `BC96`.

## qsub Commands

Install NanoPlot:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/install_nanoplot.sh
```

Dry-run the workflow:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/dry_run_minimap2_qc.sh
```

Run the pilot:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_minimap2_qc.sh
```

Dry-run the real-sample comparison:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/dry_run_minimap2_qc_real.sh
```

Run a one-real-sample pilot:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_minimap2_qc_real_pilot.sh
```

Run the full real-sample comparison:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_minimap2_qc_real.sh
```

Dry-run the barcode-level comparison:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/dry_run_minimap2_qc_barcode.sh
```

Run the BC89 barcode pilot:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_minimap2_qc_barcode_pilot.sh
```

Run the full barcode-level comparison:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_minimap2_qc_barcode.sh
```

Run the focused aggregation test:

```bash
qsub /sg2/33.chenjiucheng/project/nano-cnvseq/workflow/qsub/run_library_qc_tests.sh
```

## Current Caveats

- Duplicate rate is flag-based. Because this workflow does not run a dedicated duplicate-marking step, duplicate flags should not be treated as a full library duplicate estimate.
- v1 uses fixed `minimap2 -ax map-ont` parameters and does not benchmark alternate aligner settings.
- The first pilot covers only two exploratory high-depth directories, not the real-sample cohort.
- NanoPlot is installed but not mandatory in the v1 Snakemake DAG.
- The 500bp and 1000bp baselines are run-level datasets. They have no barcode FASTQ and should not be treated as barcode-level biological controls.

## Current Real-Sample Result

The full real-sample comparison completed as qsub job `4161194` under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621
```

All three real samples are currently `WARN / needs review`, not `FAIL`. Their depth and 1000kb zero-bin gates pass, but primary mapping rates remain in the 80%-90% WARN band and mapped-base conversion is lower than the two baselines.

## Current Barcode-Level Result

The corrected barcode-level comparison completed as qsub job `4162119` under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622
```

Validation summary:

- Snakemake completed `125 of 125` steps.
- 10 sorted BAM files were generated.
- 10 `samtools quickcheck` files reported `OK`.
- `barcode_component_fastq_qc.tsv` has 48 component rows plus header.
- `barcode_library_qc_summary.tsv` has two run-level baselines plus eight barcode samples.
- `barcode_library_qc_comparison.tsv` has eight barcode-sample rows.
- Every barcode has three pass and three fail component rows.
- The main barcode FASTQ lists contain zero `_fail` or `none` FASTQ references.

Current barcode QC calls:

- `BC89` and `BC93` are `CNV-ready`.
- `BC90`, `BC91`, `BC92`, `BC94`, `BC95`, and `BC96` are `needs review`.
- No barcode sample is `not ready`.

The `needs review` calls are driven by primary mapping rates just below the 0.90 PASS threshold. All barcode samples pass depth and 1000kb zero-bin gates; estimated autosome depth is 0.342925X-0.397609X and 1000kb zero-bin rate is 0.
