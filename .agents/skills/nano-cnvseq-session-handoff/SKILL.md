---
name: nano-cnvseq-session-handoff
description: Use when starting or resuming Nano-cnvseq work, rebuilding context from project state files, deciding which source artifacts or handoff files to read, or writing a clean session handoff for future Codex work.
---

# Nano-cnvseq Session Handoff

## Overview

Use this skill to rebuild Nano-cnvseq context from repository files instead of chat memory, and to leave the next session a compact evidence trail.

## Startup Workflow

Read in order:

1. `AGENTS.md`
2. `docs/README.md`
3. `REPO_MAP.md`
4. `PLANS.md`
5. `CURRENT_STATE.md`
6. `docs/codex/context.md`
7. task-specific project Skill
8. `docs/handoff/README.md`
9. latest relevant handoff under `docs/handoff/`

Then inspect only task-relevant source artifacts.

## State File Roles

- `AGENTS.md`: hard safety and global project rules
- `REPO_MAP.md`: stable path, structure, and source-of-truth map
- `PLANS.md`: phase gates, priorities, and deferred work
- `CURRENT_STATE.md`: current operational snapshot
- `docs/README.md`: documentation index and reading order
- `docs/handoff/`: session evidence and continuity

Do not use handoffs as replacements for current state files.

## What To Confirm

Before acting, confirm:

- current task domain
- whether the workspace is a Git repository
- whether GitHub has been created or connected
- whether remote paths are verified or only proposed
- whether BS is being used only as a debugging mirror
- whether any execution needs `qsub` on a compute node
- which source artifacts matter
- which generated docs or Skills may need updates
- whether personal identifiers appear in source material and must be omitted
- what verification is possible in the current environment

## Handoff Selection

If multiple handoffs exist:

1. prefer the latest handoff in the current task domain
2. check whether current state files supersede it
3. read older handoffs only when the latest one depends on them
4. do not load all history by default

## Save Policy

At the end of meaningful work, decide what changed:

- stable path or structure: update `REPO_MAP.md`
- plan, phase, or priority: update `PLANS.md`
- current operational fact or next step: update `CURRENT_STATE.md`
- session-specific evidence: write or update `docs/handoff/session_handoff_<topic>_<YYYYMMDD>.md`

Do not update all state files by default.

## Handoff Format

Use:

```text
docs/handoff/session_handoff_<topic>_<YYYYMMDD>.md
```

Include:

1. session goal
2. files read
3. what changed
4. what did not change
5. key findings
6. generated paths
7. verification evidence
8. risks and open questions
9. recommended next step

Do not say work is complete if a remote job was only submitted.

## Startup Output

When asked to resume or orient, provide a short summary:

- files read
- current priority
- confirmed facts
- assumptions not treated as current
- boundary rules that matter now
- first next action

Keep it operational and source-backed.
