# Session Handoff: BAM QC Design 2026-06-18

## Session Goal

Design a literature- and GitHub-informed BAM-QC layer for Nano-cnvseq low-depth ONT WGS CNV-seq data.

## Files Read

- `AGENTS.md`
- `docs/README.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `docs/analysis_workflow.md`
- `docs/remote_server_rules.md`
- `docs/handoff/README.md`
- `docs/handoff/session_handoff_env_setup_20260618.md`
- `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
- `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`

## External References Reviewed

- QDNAseq Bioconductor package and vignette.
- ONT/EPI2ME `wf-human-variation` GitHub `run_qdnaseq.r`.
- mosdepth paper and GitHub repository.
- samtools manuals for `quickcheck`, `flagstat`, `stats`, and `idxstats`.
- WisecondorX GitHub documentation.

## What Changed

- Added `docs/qc/low_depth_ont_bam_qc_design.md`.
- Added `configs/bam_qc_metric_catalog.tsv`.
- Added `docs/superpowers/specs/2026-06-18-bam-qc-design.md`.

## Key Findings

- The current BAM-QC design should treat 500bp and 1000bp as fragment-length sample classes.
- CNV coverage bins should remain independent analysis settings, initially 100kb, 500kb, and 1Mb.
- The QC layer should combine `samtools` integrity/alignment summaries and `mosdepth` chromosome/fixed-bin depth.
- Duplicate metrics need cautious ONT interpretation: duplicate flags are meaningful only if duplicate marking happened, and start-site collisions are only a proxy.
- No actual BAM QC plots were generated in this session because no BAM-QC result tables were produced.

## Generated Paths

- `configs/bam_qc_metric_catalog.tsv`
- `docs/qc/low_depth_ont_bam_qc_design.md`
- `docs/superpowers/specs/2026-06-18-bam-qc-design.md`

## Verification Evidence

- Documentation-only work; no local BAM processing or Snakemake debugging was run.
- The design aligns with the current local/BS policy: local docs and Git authority, remote compute only through `qsub`.

## Risks And Open Questions

- `r-base` availability in `nipttest` still depends on the previously submitted qsub install job unless verified separately.
- Reference genome build, bin BEDs, blacklist resources, and GC/mappability annotations still need to be frozen.
- Provisional thresholds require empirical calibration on 500bp and 1000bp development cohorts.

## Recommended Next Step

Approve or adjust the BAM-QC output contract, then implement the first Snakemake slice for `samtools quickcheck`, `flagstat`, `stats`, `idxstats`, `mosdepth`, and QC aggregation. Run the workflow only on BS compute nodes through `qsub`.
