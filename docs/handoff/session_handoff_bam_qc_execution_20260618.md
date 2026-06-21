# Session Handoff: BAM QC Execution 2026-06-18

## Session Goal

Execute the BAM-QC statistics workflow according to the low-depth ONT BAM-QC design.

## Files Read

- `AGENTS.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `docs/analysis_workflow.md`
- `docs/remote_server_rules.md`
- `docs/qc/low_depth_ont_bam_qc_design.md`
- `configs/bam_qc_metric_catalog.tsv`
- `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`

## What Changed

- Added a tested BAM-QC Snakemake workflow:
  - `workflow/Snakefile`
  - `workflow/scripts/aggregate_bam_qc.py`
  - `workflow/qsub/run_bam_qc.sh`
  - `workflow/qsub/rerun_bam_qc_aggregate.sh`
- Added BAM-QC runtime configs:
  - `configs/bam_qc_config.yaml`
  - `configs/bam_qc_samples.tsv`
  - `configs/canonical_chroms.grch38.tsv`
  - `configs/canonical_chroms.grch38.bed`
- Added unit test:
  - `tests/test_aggregate_bam_qc.py`
- Added run summary:
  - `reports/bam_qc_summary_20260618.md`

## Remote Inputs

- `/sg2/31.hanyue/project/CNV/Alignment/20260604_500bp.sorted.bam`
- `/sg2/31.hanyue/project/CNV/Alignment/20260604_500bp.sorted.bam.bai`
- `/sg2/31.hanyue/project/CNV/Alignment/20260605_1000bp.sorted.bam`
- `/sg2/31.hanyue/project/CNV/Alignment/20260605_1000bp.sorted.bam.bai`
- reference: `/sg2/31.hanyue/genome/human_GRCh38_no_alt_analysis_set/human_GRCh38_no_alt_analysis_set.fasta`
- bins and annotations: `/sg2/31.hanyue/project/CNV/CNV_Analysis/bins/grch38.*`

## Remote Outputs

Output root:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc
```

Final tables:

- `tables/sample_bam_qc.tsv`
- `tables/chromosome_coverage.tsv`
- `tables/bin_coverage.tsv`
- `tables/bin_uniformity_summary.tsv`
- `tables/gc_bias_summary.tsv`
- `tables/qc_decisions.tsv`
- `tables/multi_sample_qc_summary.tsv`

## Verification Evidence

- RED test job `4125775`: failed because aggregator implementation was missing.
- GREEN test job `4125939`: passed after implementing `aggregate_bam_qc.py`.
- Autosome-only uniformity RED job `4126408`: failed because sex chromosomes were still counted in bin uniformity.
- Autosome-only uniformity GREEN job `4126432`: passed after restricting uniformity to autosomes.
- Annotation RED job `4126472`: failed because excluded/GC annotation inputs were unsupported.
- Annotation GREEN job `4126493`: passed after adding annotation support.
- Snakemake dry-run job `4125958`: DAG built with 18 jobs.
- Full BAM-QC job `4126051`: completed 18/18 steps.
- Aggregate refresh job `4126508`: completed 2/2 steps after applying annotation-aware usable-bin logic.

## Key Results

- `20260604_500bp`: PASS, mapping rate 0.970740, estimated autosome depth 1.304840x.
- `20260605_1000bp`: PASS, mapping rate 0.959904, estimated autosome depth 3.044437x.
- Usable-autosome zero-bin rate passed at 100kb, 500kb, and 1000kb after excluding problematic bins.
- Raw chromosome coverage review flags remain in `chromosome_coverage.tsv`, especially chr14/chr15/chr22 and chrY.

## What Did Not Change

- No local BAM processing was run.
- No production directories were written.
- Real-sample FASTQs were not aligned in this run.
- GC correction residual metrics are not yet implemented.

## Recommended Next Step

Align the real-sample FASTQs to BAMs under the approved BS test root, extend `configs/bam_qc_samples.tsv`, and rerun the same BAM-QC workflow for the real-sample cohort.
