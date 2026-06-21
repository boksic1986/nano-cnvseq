# Session Handoff: minimap2 Library QC - 2026-06-21

## Session Goal

Implement the minimap2 library-quality plan: install missing NanoPlot in the remote conda environment, add a FASTQ -> minimap2 -> BAM-QC Snakemake workflow, run a qsub pilot for the 500bp and 1000bp exploratory FASTQ directories, and record the evidence.

## Files Read

- `AGENTS.md`
- `docs/README.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
- `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`
- existing BAM-QC workflow and aggregation files
- remote old CNV scripts under `/sg2/31.hanyue/project/CNV/`

## What Changed

- Added `configs/minimap2_qc_samples.tsv`.
- Added `configs/minimap2_qc_config.yaml`.
- Added `workflow/Snakefile.minimap2_qc`.
- Added `workflow/scripts/aggregate_library_qc.py`.
- Added `tests/test_aggregate_library_qc.py`.
- Added qsub wrappers:
  - `workflow/qsub/install_nanoplot.sh`
  - `workflow/qsub/dry_run_minimap2_qc.sh`
  - `workflow/qsub/run_minimap2_qc.sh`
  - `workflow/qsub/run_library_qc_tests.sh`
- Added `docs/qc/minimap2_library_qc.md`.
- Added `reports/minimap2_qc_summary_20260621.md`.
- Added `.gitattributes` to keep workflow scripts and configs LF-normalized for BS.
- Updated project state, plan, repo map, docs guide, Codex context, and structure docs.

## What Did Not Change

- No source PPTX/XLSX files were modified.
- No local bioinformatics tests or pipeline runs were executed.
- No Git operations were run on BS.
- No production, reference, or old-result directories were written.

## Key Findings

- Remote `nipttest` already had minimap2, samtools, mosdepth, bedtools, seqkit, snakemake, Rscript, pysam, pandas, numpy, and polars.
- `NanoPlot 1.47.1` was installed and verified through a compute-node qsub job.
- The old CNV mapping script used the same core mapping pattern selected for v1: `minimap2 -ax map-ont` followed by `samtools sort/index`.
- The two exploratory FASTQ directories produced PASS library-QC results.

## Generated Remote Paths

- Environment logs:
  - `/sg2/33.chenjiucheng/nano-cnvseq_test/env_setup/logs/`
- minimap2 pilot root:
  - `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc`
- final pilot tables:
  - `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc/tables`

## Verification Evidence

- qsub `4160760`: NanoPlot installation and version check completed; `NanoPlot 1.47.1`.
- qsub `4160764`: `python -m unittest tests.test_aggregate_library_qc -v` passed.
- qsub `4160766`: Snakemake dry-run built a 28-job DAG.
- qsub `4160767`: minimap2 pilot workflow completed 28/28 Snakemake steps.
- qsub `4160770`: closeout rerun of `python -m unittest tests.test_aggregate_library_qc -v` passed.
- Final output tables included `fastq_qc.tsv`, `alignment_qc.tsv`, `library_qc_summary.tsv`, and the seven BAM-QC tables.

Pilot library summary:

| sample_id | fragment | primary mapping | depth | 1000kb zero bins | 1000kb MAD ratio | status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `20260604_500bp` | 500bp | 0.970740 | 1.304840 | 0 | 0.024194 | PASS |
| `20260605_1000bp` | 1000bp | 0.959904 | 3.044437 | 0 | 0.024138 | PASS |

## Risks And Open Questions

- Real-sample low-depth FASTQ directories still need to be added and run.
- Duplicate rate is currently flag-based; decide whether to add markdup or another duplicate-estimation method.
- NanoPlot is installed but optional in v1; decide whether to add required per-sample NanoPlot report outputs.
- v1 uses fixed minimap2 map-ont parameters; mapper-parameter comparison is deferred.

## Recommended Next Step

Extend `configs/minimap2_qc_samples.tsv` with the real-sample FASTQ directories, rerun `workflow/qsub/run_minimap2_qc.sh`, and write a real-sample library-QC comparison report.
