# Docs Guide

## Current Status

Nano-cnvseq is still an R&D workspace, but it now has two tested workflow slices: BAM-QC on existing BAMs and FASTQ -> minimap2 -> BAM-QC library QC on the 500bp/1000bp exploratory FASTQ directories. Docs must continue to distinguish executed workflow evidence from production validation.

## Recommended Reading Order

1. `../AGENTS.md`
2. `../REPO_MAP.md`
3. `../PLANS.md`
4. `../CURRENT_STATE.md`
5. `codex/context.md`
6. `project_structure.md`
7. `analysis_workflow.md`
8. `qc/low_depth_ont_bam_qc_design.md`
9. `qc/minimap2_library_qc.md`
10. `../reports/bam_qc_summary_20260618.md`
11. `../reports/minimap2_qc_summary_20260621.md`
12. `remote_server_rules.md`
13. `plugin_rules.md`
14. `handoff/README.md`
15. the latest relevant `handoff/session_handoff_*.md`

## What Each Doc Is For

- `analysis_workflow.md`
  - Working model for the future CNV analysis path from nanopore reads to QC, copy number, z-scores, CNV calls, and report comparison.
- `qc/low_depth_ont_bam_qc_design.md`
  - BAM-level QC design for low-depth ONT WGS CNV-seq, including metric layers, output tables, plot contracts, and Snakemake rule sketch.
- `qc/minimap2_library_qc.md`
  - FASTQ-to-BAM library-quality workflow using minimap2, seqkit, samtools, mosdepth, and the BAM-QC aggregation layer.
- `../reports/bam_qc_summary_20260618.md`
  - First executed BAM-QC result summary for the two existing exploratory BAMs.
- `../reports/minimap2_qc_summary_20260621.md`
  - First executed minimap2 library-QC result summary for the two exploratory FASTQ directories.
- `project_structure.md`
  - Current and planned repository layout.
- `remote_server_rules.md`
  - Adapted BS/NIPT/local boundary rules from nipt-sim.
- `plugin_rules.md`
  - How to use Superpowers, Data Analytics, GitHub, and project Skills in this workspace.
- `codex/context.md`
  - Compact Codex context loading guide.
- `handoff/`
  - Session continuity notes. Handoffs are evidence records, not replacements for `CURRENT_STATE.md`.

## Maintenance Rules

- Update `REPO_MAP.md` only when stable paths or structure change.
- Update `PLANS.md` only when phase gates or priority order change.
- Update `CURRENT_STATE.md` when current operational facts, blockers, or next steps change.
- Do not rewrite handoffs to look current; write a newer handoff.
- Do not copy personal names from source report examples into docs.
