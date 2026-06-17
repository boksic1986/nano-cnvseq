# Nano-cnvseq Docs Bootstrap Design

## Goal

Create a lightweight but usable development context for Nano-cnvseq without pretending the current workspace already has code, Git, or verified remote roots.

## Inputs

- local PPTX and XLSX source artifacts
- nipt-sim remote/server and workflow docs
- installed Superpowers, Data Analytics, GitHub, and Skill Creator guidance

## Design

The documentation set uses the nipt-sim structure in a smaller form:

- `AGENTS.md` owns hard safety and project rules.
- `REPO_MAP.md`, `PLANS.md`, and `CURRENT_STATE.md` split structure, plan, and rolling state.
- `docs/` stores analysis, remote, plugin, Codex, and handoff guidance.
- `.agents/skills/` stores task-triggered project methods.

Remote rules are adapted as pending-verification defaults, not confirmed facts. Patient names from XLSX examples are excluded from generated docs.

## Verification Plan

Docs-only verification requires:

- generated files exist
- Skill frontmatter validates
- no template placeholders remain
- key docs read coherently

## Scope Boundary

This bootstrap does not implement CNV algorithms, initialize Git, sync remote files, or run bioinformatics pipelines.

