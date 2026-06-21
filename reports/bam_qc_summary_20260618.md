# BAM QC Summary 2026-06-18

## Scope

This report summarizes the first Snakemake-driven BAM-QC run for the two existing exploratory Nano-cnvseq BAM files on BS:

- `20260604_500bp`
- `20260605_1000bp`

The run used the local repository as source authority, synchronized code to the BS mirror, and executed on a compute node through `qsub`. Outputs were written under:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc
```

## Execution Evidence

- unit-test RED job: `4125775`, failed because `workflow/scripts/aggregate_bam_qc.py` did not yet exist
- unit-test GREEN job: `4125939`, passed
- autosome-only uniformity RED job: `4126408`, failed because all bins were counted
- autosome-only uniformity GREEN job: `4126432`, passed
- excluded/GC annotation RED job: `4126472`, failed because annotation inputs were not supported
- excluded/GC annotation GREEN job: `4126493`, passed
- full BAM-QC Snakemake job: `4126051`, completed 18/18 steps
- final aggregate refresh job: `4126508`, completed 2/2 steps

## Output Tables

Remote table directory:

```text
/sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/tables
```

Generated tables:

| Table | Rows including header | Purpose |
|---|---:|---|
| `sample_bam_qc.tsv` | 3 | sample-level BAM integrity, mapping, depth, fragment, and readiness |
| `chromosome_coverage.tsv` | 49 | sample x chromosome coverage and fold-vs-autosome metrics |
| `bin_coverage.tsv` | 80369 | sample x bin-size x bin raw/normalized depth with usable-bin annotation |
| `bin_uniformity_summary.tsv` | 7 | sample x bin-size uniformity metrics on usable autosomal bins |
| `gc_bias_summary.tsv` | 7 | GC/mappability placeholder summary, currently no correction residuals |
| `qc_decisions.tsv` | 15 | metric-level pass/warn/fail decisions |
| `multi_sample_qc_summary.tsv` | 3 | fragment-class-level summary |

## Sample-Level Results

| sample_id | fragment_class | reads | mapping_rate | estimated_autosome_depth | read_length_median | read_length_n50 | mean_quality | chrX_auto_ratio | chrY_auto_ratio | status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `20260604_500bp` | 500bp | 11,708,029 | 0.970740 | 1.304840 | 340 | 392 | 25.8 | 0.983740 | 0.032520 | PASS |
| `20260605_1000bp` | 1000bp | 23,074,392 | 0.959904 | 3.044437 | 381 | 483 | 25.3 | 0.991274 | 0.034904 | PASS |

Both BAMs passed hard gates:

- `samtools quickcheck`: pass
- BAM index present: pass
- primary mapping rate: pass
- estimated autosomal depth: pass
- usable-autosome zero-bin rate: pass at 100kb, 500kb, and 1000kb

## Bin Uniformity

Uniformity was computed on usable autosomal bins after applying the existing `excluded_overlap` and GC/N annotations from the old CNV analysis directory.

| sample_id | bin_size | usable_bins | median_depth | CV | MAD/median | P10/P90 | zero_bin_rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| `20260604_500bp` | 100kb | 26934 | 1.24 | 0.656078 | 0.048387 | 0.829630 | 0.000074 |
| `20260604_500bp` | 500kb | 5400 | 1.24 | 0.304964 | 0.032258 | 0.884615 | 0 |
| `20260604_500bp` | 1000kb | 2703 | 1.24 | 0.235333 | 0.024194 | 0.892308 | 0 |
| `20260605_1000bp` | 100kb | 26934 | 2.89 | 0.639322 | 0.038062 | 0.854839 | 0.000037 |
| `20260605_1000bp` | 500kb | 5400 | 2.90 | 0.298389 | 0.027586 | 0.891089 | 0 |
| `20260605_1000bp` | 1000kb | 2703 | 2.90 | 0.231206 | 0.024138 | 0.897010 | 0 |

## Chromosome Coverage Notes

The chromosome coverage table flags raw chromosome fold-vs-autosome outliers for review. These are not treated as hard BAM-QC failures.

Autosomal WARN rows:

- `20260604_500bp`: chr14, chr15, chr22
- `20260605_1000bp`: chr9, chr14, chr15, chr22

Sex-chromosome ratios:

- chrX/autosome is close to 1 in both samples.
- chrY/autosome is low in both samples, suggesting female-like sex-chromosome coverage behavior or expected low chrY representation. Expected sex was not supplied in the manifest, so this is reported as a ratio only.

## Limitations

- This run covers the two existing exploratory BAMs. The real-sample FASTQ directories under `/sg2/qitan/ZJS/*CNV*/h5/ResultFiles/fastq` still need alignment before BAM-QC can be applied.
- GC correction residual metrics are not yet computed; `gc_bias_summary.tsv` currently preserves the output contract and annotation denominator.
- Thresholds remain exploratory readiness thresholds, not clinical validation thresholds.

## Next Step

Extend the manifest to real-sample BAMs after alignment, then rerun the same BAM-QC workflow and compare 500bp/1000bp/read-depth groups against this first baseline.
