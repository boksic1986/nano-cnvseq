# PLANS.md

## Purpose

This file records the current Nano-cnvseq plan and phase gates.

## Phase 0: Context Bootstrap

Status: `in_progress`

Owner:

- local Codex session

Goal:

- create project context docs, Skills, remote rules, plugin rules, and a handoff baseline.

Entry criteria:

- local source artifacts are available
- nipt-sim remote/server conventions are readable

Exit criteria:

- top-level context docs exist
- `.agents/skills/` has project Skills
- `docs/` has analysis, remote, plugin, and handoff guidance
- generated Skill frontmatter validates
- no template placeholder text remains in generated docs

## Phase 1: Repository Initialization

Status: `proposed`

Goal:

- connect `D:\pipeline\Nano-cnvseq` to the existing GitHub repository and use it as the local Git authority.

Required decisions:

- local Git initialization and remote connection workflow
- whether source PPTX/XLSX remain tracked or move to a controlled data area

## Phase 2: Analysis Design

Status: `proposed`

Goal:

- define the first reproducible CNV workflow from FASTQ to QC, binned CN, chromosome z-score, segment calls, and report comparison.

Required artifacts:

- design under `docs/superpowers/specs/`
- implementation plan under `docs/superpowers/plans/`
- fixture policy for de-identified examples
- validation criteria for QC, sex estimation, aneuploidy, and sub-chromosomal CNV calls

## Phase 3: Minimal Implementation

Status: `proposed`

Goal:

- implement the smallest tested pipeline slice after Phase 2 is approved.

Candidate first slice:

- parse a small binned count table or generated fixture
- normalize copy number
- produce chromosome-level z-scores
- emit a validation summary

## Deferred

- production deployment
- clinical threshold locking
- formal sensitivity/specificity claims
- direct writes to production result/reference/baseline paths
- local code debugging or local bioinformatics tests
