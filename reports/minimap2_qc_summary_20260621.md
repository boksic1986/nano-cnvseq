# minimap2 Library QC Summary - 2026-06-21

## Scope

This report summarizes the first executed FASTQ -> minimap2 -> BAM-QC pilot for the two exploratory Qitan nanopore CNV sample directories.

Remote output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc
```

Workflow:

```text
workflow/Snakefile.minimap2_qc
```

## Environment Evidence

Confirmed in the remote `nipttest` conda environment:

| Tool | Version |
| --- | --- |
| minimap2 | 2.31-r1302 |
| samtools | 1.23 |
| mosdepth | 0.3.13 |
| seqkit | 2.13.0 |
| Rscript | 4.3.3 |
| NanoPlot | 1.47.1 |

NanoPlot was installed through qsub job `4160760` using `workflow/qsub/install_nanoplot.sh`.

## qsub Evidence

| Job | Purpose | Result |
| --- | --- | --- |
| `4160764` | `tests.test_aggregate_library_qc` | passed |
| `4160766` | Snakemake dry-run | 28-job DAG built |
| `4160767` | minimap2 pilot workflow | completed 28/28 steps |
| `4160770` | closeout rerun of `tests.test_aggregate_library_qc` | passed |

The full pilot log is under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc/logs/minimap2_qc_run.err
```

## Output Tables

The workflow generated these tables:

| Table | Purpose |
| --- | --- |
| `fastq_qc.tsv` | FASTQ yield, read length, and Q-score summary |
| `alignment_qc.tsv` | primary mapping and mapped-base conversion metrics |
| `library_qc_summary.tsv` | compact FASTQ + alignment + BAM-QC status table |
| `sample_bam_qc.tsv` | BAM structural and alignment QC |
| `chromosome_coverage.tsv` | per-chromosome depth |
| `bin_coverage.tsv` | per-bin depth |
| `bin_uniformity_summary.tsv` | bin-depth uniformity by bin size |
| `gc_bias_summary.tsv` | GC-depth summaries |
| `qc_decisions.tsv` | pass/warn/fail metric decisions |
| `multi_sample_qc_summary.tsv` | group-level summary by fragment class |

## Key Results

| sample_id | fragment | FASTQ reads | FASTQ bases | mean length | N50 | Q20 % | primary mapping | mapped bases | depth | 1000kb zero bins | 1000kb MAD ratio | status |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `20260604_500bp` | 500bp | 11,708,029 | 4,262,643,538 | 364.1 | 392 | 79 | 0.970740 | 3,751,415,901 | 1.304840 | 0 | 0.024194 | PASS |
| `20260605_1000bp` | 1000bp | 23,074,392 | 9,738,498,624 | 422.0 | 483 | 77 | 0.959904 | 8,752,761,865 | 3.044437 | 0 | 0.024138 | PASS |

FASTQ-to-primary-mapped-base conversion:

- `20260604_500bp`: 0.880068 mapped primary bases per FASTQ base.
- `20260605_1000bp`: 0.898779 mapped primary bases per FASTQ base.

minimap2 runtime evidence:

- `20260604_500bp`: 441.958 seconds real time, peak RSS 11.672 GB.
- `20260605_1000bp`: 913.446 seconds real time, peak RSS 11.762 GB.

## Interpretation

Both exploratory libraries pass the v1 library-QC gates. The 1000bp sample has higher raw yield and depth, while both samples have strong primary mapping rates and near-zero 1000kb zero-bin rates.

The key added signal versus BAM-only QC is the FASTQ-to-primary-mapped-base conversion: both samples retain about 88%-90% of raw FASTQ bases as primary mapped bases, supporting their use for downstream CNV coverage analysis.

## Caveats

- This is a two-sample pilot, not a real-sample threshold calibration.
- Duplicate rate is flag-based and should not be interpreted as a full duplicate estimate without a dedicated duplicate-marking or duplicate-estimation step.
- NanoPlot is installed for optional FASTQ visualization, but the v1 DAG uses `seqkit stats` as the required FASTQ QC table source.
- CNV readiness here means coverage/QC readiness, not validated CNV calling performance.

## Recommended Next Step

Add the real-sample FASTQ directories to `configs/minimap2_qc_samples.tsv`, rerun the minimap2 workflow through qsub, and compare real-sample yield, mapping conversion, depth, and bin uniformity against these two pilot baselines.
