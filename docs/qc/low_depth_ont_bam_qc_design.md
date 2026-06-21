# Low-Depth ONT BAM QC Design For Nano-cnvseq

## Technical Summary

This document defines the first BAM-level QC design for Nano-cnvseq. It is scoped to Qitan nanopore, low-depth whole-genome CNV-seq BAM files. The 500bp and 1000bp terms are treated as fragment-length sample classes, not coverage-bin sizes. CNV coverage bins are separate analysis parameters and should initially be evaluated at 100kb, 500kb, and 1Mb.

The QC layer should answer one practical question before downstream CNV calling: is this BAM reliable enough for chromosome coverage, bin coverage uniformity, sex-chromosome behavior, and copy-number signal extraction? The first implementation should be Snakemake-driven and should use `samtools` for BAM integrity/alignment statistics and `mosdepth` for chromosome and fixed-bin coverage. The workflow should emit tables, plots, and a technical report, but the thresholds below are provisional readiness gates rather than clinical validation thresholds.

## Scope

In scope:

- Coordinate-sorted BAM or CRAM inputs from low-depth ONT/TGS WGS.
- Fragment-length classes from the sample manifest: `500bp` or `1000bp`.
- BAM integrity, index availability, contig compatibility, alignment efficiency, duplicate/complexity indicators, chromosome coverage, fixed-bin coverage uniformity, GC/mappability bias summaries, and QC readiness status.
- Output contracts for tables, statistical figures, and a report template.

Out of scope for this design:

- FASTQ-level QC and basecalling QC.
- Formal CNV calling, segmentation, clinical report wording, or sensitivity/specificity claims.
- Local BAM processing on Windows. Execution must happen on BS compute nodes through `qsub`.

## Evidence And Engineering References

Project evidence:

- `docs/analysis_workflow.md` already records read length, alignment rate, depth, chromosome z-scores, sub-chromosomal CNV calls, and 100kb/500kb/1000kb comparison contexts as expected Nano-cnvseq concepts.
- `CURRENT_STATE.md` records real-sample examples around 0.17x-0.20x depth and 92.2%-93.9% alignment, plus exploratory samples around 1.4x and 3.1x depth.
- The old remote CNV analysis had FASTQ QC, mapping, `mosdepth`, GC correction, robust z-score, and DNAcopy segmentation, but no complete BAM-QC gate with `flagstat`, `idxstats`, `stats`, duplicate metrics, and bin uniformity summaries.

External and GitHub evidence:

- QDNAseq divides the genome into fixed non-overlapping bins, counts reads, applies GC/mappability correction, filters problematic regions, and then performs segmentation/calling. This supports making bin-level coverage, GC, mappability, and filtered-bin denominators first-class QC outputs. See the [Bioconductor QDNAseq package page](https://bioconductor.org/packages/release/bioc/html/QDNAseq.html) and the [QDNAseq vignette](https://bioconductor.org/packages/release/bioc/vignettes/QDNAseq/inst/doc/QDNAseq.pdf).
- ONT/EPI2ME's public `wf-human-variation` repository includes a QDNAseq script that takes an input BAM, builds bin read counts, filters residual/blacklist bins, estimates GC/mappability correction, creates noise/isobar plots, and exports bins/calls/segments. This is a useful GitHub engineering reference for where the BAM QC layer should sit before CNV calling. See [`run_qdnaseq.r`](https://github.com/epi2me-labs/wf-human-variation/blob/master/bin/run_qdnaseq.r).
- `mosdepth` is designed for fast genome-wide and fixed-window depth calculation from BAM/CRAM and is directly applicable to CNV-oriented coverage profiles. See the [mosdepth paper](https://academic.oup.com/bioinformatics/article/34/5/867/4583630) and [mosdepth GitHub repository](https://github.com/brentp/mosdepth).
- `samtools quickcheck`, `flagstat`, `stats`, and `idxstats` provide the standard BAM integrity, flag composition, read length/MAPQ/error, and per-reference read count surfaces needed for this QC layer. See the official manuals for [quickcheck](https://www.htslib.org/doc/samtools-quickcheck.html), [flagstat](https://www.htslib.org/doc/samtools-flagstat.html), [stats](https://www.htslib.org/doc/samtools-stats.html), and [idxstats](https://www.htslib.org/doc/samtools-idxstats.html).
- WisecondorX is optimized for shallow whole-genome sequencing and reference bin sizes in the 50-500kb range, reports bins/segments/statistics, and explicitly separates sex handling, blacklist behavior, z-scores, and plots. It is a useful design reference, but not the default implementation target for this BAM QC layer. See the [WisecondorX repository](https://github.com/CenterForMedicalGeneticsGhent/WisecondorX).

## Required Inputs

The Snakemake BAM-QC workflow should start from a manifest with at least:

| Field | Required | Meaning |
|---|---:|---|
| `sample_id` | yes | De-identified sample or barcode ID. |
| `bam` | yes | Coordinate-sorted BAM/CRAM path on BS. |
| `bai_or_csi` | yes | Matching BAM/CRAM index path. |
| `fragment_class` | yes | `500bp` or `1000bp`; this is a sample class, not a bin size. |
| `reference_fasta` | yes | Reference FASTA used for alignment and stats where needed. |
| `reference_fai` | yes | Reference index for chromosome lengths. |
| `expected_sex` | optional | If known, used only for consistency checks. |
| `expected_depth_class` | optional | Optional R&D label for 0.2x, 1.4x, 3.1x, etc. |

Reference resources:

- canonical chromosome list and lengths
- 100kb, 500kb, and 1Mb fixed-bin BED files
- excluded/blacklist BED, including centromere/repeat/problematic regions when available
- per-bin GC and mappability annotations when available

## Metric Layers

The canonical metric catalog is `configs/bam_qc_metric_catalog.tsv`. The first implementation should keep metric names stable and add new metrics through that catalog rather than embedding undocumented columns in scripts.

### BAM Integrity

Hard gates:

- `samtools quickcheck` passes.
- BAM/CRAM index exists.
- BAM contigs match the reference and bin BED chromosome naming.
- BAM is coordinate sorted.

These gates should fail the sample before coverage or CNV readiness is computed.

### Alignment Efficiency

Use `samtools flagstat` and `samtools stats` to capture:

- total primary reads
- mapped primary reads
- primary mapping rate
- unmapped rate
- secondary and supplementary alignment rates
- MAPQ distribution and MQ0 rate
- mismatch/error rate where reference/NM tag support is reliable
- mapped bases and estimated autosomal depth

Provisional readiness interpretation:

- `primary_mapping_rate >= 0.90`: pass
- `0.80 <= primary_mapping_rate < 0.90`: warn
- `< 0.80`: fail

This is intentionally anchored to current project evidence where real examples are above 92% and exploratory examples are about 96%-97%.

### Fragment Length

Track mean, median, N50, and broad expected-window fit for read length. The 500bp/1000bp label is a stratification variable that should be used to compare QC distributions, not to define coverage windows.

Initial output should support questions like:

- Do 500bp and 1000bp libraries have comparable mapping rate?
- Does bin uniformity differ by fragment class after matching for depth?
- Do fragment class outliers explain noisy CNV profiles?

### Duplicate And Complexity Indicators

For ONT low-depth WGS, duplicate flags are useful only if the BAM was actually duplicate-marked. The workflow should output:

- `duplicate_flag_rate` when duplicate flags are present and trusted
- `duplicate_flag_status = marked | not_marked | unknown`
- optional `start_site_collision_rate` as a library-complexity proxy

The start-site collision metric must be labeled as a proxy, not a PCR duplicate rate, because single-end long-read duplicate behavior is not equivalent to short paired-end duplicate marking.

### Chromosome Coverage

For each canonical chromosome:

- mapped reads from `samtools idxstats`
- mean depth from `mosdepth`
- median depth from usable bins
- fold-change versus autosomal median
- robust chromosome z-score or MAD-scaled deviation
- chrX/autosome and chrY/autosome ratios

Autosomal chromosome coverage outliers should be flagged separately from formal aneuploidy calls. A useful development convention is:

- `abs(robust_z) >= 3`: warn
- `abs(robust_z) >= 4`: strong QC/CNV signal requiring downstream review

Sex chromosomes should be handled in a separate consistency block and not used in the autosomal readiness denominator.

### Bin Coverage Uniformity

Run fixed-bin coverage for 100kb, 500kb, and 1Mb bins. For each bin size, report:

- usable-bin count and fraction
- zero-bin rate
- low-support-bin rate
- mean and median depth
- CV
- MAD/median
- IQR/median
- P10/P90 ratio
- Gini coefficient
- outlier-bin rate

For CNV-seq, the robust metrics are the most important early indicators. CV is familiar but can be distorted by true CNVs, local repeats, and sparse bins at low depth. MAD/median and IQR/median should be used for readiness tuning.

### GC, Mappability, And Excluded Regions

The QC layer should quantify whether raw read-depth signal is biased before downstream correction:

- per-bin GC versus depth correlation
- residual noise after GC/mappability correction
- fraction of bins excluded by blacklist/repeat/reference filters
- per-chromosome excluded-bin fraction

If mappability annotations are not ready in the first version, the workflow should still keep the columns and mark them `NA`, so later implementation does not change the output contract.

## Output Tables

| Table | Grain | Purpose |
|---|---|---|
| `sample_bam_qc.tsv` | one row per sample | Main sample QC, read/alignment/depth/fragment/readiness summary. |
| `chromosome_coverage.tsv` | sample x chromosome | Chromosome coverage, fold-vs-autosome, sex-chromosome ratios, outlier flags. |
| `bin_coverage.tsv` | sample x bin size x bin | Raw and normalized fixed-bin depth plus GC/mappability/exclusion annotations. |
| `bin_uniformity_summary.tsv` | sample x bin size | Uniformity/noise summaries used for CNV readiness. |
| `gc_bias_summary.tsv` | sample x bin size | GC/mappability correlation and residual-noise summaries. |
| `qc_decisions.tsv` | sample x metric | Pass/warn/fail decisions, thresholds, severity, and reason strings. |
| `multi_sample_qc_summary.tsv` | cohort or manifest group | Comparison of 500bp and 1000bp fragment classes and other development strata. |

## Statistical Figures

The first report should generate these plots from the output tables once real BAM QC results exist:

| Figure | Input | Chart family | Main question |
|---|---|---|---|
| `mapping_efficiency_stacked_bar.png` | `sample_bam_qc.tsv` | stacked bar | Are mapped/unmapped/non-primary fractions acceptable by sample and fragment class? |
| `fragment_length_distribution.png` | read-length histogram or summary table | histogram/box plot | Do samples match the expected 500bp or 1000bp fragment class? |
| `chromosome_depth_profile.png` | `chromosome_coverage.tsv` | chromosome-ordered dot/bar | Are whole chromosomes over/under-covered relative to autosomes? |
| `sex_chromosome_ratio.png` | `chromosome_coverage.tsv` | scatter/dot | Are chrX/chrY ratios plausible and consistent with expected sex if known? |
| `bin_depth_manhattan_{bin_size}.png` | `bin_coverage.tsv` | genome-ordered scatter | Is depth signal smooth enough and where are outlier bins? |
| `bin_depth_distribution_{bin_size}.png` | `bin_coverage.tsv` | histogram/box plot | Is usable-bin depth distribution too sparse or noisy? |
| `bin_uniformity_by_chromosome_{bin_size}.png` | `bin_coverage.tsv` | dot/bar | Which chromosomes drive unevenness? |
| `gc_bias_{bin_size}.png` | `bin_coverage.tsv`, `gc_bias_summary.tsv` | scatter/hexbin + smoother | Does GC bias remain after correction? |
| `duplicate_complexity.png` | `sample_bam_qc.tsv` | bar/dot | Are duplicate flags or start-site collisions abnormal? |
| `qc_status_heatmap.png` | `qc_decisions.tsv` | heatmap | Which samples and metrics are pass/warn/fail? |
| `fragment_class_comparison.png` | `multi_sample_qc_summary.tsv` | grouped dot/box | Do 500bp and 1000bp classes differ in mapping, depth, and bin noise? |

No placeholder statistical plots should be committed before there are real QC result tables. The design contract is the chart list, required input fields, and intended interpretation.

## Snakemake Rule Sketch

The first implementation should be a narrow BAM-QC workflow:

```text
manifest.tsv
  -> bam_quickcheck
  -> samtools_flagstat
  -> samtools_stats
  -> samtools_idxstats
  -> mosdepth_chromosome
  -> mosdepth_bins[100kb,500kb,1Mb]
  -> aggregate_bam_qc
  -> plot_bam_qc
  -> render_bam_qc_report
```

Recommended command surfaces:

- `samtools quickcheck -v {bam}`
- `samtools flagstat -O json {bam}`
- `samtools stats -@ {threads} -r {reference_fasta} {bam}`
- `samtools idxstats {bam}`
- `mosdepth --threads {threads} --by {chrom_bed_or_bins_bed} {prefix} {bam}`

All workflow outputs from BS debugging must be written under `/sg2/33.chenjiucheng/nano-cnvseq_test`, not production result/reference/code directories.

## Provisional Readiness Logic

Hard fail:

- BAM quickcheck fails.
- Index is missing.
- BAM is not coordinate sorted.
- Contig naming is incompatible with the reference/bin resources.
- Primary mapping rate is below 80%.
- Estimated autosomal depth is below 0.10x.

Warn:

- Primary mapping rate is 80%-90%.
- Estimated autosomal depth is 0.10x-0.15x.
- Duplicate flag rate is high when duplicate flags are trusted.
- 1Mb zero-bin rate is above 1%.
- Chromosome robust z-score is above 3 in absolute value.
- GC/mappability residual noise is above cohort baseline.

Pass:

- All hard gates pass and no calibrated warning exceeds the current development threshold.

Thresholds must be recalibrated after collecting a representative 500bp and 1000bp development cohort. They should not be used as clinical reporting thresholds.

## Report Contract

The rendered QC report should be technical and source-backed:

1. Technical summary with sample count, pass/warn/fail counts, and key blockers.
2. Input and manifest summary, including fragment-class counts.
3. BAM integrity and alignment evidence.
4. Fragment length and duplicate/complexity evidence.
5. Chromosome coverage and sex-chromosome consistency.
6. Bin uniformity across 100kb, 500kb, and 1Mb.
7. GC/mappability bias and excluded-region denominator.
8. QC decisions table with metric-level reasons.
9. Limitations and recommended next compute-node run.

The report should explicitly state whether it is an exploratory QC report or validation evidence.

## Next Implementation Step

After this design is approved, implement a minimal Snakemake BAM-QC slice that accepts a manifest and produces the seven output TSV tables for one or more BAMs. Run it only on BS compute nodes through `qsub`, with code synchronized from the local Git repository to `/sg2/33.chenjiucheng/project/nano-cnvseq` and outputs under `/sg2/33.chenjiucheng/nano-cnvseq_test`.
