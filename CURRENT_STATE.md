# CURRENT_STATE.md

## Purpose

This file is the rolling operational snapshot for Nano-cnvseq.

## Current Main Objective

Bootstrap a maintainable development context for the Nano-cnvseq project from the two current source artifacts:

- `齐碳测序仪CNV检测探索.pptx`
- `ncnv.xlsx`

Current work is documentation and project onboarding, not algorithm implementation.

## Current Active Task Domain

Project documentation, Codex context, local Skills, and plugin/server operating rules.

## Current Source Of Truth

Hard constraints:

- `AGENTS.md`

Structure and path truth:

- `REPO_MAP.md`

Plan truth:

- `PLANS.md`

Current snapshot:

- `CURRENT_STATE.md`

Supporting docs:

- `docs/README.md`
- `docs/analysis_workflow.md`
- `docs/remote_server_rules.md`
- `docs/plugin_rules.md`
- `docs/codex/context.md`

## Confirmed Facts

1. The local Windows workspace is the intended Git repository and GitHub source authority. The canonical GitHub remote already exists at `git@github.com:boksic1986/nano-cnvseq.git`.
2. The PPTX is an exploratory deck for Qitan nanopore CNV detection.
3. The XLSX includes CNVseq-100K metadata and report examples.
4. The current evidence supports low-depth whole-genome CNV exploration, including QC, alignment rate, depth, sex estimation, chromosome z-scores, and segment-level CNV calls.
5. Real-sample examples BC89-BC96 have depth around 0.17X-0.20X and alignment around 92.2%-93.9%.
6. The exploratory 500bp/1000bp samples have higher depth, about 1.4X and 3.1X.
7. A fresh local check still found no `.git` directory, so the local workspace has not yet been connected to the GitHub remote.
8. BS is a remote mirror for debugging only. `node005` is a login/jump node; analysis and tests must run on compute nodes through `qsub`.
9. The confirmed BS mirror path is `/sg2/33.chenjiucheng/project/nano-cnvseq`.
10. The confirmed remote test/output path is `/sg2/33.chenjiucheng/nano-cnvseq_test`.
11. The project has not yet defined production code entrypoints, tests, or a formal clinical validation protocol.

## Open Questions

1. When will the local workspace be initialized or connected to `git@github.com:boksic1986/nano-cnvseq.git`?
2. What aligner, reference genome, and binning strategy will be canonical?
3. Which bin sizes are supported for formal comparison: 100kb, 500kb, 1000kb, or another set?
4. What thresholds define exploratory, reportable, and confirmed CNV calls?
5. Which report examples may be used as validation labels after de-identification?

## First Recommended Next Step

Initialize or connect the local `.git` repository to `git@github.com:boksic1986/nano-cnvseq.git`, then begin implementation with BS sync to `/sg2/33.chenjiucheng/project/nano-cnvseq` and compute-node outputs under `/sg2/33.chenjiucheng/nano-cnvseq_test`.
