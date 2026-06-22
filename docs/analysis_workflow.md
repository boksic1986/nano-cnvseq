# Nano-cnvseq Analysis Workflow

## Scope

This document captures the expected analysis workflow suggested by the current PPTX/XLSX evidence. It is not yet a finished production SOP.

## Source Evidence

Current evidence:

- exploratory Qitan nanopore CNV deck
- CNVseq-100K report examples

The deck demonstrates:

- read length and average read quality distributions
- QC tables for exploratory and real samples
- chromosome-level z-score plots with +/-3 and +/-4 thresholds
- genome-wide copy-number profiles
- per-chromosome copy-number plots
- sub-chromosomal CNV call table
- cross-sample or cross-depth copy-number comparison

## Working Pipeline Model

### 1. Input Discovery

Expected future inputs:

- nanopore FASTQ or clean FASTQ
- sample manifest
- reference genome and chromosome metadata
- optional truth/report labels from de-identified CNV examples

Record for each sample:

- sample ID
- sequencing run or barcode
- read count
- total bases
- reference build
- analysis date
- source path

### 2. Read QC

Calculate at minimum:

- mean read length
- median read length
- read length N50
- mean read quality
- median read quality
- read count
- total bases
- Q10/Q15/Q20 proportions

The PPTX examples show Q20 can be low for nanopore data. Do not reuse short-read QC thresholds blindly.

### 3. Alignment And Depth

Calculate at minimum:

- alignment rate
- estimated depth
- mapped bases or mapped reads
- sex estimate from chrX/chrY copy-number behavior

Confirmed observed ranges:

- exploratory samples: about 1.4X and 3.1X depth
- real-sample examples: about 0.17X-0.20X depth

Treat depth class as part of the interpretation context.

### 4. Binning And Normalization

Future implementation should explicitly define:

- bin size
- excluded regions
- mappability filter
- GC correction method
- chromosome inclusion/exclusion rules
- handling of chrX/chrY and pseudoautosomal regions

The current deck mentions or visualizes 100kb, 500kb, and 1000kb comparison contexts. Before formal claims, freeze which bin sizes are exploratory and which are reportable.

### 5. Copy Number Estimation

Convert normalized depth to:

- log2 ratio
- copy number estimate
- per-bin uncertainty or support count where available

Keep raw counts, corrected values, and final CN values as separate output columns. Do not overwrite intermediate evidence.

### 6. Chromosome-Level Aneuploidy

Calculate per chromosome:

- mean log2 ratio
- z-score
- call

The PPTX uses thresholds:

- +/-3 as flag
- +/-4 as strong

Current examples:

- chr16 gain-like signal in both exploratory samples
- chr19 borderline loss in the 1000bp table

Do not treat these exploratory calls as clinically confirmed until matched against validated labels and expected sample biology.

### 7. Sub-Chromosomal CNV Calling

Expected output fields:

- sample ID
- chromosome
- start
- end
- size
- copy number
- call type
- confidence
- supporting bin count
- filter notes

The PPTX examples include gain, deletion, and amplification calls on chr1, chr9, chr15, chr21, and chr22.

### 8. Concordance And Validation

Compare:

- different bin sizes
- different depth classes
- known report labels
- chromosome-level and segment-level consistency
- sex-estimation consistency

The PPTX reports multiple Pearson correlations. Recompute them from source tables before citing them formally, because one embedded plot and one text box appear to describe different comparison levels.

### 9. Reporting

Reports should separate:

- QC status
- sex estimate
- chromosome-level events
- segment-level events
- confidence and limitations
- comparison against de-identified expected report category

Do not copy patient names or free-text clinical descriptions into development outputs unless explicitly approved for a controlled report task.

## Validation Gates

Minimum gates before claiming a workflow works:

1. QC metrics reproduce the expected fields on a fixture.
2. Binning and normalization outputs are inspectable.
3. Chromosome z-score thresholds are documented.
4. Segment calls include coordinates, CN, call, and confidence.
5. Sex estimation is reported separately from autosomal CNV calls.
6. Known examples are compared by sample ID and result class, not by personal name.
7. All output paths are outside production reference, baseline, and result directories.

## Current Review-Only CNV Signal Slice

The first downstream CNV signal review workflow is `workflow/Snakefile.cnv_review`. It consumes the completed barcode-level QC output under `/sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622` and writes review outputs under `/sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622`.

Current outputs include:

- chromosome robust z-score summary
- sex-chromosome review
- 100kb, 500kb, and 1000kb bin CN profiles
- exploratory segment candidates
- de-identified report-category comparison for `BC92` through `BC96`
- mapping-loss triage for `BC89` through `BC96`
- WisecondorX-style genome-wide log2-ratio SVG plots for each barcode and bin size
- barcode QC SVG summaries for library QC, mapping-loss composition, bin uniformity, sex-chromosome ratio, and pass/fail component yield

The refreshed genome-wide plots use horizontal bin marks rather than continuous CN polylines, a fixed log2-ratio y-axis from -1.25 to 1.0, 1n/2n/3n reference lines, clipping markers for out-of-range bins, and horizontal segment overlays.

This slice is explicitly review-only. It should be used to design stricter candidate filters and validation checks, not as a clinical CNV caller.
