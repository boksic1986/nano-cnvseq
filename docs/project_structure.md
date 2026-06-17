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
  docs/
  .agents/
```

At bootstrap time there is no `src/`, `tests/`, or `.git/`.

## Generated Documentation

```text
docs/
  README.md
  analysis_workflow.md
  project_structure.md
  remote_server_rules.md
  plugin_rules.md
  codex/
    context.md
  handoff/
    README.md
    session_handoff_docs_bootstrap_20260617.md
  superpowers/
    specs/
    plans/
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

