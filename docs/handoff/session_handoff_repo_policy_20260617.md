# Session Handoff: Repository Policy 2026-06-17

## Session Goal

Record the updated development boundary, confirmed remote paths, and GitHub remote after repository creation.

## Files Read

- `AGENTS.md`
- `REPO_MAP.md`
- `PLANS.md`
- `CURRENT_STATE.md`
- `docs/remote_server_rules.md`
- `docs/codex/context.md`
- `docs/plugin_rules.md`
- `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`
- `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`

## What Changed

- Local Windows is now documented as the intended Git repository and GitHub source authority.
- Canonical GitHub remote: `git@github.com:boksic1986/nano-cnvseq.git`.
- BS is documented as a debugging mirror only.
- `node005` is documented as a login/jump node only.
- Confirmed BS mirror root: `/sg2/33.chenjiucheng/project/nano-cnvseq`.
- Confirmed test/output root: `/sg2/33.chenjiucheng/nano-cnvseq_test`.
- Analysis, tests, and workflow debugging must be submitted to compute nodes with `qsub`.
- Local code debugging and local bioinformatics tests are forbidden by default.
- The project Python environment for remote jobs remains `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python`.

## What Did Not Change

- No code was implemented.
- No remote execution was started.
- No qsub jobs were submitted.
- Source PPTX/XLSX files were not modified.

## Verification Evidence

- Local Git check still reported no `.git` directory, so the local workspace has not yet been connected to `git@github.com:boksic1986/nano-cnvseq.git`.
- Project Skill frontmatter files were checked and still start with valid YAML frontmatter delimiters.
- Repository policy search confirmed the new `node005`, `qsub`, local Git authority, and local no-debugging rules are present in project control docs and Skills.

## Recommended Next Step

Initialize or connect local Git to `git@github.com:boksic1986/nano-cnvseq.git`, decide whether source PPTX/XLSX should be tracked, then use `/sg2/33.chenjiucheng/project/nano-cnvseq` as the sync mirror and `/sg2/33.chenjiucheng/nano-cnvseq_test` for compute-node outputs.
