# Plugin And Skill Rules

## Purpose

This file explains how Codex should use project Skills and installed plugins while working on Nano-cnvseq.

## Priority

1. User instructions
2. `AGENTS.md`
3. project Skills in `.agents/skills/`
4. plugin skills such as Superpowers, Data Analytics, and GitHub
5. general Codex behavior

If a plugin Skill conflicts with `AGENTS.md`, follow `AGENTS.md` and record the conflict.

## Superpowers

Use Superpowers for engineering discipline:

- `superpowers:using-superpowers`: check relevant Skills before task actions.
- `superpowers:brainstorming`: use before creative feature/workflow design; keep design scope explicit.
- `superpowers:writing-plans`: use for multi-step implementation plans.
- `superpowers:test-driven-development`: use before feature or bugfix code.
- `superpowers:systematic-debugging`: use for unexpected behavior or failing tests.
- `superpowers:verification-before-completion`: use before claiming work is complete or passing.
- `superpowers:requesting-code-review`: use before merge-ready or high-risk completion.

Project adaptation:

- docs-only bootstrap can be verified with readability, placeholder, structure, and Skill validation checks.
- future code changes should use tests first unless the user explicitly approves an exception.
- do not run local code debugging or local bioinformatics tests.
- do not claim remote pipeline success without fresh qsub job evidence from compute-node logs or outputs.

## Data Analytics

Use Data Analytics when the task is source-backed analytical work, such as:

- analyzing QC tables
- comparing bin sizes or sample groups
- building validation reports
- visualizing CNV metrics
- designing KPI-like quality gates for sequencing or calling performance
- creating dashboards or durable analytical reports

Project rules:

- preserve source paths, scripts, and generated tables used for conclusions.
- prefer reproducible notebooks or scripts for non-trivial calculations.
- clearly label exploratory results versus validated conclusions.
- avoid exposing personal names from `ncnv.xlsx`.
- when building report artifacts, include source metadata and caveats.

Do not use Data Analytics as a substitute for formal wet-lab, clinical, or production validation.

## GitHub

Use the GitHub plugin/connector for:

- repository orientation after a Git remote exists
- PR metadata
- PR creation after a branch is pushed
- PR comments, review state, labels, and issue summaries

Use local Git for:

- current branch
- local diff
- commit creation
- push attempts, when connector cannot cover the operation

Project rules:

- local Windows is the intended Git repository and GitHub source authority.
- the canonical GitHub remote is `git@github.com:boksic1986/nano-cnvseq.git`.
- connect the local repository before code development, branch closeout, or PR work.
- BS is only a debugging mirror after sync and must not be treated as Git authority.
- never auto-merge a PR.
- report network/auth failures instead of creating workaround branches.
- do not stage source PPTX/XLSX or generated reports blindly; decide tracking policy first.

## Project Skills

Use:

- `nano-cnvseq-session-handoff` for context recovery and handoff writing.
- `nano-cnvseq-analysis-and-validation` for CNV workflow, QC, calling, validation, and reporting tasks.
- `nano-cnvseq-branch-closeout` for branch/PR closeout once Git exists.

Project Skills do not override server safety boundaries.
