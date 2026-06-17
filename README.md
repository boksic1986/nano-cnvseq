# Nano-cnvseq

Nano-cnvseq is an early-stage workspace for exploring CNVseq-style copy-number analysis on Qitan nanopore sequencing data.

The current local workspace contains source evidence rather than implementation code:

- `齐碳测序仪CNV检测探索.pptx`: exploratory slides for nanopore read QC, chromosome-level aneuploidy, sub-chromosomal CNV calls, bin-size comparison, and real-sample QC.
- `ncnv.xlsx`: sample/order metadata and de-identified CNV report examples used to understand expected reporting categories.

This directory is not currently a Git repository. Treat it as a project bootstrap workspace until code, tests, and remote mirrors are initialized.

## Start Here

For Codex or agentic development, read in this order:

1. `AGENTS.md`
2. `REPO_MAP.md`
3. `CURRENT_STATE.md`
4. `PLANS.md`
5. `docs/README.md`
6. `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
7. `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`

## Current Goal

Build a reproducible development context for converting the existing exploratory materials into a maintainable CNV analysis project:

- preserve confirmed facts from the PPTX/XLSX inputs
- keep remote execution boundaries compatible with the NIPT/nipt-sim server rules
- define Codex context documents and project Skills
- avoid production-path writes until a remote Nano-cnvseq root is explicitly verified

