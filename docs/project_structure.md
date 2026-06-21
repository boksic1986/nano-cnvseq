# Project Structure

## Current Structure

```text
Nano-cnvseq/
  AGENTS.md
  README.md
  REPO_MAP.md
  PLANS.md
  CURRENT_STATE.md
  ncnv.xlsx
  齐碳测序仪CNV检测探索.pptx
  configs/
  docs/
  reports/
  tests/
  workflow/
  .agents/
```

The local Git repository has been initialized and tracks the GitHub remote. There is still no `src/` or `tests/` implementation tree.

## Generated Documentation

```text
docs/
  README.md
  analysis_workflow.md
  project_structure.md
  remote_server_rules.md
  plugin_rules.md
  qc/
    low_depth_ont_bam_qc_design.md
  codex/
    context.md
  handoff/
    README.md
    session_handoff_docs_bootstrap_20260617.md
    session_handoff_env_setup_20260618.md
    session_handoff_bam_qc_design_20260618.md
  superpowers/
    specs/
      2026-06-17-docs-bootstrap-design.md
      2026-06-18-bam-qc-design.md
    plans/
```

## Configuration And Metric Catalogs

```text
configs/
  bam_qc_config.yaml
  bam_qc_metric_catalog.tsv
  bam_qc_samples.tsv
  canonical_chroms.grch38.bed
  canonical_chroms.grch38.tsv
```

## Workflow And Tests

```text
workflow/
  Snakefile
  scripts/
    aggregate_bam_qc.py
  qsub/
    run_bam_qc.sh
    rerun_bam_qc_aggregate.sh
tests/
  test_aggregate_bam_qc.py
reports/
  bam_qc_summary_20260618.md
```

## Project Skills

```text
.agents/
  skills/
    nano-cnvseq-analysis-and-validation/
      SKILL.md
      agents/openai.yaml
    nano-cnvseq-session-handoff/
      SKILL.md
      agents/openai.yaml
    nano-cnvseq-branch-closeout/
      SKILL.md
      agents/openai.yaml
```

## Planned Implementation Layout

Use this only after Phase 1/2 decisions are made:

```text
src/
  nano_cnvseq/
    qc.py
    binning.py
    normalization.py
    segmentation.py
    calling.py
    reporting.py
tests/
  fixtures/
configs/
examples/
reports/
```

Do not create implementation directories just for appearance. Create them when a design and tests require them.
