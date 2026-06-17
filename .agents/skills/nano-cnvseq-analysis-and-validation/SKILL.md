---
name: nano-cnvseq-analysis-and-validation
description: Use when working on Nano-cnvseq Qitan nanopore CNV analysis, including read QC, alignment/depth summaries, bin-size comparison, chromosome aneuploidy z-scores, sub-chromosomal CNV calls, report-example validation, analytical reports, or workflow design.
---

# Nano-cnvseq Analysis And Validation

## Overview

Use this skill to keep Nano-cnvseq analysis work grounded in the current PPTX/XLSX evidence and separated from unverified production assumptions.

## Required Startup Reads

Before CNV workflow, QC, validation, or report work, read:

1. `AGENTS.md`
2. `REPO_MAP.md`
3. `PLANS.md`
4. `CURRENT_STATE.md`
5. `docs/analysis_workflow.md`
6. `docs/remote_server_rules.md` if remote work is involved
7. this skill
8. latest relevant handoff under `docs/handoff/`

If any file is missing, record it as a documentation consistency issue.

## Current Evidence

Current source artifacts:

- the Qitan nanopore CNV exploration PPTX listed in `REPO_MAP.md`
- `ncnv.xlsx`

Confirmed current scope:

- Qitan nanopore CNV exploration
- low-depth read QC and alignment summaries
- binned copy-number profiles
- chromosome-level z-score aneuploidy detection
- segment-level CNV calls
- report-example comparison by sample ID and result category

Do not treat exploratory calls as formal clinical validation.

## Non-Negotiable Rules

1. Do not copy patient names from XLSX examples into generated docs, issues, reports, or prompts.
2. Do not write to production reference, baseline, code, or result directories.
3. Verify Nano-cnvseq remote roots before first remote sync or run.
4. Keep exploratory, R&D, validation, and reportable claims distinct.
5. Recompute correlations and thresholds from source tables before using them as formal metrics.
6. Treat sex-chromosome behavior separately from autosomal CNV calling unless a design explicitly links them.
7. Preserve raw source artifacts unless the user explicitly asks to edit them.

## Workflow

### 1. Define Task Mode

Classify the task:

- context/bootstrap
- QC extraction
- binning/normalization design
- chromosome z-score calling
- segment-level CNV calling
- report-example comparison
- analytical report or visualization
- remote execution

### 2. Freeze Inputs And Outputs

Before implementation or analysis, define:

- source file paths
- sample IDs
- reference genome
- aligner
- bin sizes
- output root
- expected tables or report artifacts
- whether results are exploratory or validation evidence

### 3. QC Metrics

At minimum track:

- read count
- total bases
- mean and median read length
- read length N50
- mean and median read quality
- Q10/Q15/Q20
- alignment rate
- estimated depth
- chrX/chrY sex estimate

Do not reuse short-read QC thresholds blindly for nanopore data.

### 4. Copy-Number Analysis

Keep these outputs separate:

- raw per-bin counts
- corrected per-bin values
- log2 ratios
- copy-number estimates
- chromosome-level summaries
- segment-level calls

Expected segment-call fields:

- sample ID
- chromosome
- start
- end
- size
- copy number
- call type
- confidence
- filter notes

### 5. Validation And Reporting

Compare outputs against:

- known sample result category from de-identified examples
- bin-size concordance
- sex estimate consistency
- chromosome z-score thresholds
- segment-call plausibility

Report:

- what source files were read
- what metrics were computed
- what is exploratory
- what is validated
- unresolved caveats
- next recommended step

## Implementation Preferences

- Prefer reproducible scripts or notebooks over manual spreadsheet edits.
- Prefer `polars`, `numpy`, vectorized operations, lazy scans, and indexed lookups for large tables.
- Use `pandas` only when data is small, a library requires it, or export formatting is materially simpler.
- Avoid row-wise `iterrows()`, `apply(axis=1)`, repeated concat, repeated full-table scans, and repeated disk IO in loops.
- For interval and genomic-coordinate work, prefer sweep-line, interval indexing, or mature bioinformatics tools over brute-force pairwise checks.

## Remote Work

If remote execution is needed:

- use the local Windows Git repository as the source of truth
- sync tracked/approved files to BS only as a debugging mirror
- use BS mirror root `/sg2/33.chenjiucheng/project/nano-cnvseq`
- treat `node005` as a login/jump node only
- submit analysis, tests, and workflow debugging to compute nodes with `qsub`
- use `/sg2/33.chenjiucheng/software/miniforge3/envs/nipttest/bin/python` unless the user explicitly chooses another environment
- write only under `/sg2/33.chenjiucheng/nano-cnvseq_test` unless the user explicitly approves another test root
- record server, workdir, qsub command, job ID, logs, output root, and status

Do not call a submitted remote job complete.

## Expected Outputs

Typical outputs include:

- analysis design
- QC summary
- CNV call table schema
- validation summary
- source-backed report
- handoff with paths and evidence

End every substantial analysis task with a concise statement of:

- current task mode
- source files used
- outputs generated
- verification performed
- limitations
- next step
