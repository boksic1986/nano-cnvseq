# Remote Server Rules

## Source

These rules are adapted from the local nipt-sim documentation. They must be verified for Nano-cnvseq before first remote sync or execution.

## Local Windows

Use `D:\pipeline\Nano-cnvseq` as the local editing, source-evidence, and Git authority workspace.

Allowed:

- read and summarize source artifacts
- edit docs and code
- inspect and manage Git state after the local repository is initialized
- run local docs-only checks

Default avoid:

- local code debugging
- local bioinformatics pipeline tests
- local Docker workflow tests
- claims about remote paths that have not been verified

## BS

Use `ssh BS` as a debugging mirror only. The login host currently resolves to `node005`, which is a login/jump node and must not run analysis or test workloads.

Allowed on `node005`:

- read-only code and data inspection
- mirror synchronization checks
- scheduler submission with `qsub`
- scheduler/log inspection

Forbidden on `node005`:

- analysis execution
- tests and workflow debugging
- long-running Python/R/shell jobs
- direct processing of FASTQ, BAM, coverage, or CNV outputs

Analysis and tests must be submitted to compute nodes with `qsub`.

Inherited default Python:

- `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python`

Confirmed Nano-cnvseq project mirror root:

- `/sg2/33.chenjiucheng/project/nano-cnvseq`

Confirmed Nano-cnvseq test/output root:

- `/sg2/33.chenjiucheng/nano-cnvseq_test`

Write test data, job outputs, and debug artifacts only under the test/output root.

Do not run Git commands on BS unless explicitly approved. Treat local Windows as Git authority after the project is initialized.

## Other Remote Hosts

NIPT and other inherited nipt-sim hosts are not the current default execution path for Nano-cnvseq. Use them only if the user explicitly reintroduces that route.

The current execution route is BS login plus `qsub` to compute nodes.

Never write to:

- production result directories
- production reference directories
- production baseline directories
- production code directories
- unverified shared output roots

## Sync Rules

Default flow:

```text
local Windows edit
  -> review files locally
  -> sync tracked/approved files to BS
  -> submit qsub jobs from BS login node
  -> inspect compute-node logs and outputs
```

Do not keep a remote-only version of code or docs as the effective source of truth.

## Docker Rules

If Docker/compose is used on NIPT:

1. create host output directories before container start
2. write only under approved test roots
3. pass host UID/GID or otherwise ensure output ownership is correct
4. do not run destructive commands against production services
5. do not modify production port mappings, Redis, DB, Nginx, Web, or Runner containers

## Remote Evidence In Handoffs

When a remote task is submitted or run, record:

- server
- working directory
- command
- output root
- log path
- job ID or PID if any
- status-check command
- whether it is submitted, running, failed, or complete

Do not describe a submitted job as complete.
