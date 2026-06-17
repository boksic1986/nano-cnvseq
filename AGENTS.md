# AGENTS.md

## 1. Project Background

This is a bootstrap workspace for Nano-cnvseq, a Qitan nanopore sequencing CNV exploration project.

Do not assume this is already a mature Python package or a single-entry CLI. The project policy is that the local Windows workspace is the Git repository and the source of truth. The canonical GitHub remote is `git@github.com:boksic1986/nano-cnvseq.git`. If `.git` is absent locally, initialize or connect the local repository before code development starts. At the time the bootstrap document was created, the local project root contained only:

- `齐碳测序仪CNV检测探索.pptx`
- `ncnv.xlsx`

The available evidence indicates a CNVseq-style workflow for low-depth nanopore data:

- read length and read quality QC
- alignment rate and depth estimation
- sex estimation from chrX/chrY copy-number behavior
- chromosome-level aneuploidy z-scores
- sub-chromosomal CNV calls from binned copy number
- cross-bin or cross-sample copy-number concordance
- comparison to known report examples

Current priority is documentation, context recovery, and project scaffolding. Do not invent production behavior that is not present in the files.

## 2. Current Source Evidence

### PPTX

The exploratory deck contains 12 slides. Confirmed visible sections:

- QC
- Chromosome-Level Aneuploidy
- Sub-Chromosomal CNV Calls
- Sample Comparison
- Genome-wide CNV
- Per-Chromosome CNV at 500bp and 1000bp sample contexts
- real-sample QC

Important extracted values:

- exploratory samples:
  - 500bp sample: 11.71M reads, 4.26Gb, depth about 1.4X, alignment rate 97.1%
  - 1000bp sample: 23.07M reads, 9.74Gb, depth about 3.1X, alignment rate 96.0%
- chromosome-level example:
  - chr16 gain, z-score about 4.35 in the 500bp sample and 4.06 in the 1000bp sample
  - chr19 borderline loss appears in the 1000bp sample table
- sub-chromosomal examples include calls on chr1, chr9, chr15, chr21, and chr22.
- reported cross-bin correlations include `cn_pearson_r_100kb: 0.7673`, `cn_pearson_r_500kb: 0.9377`, and `cn_pearson_r_1000kb: 0.969`. One embedded plot also labels `r = 0.9958`; reconcile the exact comparison before using it as a formal metric.
- real-sample QC examples BC89-BC96 show about 2.15M-2.62M reads, 0.17X-0.20X depth, and 92.2%-93.9% alignment.

### XLSX

`ncnv.xlsx` contains:

- CNVseq-100K sample/order rows for BC89-BC91.
- CNV report examples for BC92-BC96.

For privacy, project docs should summarize these rows by sample ID and result type, not by patient name.

Confirmed report categories in the examples:

- 22q11.23 duplication, uncertain significance
- 15q11.2 deletion, pathogenic classification
- mosaic trisomy 21, pathogenic classification
- mosaic 45,X, pathogenic classification
- one negative/no-detected-CNV example

## 3. Remote Server And Directory Boundaries

This project should inherit the remote safety model from the NIPT/nipt-sim project, adapted cautiously because a Nano-cnvseq remote root has not yet been verified.

### Local Windows

Use `D:\pipeline\Nano-cnvseq` for:

- reading source materials
- editing project docs
- editing code after the local Git repository is initialized
- Git authority and GitHub synchronization

Do not run local code debugging, pipeline checks, or bioinformatics tests. Local work is limited to editing, documentation review, static inspection, and Git operations.

### `ssh BS`

Use BS as a mirror for remote debugging after explicit sync from the local Git repository. The login node `node005` is a jump/login node only and must not run analysis or test workloads.

Allowed on BS login node:

- read-only code and data inspection
- file synchronization and mirror checks
- submitting jobs with `qsub`
- inspecting scheduler status and job logs

Analysis, tests, and workflow debugging must run on compute nodes through `qsub`, not directly on `node005`.

Inherited default Python from nipt-sim:

- `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python`

Confirmed Nano-cnvseq BS mirror root:

- `/sg2/33.chenjiucheng/project/nano-cnvseq`

Confirmed Nano-cnvseq compute-node test root:

- `/sg2/33.chenjiucheng/nano-cnvseq_test`

Use the BS mirror root for synchronized code and docs. Write analysis and test outputs only under the test root.

Do not use BS as Git authority. Git state is controlled locally and synchronized outward. Do not run Git operations on BS unless the user explicitly changes the server policy. Inherited forbidden commands on BS include:

- `git fetch`
- `git pull`
- `git checkout`
- `git merge`
- `git rebase`
- `git reset`
- `git status`

### Other remote hosts

NIPT and other inherited nipt-sim hosts are not the current default execution path for Nano-cnvseq. Use them only if the user explicitly reintroduces that route. The current default is:

```text
local Git/GitHub authority
  -> sync to BS mirror
  -> submit qsub jobs from node005
  -> run analysis/tests on compute nodes
```

Do not write Nano-cnvseq test output into production reference, baseline, code, or result directories.

## 4. Development Rules

1. Treat `AGENTS.md` as the hard source of truth for project safety boundaries.
2. Treat Skills as task-method guides. If a Skill conflicts with `AGENTS.md`, follow `AGENTS.md`.
3. Do not run local code debugging, local bioinformatics pipeline tests, or local workflow checks. The default validation path is local edit/Git -> sync to BS mirror -> submit `qsub` debugging jobs on compute nodes.
4. For docs-only changes, local readability and structural checks are acceptable.
5. Use source-backed claims. When stating project behavior, cite the current project files or remote paths reviewed.
6. Avoid copying personal names from report examples into generated docs, prompts, issues, or PRs.
7. Preserve raw source files. Do not rewrite the PPTX/XLSX unless the user explicitly asks.
8. Prefer reusable scripts, configs, manifests, and documented outputs over one-off commands.
9. For table-scale development, prefer `polars`, `numpy`, vectorized operations, indexed lookups, and streaming/lazy reads where practical. Avoid row-wise pandas loops for large data.
10. For CNV calls, separate exploratory findings from formal validation claims.

## 5. Skills

Project Skills live under:

- `.agents/skills/`

Default Skills:

- `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
- `.agents/skills/nano-cnvseq-analysis-and-validation/SKILL.md`
- `.agents/skills/nano-cnvseq-branch-closeout/SKILL.md`

Use rules:

- Start or resume project work with `nano-cnvseq-session-handoff`.
- Use `nano-cnvseq-analysis-and-validation` for CNV analysis workflow design, QC, binning, calling, benchmarking, and report comparison.
- Use `nano-cnvseq-branch-closeout` only after this workspace is under Git or when summarizing a development branch.

## 6. Session Startup

For any new session, read:

1. `AGENTS.md`
2. `docs/README.md`
3. `REPO_MAP.md`
4. `PLANS.md`
5. `CURRENT_STATE.md`
6. `.agents/skills/nano-cnvseq-session-handoff/SKILL.md`
7. the task-specific Skill
8. the latest relevant handoff under `docs/handoff/`

Do not use old chat memory as the source of truth when current project files are available.
