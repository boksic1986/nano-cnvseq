# REPO_MAP.md

## Purpose

This file maps the current Nano-cnvseq workspace, source artifacts, planned directories, remote boundaries, and active documentation surfaces.

## Repository Boundary

### Local root

- `D:\pipeline\Nano-cnvseq`

Current status:

- project policy: local Windows is the Git repository and GitHub source authority
- canonical GitHub remote: `git@github.com:boksic1986/nano-cnvseq.git`
- current filesystem must contain `.git` before code development starts
- contains source evidence and generated development documentation

### Source artifacts

- `齐碳测序仪CNV检测探索.pptx`
  - exploratory Qitan nanopore CNV deck
- `ncnv.xlsx`
  - CNVseq-100K sample metadata and report examples

### Generated context and docs

- `AGENTS.md`
- `README.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `docs/`
- `.agents/skills/`

## Remote Roots

Current remote policy:

- BS is a mirror for debugging after local Git sync, not the source of truth.
- `node005` is a login/jump node only.
- Analysis and tests must be submitted to compute nodes with `qsub`.
- Local Windows must not run code debugging or bioinformatics tests.

Confirmed remote roots:

- BS code/docs mirror root:
  - `/sg2/33.chenjiucheng/project/nano-cnvseq`
- compute-node test/output root:
  - `/sg2/33.chenjiucheng/nano-cnvseq_test`
- shared BS Python:
  - `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python`

## Active Documentation Families

### Project control

- `AGENTS.md`: safety boundaries and global rules
- `REPO_MAP.md`: project structure and path truth
- `PLANS.md`: current plan and phase gates
- `CURRENT_STATE.md`: current operational snapshot

### Codex context

- `docs/codex/context.md`
- `docs/plugin_rules.md`
- `.agents/skills/`

### Analysis methods

- `docs/analysis_workflow.md`
- `docs/project_structure.md`

### Remote rules

- `docs/remote_server_rules.md`

### Continuity

- `docs/handoff/README.md`
- `docs/handoff/session_handoff_*.md`

## Planned Code Areas

These directories do not need to exist until implementation begins:

- `src/`
  - CNV pipeline code, parsing, QC, binning, segmentation, calling
- `tests/`
  - unit tests and fixture-based checks
- `configs/`
  - reference paths, bin sizes, thresholds, and remote execution configs
- `examples/`
  - sanitized small examples and expected outputs
- `reports/`
  - generated exploratory reports, kept separate from source evidence

## Current Data Concepts

Expected future pipeline artifacts:

- raw or clean nanopore FASTQ
- alignment outputs
- per-read QC summaries
- per-bin count tables
- GC/mappability corrected bin tables
- copy-number profiles
- chromosome-level z-score tables
- segment-level CNV calls
- sex-estimation output
- sample comparison and concordance metrics
- report-review tables linked to known CNV classifications
