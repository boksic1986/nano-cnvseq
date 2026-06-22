# Project Structure

## Current Structure

```text
Nano-cnvseq/
  .gitattributes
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

The local Git repository has been initialized and tracks the GitHub remote. There is still no `src/` package; workflow scripts and focused tests live under `workflow/` and `tests/`.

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
    minimap2_library_qc.md
  codex/
    context.md
  handoff/
    README.md
    session_handoff_docs_bootstrap_20260617.md
    session_handoff_env_setup_20260618.md
    session_handoff_bam_qc_design_20260618.md
    session_handoff_minimap2_library_qc_20260621.md
    session_handoff_real_sample_library_qc_20260621.md
    session_handoff_barcode_library_qc_20260622.md
    session_handoff_cnv_signal_review_20260622.md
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
  minimap2_qc_config.yaml
  minimap2_qc_real_config.yaml
  minimap2_qc_real_pilot_config.yaml
  minimap2_qc_real_pilot_samples.tsv
  minimap2_qc_real_samples.tsv
  minimap2_qc_samples.tsv
  minimap2_qc_barcode_config.yaml
  minimap2_qc_barcode_samples.tsv
  minimap2_qc_barcode_components.tsv
  minimap2_qc_barcode_pilot_config.yaml
  minimap2_qc_barcode_pilot_samples.tsv
  minimap2_qc_barcode_pilot_components.tsv
  cnv_review_barcode_config.yaml
  cnv_review_barcode_samples.tsv
  cnv_review_barcode_pilot_config.yaml
  cnv_review_barcode_pilot_samples.tsv
  cnv_review_expected_categories.tsv
```

## Workflow And Tests

```text
workflow/
  Snakefile
  Snakefile.minimap2_qc
  Snakefile.cnv_review
  scripts/
    aggregate_bam_qc.py
    aggregate_library_qc.py
    aggregate_cnv_review.py
    write_fastq_file_list.py
  qsub/
    dry_run_minimap2_qc.sh
    dry_run_minimap2_qc_real.sh
    install_nanoplot.sh
    run_bam_qc.sh
    run_library_qc_tests.sh
    run_minimap2_qc.sh
    run_minimap2_qc_real.sh
    run_minimap2_qc_real_pilot.sh
    rerun_bam_qc_aggregate.sh
    dry_run_minimap2_qc_barcode.sh
    run_minimap2_qc_barcode_pilot.sh
    run_minimap2_qc_barcode.sh
    dry_run_cnv_review_barcode.sh
    run_cnv_review_barcode_pilot.sh
    run_cnv_review_barcode.sh
    run_cnv_review_tests.sh
tests/
  test_aggregate_bam_qc.py
  test_aggregate_library_qc.py
  test_aggregate_cnv_review.py
  test_write_fastq_file_list.py
reports/
  bam_qc_summary_20260618.md
  minimap2_qc_summary_20260621.md
  real_sample_library_qc_summary_20260621.md
  barcode_library_qc_summary_20260622.md
  barcode_cnv_signal_review_20260622.md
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
