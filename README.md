# Nano-cnvseq

Nano-cnvseq is an early-stage workspace for exploring CNVseq-style copy-number analysis on Qitan nanopore sequencing data.

The local Windows workspace is the Git source of truth. The canonical GitHub remote is:

```text
git@github.com:boksic1986/nano-cnvseq.git
```

The original local evidence artifacts are:

- `齐碳测序仪CNV检测探索.pptx`: exploratory slides for nanopore read QC, chromosome-level aneuploidy, sub-chromosomal CNV calls, bin-size comparison, and real-sample QC.
- `ncnv.xlsx`: sample/order metadata and de-identified CNV report examples used to understand expected reporting categories.

Current implemented workflow slices are still R&D scaffolding, not production clinical validation:

- BAM-QC from existing BAMs.
- FASTQ -> minimap2 -> BAM-QC library-quality pilot for the 500bp and 1000bp exploratory samples.
- FASTQ -> minimap2 -> BAM-QC real-sample library-quality comparison against those two baselines.
- Barcode-level FASTQ -> minimap2 -> BAM-QC comparison for merged `BC89`-`BC96` samples, with `_fail.fastq` tracked only as component QC.
- Review-only downstream CNV signal pass for `BC89`-`BC96`, including chromosome robust z-scores, sex-chromosome review, exploratory segment candidates, de-identified report-category comparison, and genome-wide CN SVG plots.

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
- develop and validate workflow slices only through BS qsub compute jobs
- keep real-sample conclusions at QC/readiness and CNV-signal-review level until formal validation exists
