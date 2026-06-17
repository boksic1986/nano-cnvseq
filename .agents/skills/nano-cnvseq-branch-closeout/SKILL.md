---
name: nano-cnvseq-branch-closeout
description: Use when Nano-cnvseq is under Git and the user asks to close out a branch, summarize changes, prepare PR text, check merge readiness, record verification evidence, or write the next handoff.
---

# Nano-cnvseq Branch Closeout

## Overview

Use this skill only after Nano-cnvseq has a Git repository or when summarizing a Git-backed branch from another checkout.

## Required Reads

Before closeout, read:

1. `AGENTS.md`
2. `REPO_MAP.md`
3. `PLANS.md`
4. `CURRENT_STATE.md`
5. `docs/plugin_rules.md`
6. `docs/handoff/README.md`
7. `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
8. latest relevant handoff under `docs/handoff/`

If the workspace is not a Git repository, stop Git closeout and report that repository initialization is still needed.

## Modes

Choose one:

- docs-only closeout
- feature branch closeout
- PR summary
- post-merge sync
- branch hygiene recommendation

Do not merge automatically.

## Safe Inspection

Run local Git inspection only in a verified Git checkout:

```bash
git status -sb --untracked-files=all
git branch --show-current
git log --oneline --decorate -5
```

Then inspect:

- changed files
- commit count against base
- untracked artifacts
- whether source PPTX/XLSX or generated reports are staged intentionally
- verification evidence

## GitHub Rules

- Use the GitHub plugin/connector for PR metadata, comments, review state, labels, and PR creation when available.
- Use local Git for branch, diff, commit, and push when needed.
- Prefer verified SSH or connector publishing over repeated HTTPS retries.
- If push fails due to network or auth, stop and report.
- Never create workaround branches just because push failed.
- Never delete branches or worktrees without user confirmation.
- Never auto-merge.

## PR Summary Requirements

Include:

- branch
- base
- head SHA
- changed files
- commit count
- verification evidence
- source privacy note if report examples or raw artifacts are involved
- merge recommendation: `merge`, `hold`, or `request changes`
- remaining gaps
- recommended next step
- handoff path

## Handoff

Write or update:

```text
docs/handoff/session_handoff_<topic>_<YYYYMMDD>.md
```

Include:

- branch and base
- scope
- verification
- risks
- remaining gaps
- next prompt or next role/task

Keep chat output compact; put long continuation prompts in the handoff.

