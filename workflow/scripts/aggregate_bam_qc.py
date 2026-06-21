#!/usr/bin/env python3
"""Aggregate BAM-QC command outputs into Nano-cnvseq QC tables."""

from __future__ import annotations

import argparse
import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


NA = "NA"


def read_tsv(path: Path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, NA) for field in fieldnames})


def fmt(value, digits=6):
    if value is None:
        return NA
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return NA
        return f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return str(value)


def parse_number(text):
    if text is None:
        return None
    text = str(text).strip().replace(",", "")
    if text in {"", "NA", "nan"}:
        return None
    try:
        if any(ch in text for ch in ".eE"):
            return float(text)
        return int(text)
    except ValueError:
        return None


def safe_div(numerator, denominator):
    if numerator is None or denominator in {None, 0}:
        return None
    return numerator / denominator


def robust_mad(values):
    values = [float(v) for v in values if v is not None]
    if not values:
        return None
    med = median(values)
    return median([abs(v - med) for v in values])


def percentile(values, pct):
    values = sorted(float(v) for v in values if v is not None)
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    pos = (len(values) - 1) * pct
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return values[int(pos)]
    return values[lo] * (hi - pos) + values[hi] * (pos - lo)


def gini(values):
    values = sorted(float(v) for v in values if v is not None and v >= 0)
    if not values:
        return None
    total = sum(values)
    if total == 0:
        return 0.0
    weighted = sum((idx + 1) * value for idx, value in enumerate(values))
    n = len(values)
    return (2 * weighted) / (n * total) - (n + 1) / n


def parse_samtools_stats(path: Path):
    stats = {}
    read_lengths = []
    if not path.exists():
        return stats
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if parts[0] == "SN" and len(parts) >= 3:
                key = parts[1].rstrip(":")
                stats[key] = parse_number(parts[2])
            elif parts[0] == "RL" and len(parts) >= 3:
                length = parse_number(parts[1])
                count = parse_number(parts[2])
                if length is not None and count is not None and count > 0:
                    read_lengths.append((int(length), int(count)))
    stats["_read_lengths"] = read_lengths
    return stats


def parse_flagstat(path: Path):
    values = {}
    if not path.exists():
        return values
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            first = parse_number(line.split("+", 1)[0])
            if first is None:
                continue
            lower = line.lower()
            if " in total " in lower:
                values["total"] = first
            elif " mapped " in lower and "mate" not in lower:
                values["mapped"] = first
            elif "secondary" in lower:
                values["secondary"] = first
            elif "supplementary" in lower:
                values["supplementary"] = first
            elif "duplicates" in lower or "duplicate" in lower:
                values["duplicates"] = first
    return values


def parse_idxstats(path: Path):
    rows = []
    if not path.exists():
        return rows
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 4:
                continue
            rows.append(
                {
                    "chrom": parts[0],
                    "length": int(parts[1]),
                    "mapped_reads": int(parts[2]),
                    "unmapped_reads": int(parts[3]),
                }
            )
    return rows


def parse_mosdepth_summary(path: Path):
    rows = {}
    if not path.exists():
        return rows
    with path.open(encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            chrom = row.get("chrom") or row.get("region")
            if not chrom or chrom == "total":
                continue
            rows[chrom] = {
                "chrom": chrom,
                "length": parse_number(row.get("length")),
                "bases": parse_number(row.get("bases")),
                "mean": parse_number(row.get("mean")),
                "min": parse_number(row.get("min")),
                "max": parse_number(row.get("max")),
            }
    return rows


def parse_regions(path: Path):
    rows = []
    if not path.exists():
        return rows
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 4:
                continue
            rows.append(
                {
                    "chrom": parts[0],
                    "start": int(parts[1]),
                    "end": int(parts[2]),
                    "raw_depth": float(parts[3]),
                }
            )
    return rows


def parse_keyed_paths(items):
    result = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"Expected KEY=PATH annotation argument, got: {item}")
        key, value = item.split("=", 1)
        result[key] = Path(value)
    return result


def parse_excluded_overlap(path: Path):
    overlaps = defaultdict(int)
    if not path or not path.exists():
        return {}
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 8:
                continue
            chrom, start, end = parts[0], int(parts[1]), int(parts[2])
            overlap = parse_number(parts[7]) or 0
            overlaps[(chrom, start, end)] += int(overlap)
    fractions = {}
    for (chrom, start, end), overlap in overlaps.items():
        length = max(end - start, 1)
        fractions[(chrom, start, end)] = min(overlap / length, 1.0)
    return fractions


def parse_gc_table(path: Path):
    values = {}
    if not path or not path.exists():
        return values
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 12:
                continue
            chrom, start, end = parts[0], int(parts[1]), int(parts[2])
            gc = parse_number(parts[4])
            n_bases = parse_number(parts[9])
            seq_len = parse_number(parts[11])
            n_frac = safe_div(n_bases, seq_len)
            values[(chrom, start, end)] = {"gc": gc, "n_frac": n_frac}
    return values


def expand_lengths(read_lengths):
    expanded = []
    for length, count in read_lengths:
        expanded.extend([length] * count)
    return expanded


def n50_from_lengths(read_lengths):
    if not read_lengths:
        return None
    total = sum(length * count for length, count in read_lengths)
    halfway = total / 2
    seen = 0
    for length, count in sorted(read_lengths, reverse=True):
        seen += length * count
        if seen >= halfway:
            return length
    return None


def load_canonical(path: Path):
    rows = read_tsv(path)
    canonical = {}
    for row in rows:
        canonical[row["chrom"]] = {"length": int(row["length"]), "role": row["role"]}
    return canonical


def depth_values_by_chrom(bin_rows):
    grouped = defaultdict(list)
    for row in bin_rows:
        grouped[row["chrom"]].append(row["raw_depth"])
    return grouped


def status_from_rules(sample_row, zero_bin_rates):
    hard_fail = []
    warnings = []
    if sample_row["bam_quickcheck_pass"] != "true":
        hard_fail.append("bam_quickcheck_pass")
    if sample_row["bam_index_present"] != "true":
        hard_fail.append("bam_index_present")
    mapping = parse_number(sample_row["primary_mapping_rate"])
    if mapping is not None:
        if mapping < 0.80:
            hard_fail.append("primary_mapping_rate")
        elif mapping < 0.90:
            warnings.append("primary_mapping_rate")
    depth = parse_number(sample_row["estimated_autosome_depth"])
    if depth is not None:
        if depth < 0.10:
            hard_fail.append("estimated_autosome_depth")
        elif depth < 0.15:
            warnings.append("estimated_autosome_depth")
    if any(rate > 0.01 for rate in zero_bin_rates):
        warnings.append("zero_bin_rate")
    if hard_fail:
        return "FAIL", hard_fail, warnings
    if warnings:
        return "WARN", hard_fail, warnings
    return "PASS", hard_fail, warnings


def decision(metric_id, observed, threshold, status, severity, reason, sample_id):
    return {
        "sample_id": sample_id,
        "metric_id": metric_id,
        "observed_value": fmt(observed),
        "threshold": threshold,
        "status": status,
        "severity": severity,
        "reason": reason,
    }


def aggregate(
    manifest_path,
    raw_dir,
    output_dir,
    canonical_chroms_path,
    bin_sizes,
    excluded_overlap_paths=None,
    gc_table_paths=None,
):
    manifest_path = Path(manifest_path)
    raw_dir = Path(raw_dir)
    output_dir = Path(output_dir)
    canonical = load_canonical(Path(canonical_chroms_path))
    manifest = read_tsv(manifest_path)
    autosome_length = sum(meta["length"] for meta in canonical.values() if meta["role"] == "autosome")
    excluded_by_size = {
        bin_size: parse_excluded_overlap(Path(path))
        for bin_size, path in (excluded_overlap_paths or {}).items()
    }
    gc_by_size = {
        bin_size: parse_gc_table(Path(path))
        for bin_size, path in (gc_table_paths or {}).items()
    }

    sample_rows = []
    chrom_rows = []
    bin_rows_out = []
    uniformity_rows = []
    gc_rows = []
    decision_rows = []

    for sample in manifest:
        sample_id = sample["sample_id"]
        sample_raw = raw_dir / sample_id
        stats = parse_samtools_stats(sample_raw / "samtools.stats.txt")
        flagstat = parse_flagstat(sample_raw / "samtools.flagstat.txt")
        idxstats = {row["chrom"]: row for row in parse_idxstats(sample_raw / "samtools.idxstats.txt")}
        chrom_summary = parse_mosdepth_summary(sample_raw / "chrom.mosdepth.summary.txt")

        total_reads = stats.get("raw total sequences") or flagstat.get("total")
        mapped_reads = stats.get("reads mapped") or flagstat.get("mapped")
        unmapped_reads = stats.get("reads unmapped")
        duplicates = stats.get("reads duplicated") or flagstat.get("duplicates")
        secondary = flagstat.get("secondary")
        supplementary = flagstat.get("supplementary")
        mapped_bases = stats.get("bases mapped (cigar)") or stats.get("bases mapped")
        read_lengths = stats.get("_read_lengths", [])
        expanded_lengths = expand_lengths(read_lengths)

        per_bin_by_size = {}
        zero_rates = []
        for bin_size in bin_sizes:
            bins = parse_regions(sample_raw / f"{bin_size}.regions.bed.gz")
            per_bin_by_size[bin_size] = bins
            depths = [row["raw_depth"] for row in bins]
            med_depth = median(depths) if depths else None
            for row in bins:
                key = (row["chrom"], row["start"], row["end"])
                role = canonical.get(row["chrom"], {}).get("role", "other")
                excluded_frac = excluded_by_size.get(bin_size, {}).get(key, 0.0)
                gc_meta = gc_by_size.get(bin_size, {}).get(key, {})
                n_frac = gc_meta.get("n_frac")
                usable = (
                    role == "autosome"
                    and excluded_frac <= 0.5
                    and (n_frac is None or n_frac <= 0.5)
                )
                normalized = safe_div(row["raw_depth"], med_depth)
                bin_rows_out.append(
                    {
                        "sample_id": sample_id,
                        "fragment_class": sample.get("fragment_class", NA),
                        "bin_size": bin_size,
                        "chrom": row["chrom"],
                        "start": row["start"],
                        "end": row["end"],
                        "gc": fmt(gc_meta.get("gc")),
                        "excluded_frac": fmt(excluded_frac),
                        "raw_depth": fmt(row["raw_depth"]),
                        "normalized_depth": fmt(normalized),
                        "usable": fmt(usable),
                        "bin_flags": "",
                    }
                )

            summary_depths = [
                row["raw_depth"]
                for row in bins
                if (
                    canonical.get(row["chrom"], {}).get("role") == "autosome"
                    and excluded_by_size.get(bin_size, {}).get((row["chrom"], row["start"], row["end"]), 0.0) <= 0.5
                    and (
                        gc_by_size.get(bin_size, {})
                        .get((row["chrom"], row["start"], row["end"]), {})
                        .get("n_frac")
                        in {None}
                        or gc_by_size.get(bin_size, {})
                        .get((row["chrom"], row["start"], row["end"]), {})
                        .get("n_frac")
                        <= 0.5
                    )
                )
            ]
            n_bins = len(summary_depths)
            usable = n_bins
            zero_rate = safe_div(sum(1 for depth in summary_depths if depth == 0), n_bins) or 0.0
            zero_rates.append(zero_rate)
            mean_depth = safe_div(sum(summary_depths), n_bins)
            med = median(summary_depths) if summary_depths else None
            stdev = None
            if summary_depths and mean_depth is not None:
                stdev = math.sqrt(
                    sum((depth - mean_depth) ** 2 for depth in summary_depths) / len(summary_depths)
                )
            cv = safe_div(stdev, mean_depth)
            mad = robust_mad(summary_depths)
            q10 = percentile(summary_depths, 0.10)
            q25 = percentile(summary_depths, 0.25)
            q75 = percentile(summary_depths, 0.75)
            q90 = percentile(summary_depths, 0.90)
            uniformity_rows.append(
                {
                    "sample_id": sample_id,
                    "fragment_class": sample.get("fragment_class", NA),
                    "bin_size": bin_size,
                    "n_bins": n_bins,
                    "usable_bins": usable,
                    "mean_depth": fmt(mean_depth),
                    "median_depth": fmt(med),
                    "bin_depth_cv": fmt(cv),
                    "bin_depth_mad_ratio": fmt(safe_div(mad, med)),
                    "bin_depth_iqr_ratio": fmt(safe_div((q75 - q25) if q75 is not None and q25 is not None else None, med)),
                    "bin_depth_p10_p90_ratio": fmt(safe_div(q10, q90)),
                    "bin_gini": fmt(gini(summary_depths)),
                    "zero_bin_rate": fmt(zero_rate),
                    "low_support_bin_rate": fmt(zero_rate),
                    "outlier_bin_rate": NA,
                }
            )
            gc_rows.append(
                {
                    "sample_id": sample_id,
                    "fragment_class": sample.get("fragment_class", NA),
                    "bin_size": bin_size,
                    "gc_depth_spearman": NA,
                    "gc_correction_residual_mad": NA,
                    "blacklist_overlap_fraction": NA,
                    "correction_needed": "unknown",
                }
            )

        bins_for_chrom = per_bin_by_size.get("1000kb") or next(iter(per_bin_by_size.values()), [])
        grouped_bin_depths = depth_values_by_chrom(bins_for_chrom)
        autosome_means = [
            chrom_summary[chrom]["mean"]
            for chrom, meta in canonical.items()
            if meta["role"] == "autosome" and chrom in chrom_summary and chrom_summary[chrom]["mean"] is not None
        ]
        autosome_median = median(autosome_means) if autosome_means else None
        autosome_mad = robust_mad(autosome_means)

        for chrom, meta in canonical.items():
            idx = idxstats.get(chrom, {})
            summary = chrom_summary.get(chrom, {})
            chr_mean = summary.get("mean")
            chr_median = median(grouped_bin_depths[chrom]) if grouped_bin_depths.get(chrom) else None
            fold = safe_div(chr_mean, autosome_median)
            z = None
            if autosome_mad not in {None, 0} and chr_mean is not None and autosome_median is not None:
                z = 0.6745 * (chr_mean - autosome_median) / autosome_mad
            chrom_rows.append(
                {
                    "sample_id": sample_id,
                    "fragment_class": sample.get("fragment_class", NA),
                    "chrom": chrom,
                    "role": meta["role"],
                    "chrom_length": meta["length"],
                    "chr_mapped_reads": idx.get("mapped_reads", 0),
                    "chr_unmapped_reads": idx.get("unmapped_reads", 0),
                    "chr_mean_depth": fmt(chr_mean),
                    "chr_median_depth": fmt(chr_median),
                    "chr_fold_vs_autosome_median": fmt(fold),
                    "chr_robust_z": fmt(z),
                    "chrom_status": "WARN" if z is not None and abs(z) >= 3 else "PASS",
                }
            )

        chr_x_mean = chrom_summary.get("chrX", {}).get("mean")
        chr_y_mean = chrom_summary.get("chrY", {}).get("mean")
        sample_row = {
            "sample_id": sample_id,
            "fragment_class": sample.get("fragment_class", NA),
            "bam": sample.get("bam", NA),
            "bai": sample.get("bai", NA),
            "bam_quickcheck_pass": fmt((sample_raw / "quickcheck.ok").exists()),
            "bam_index_present": fmt(Path(sample.get("bai", "")).exists()),
            "total_primary_reads": fmt(total_reads),
            "mapped_primary_reads": fmt(mapped_reads),
            "primary_mapping_rate": fmt(safe_div(mapped_reads, total_reads)),
            "unmapped_rate": fmt(safe_div(unmapped_reads, total_reads)),
            "secondary_rate": fmt(safe_div(secondary, total_reads)),
            "supplementary_rate": fmt(safe_div(supplementary, total_reads)),
            "duplicate_flag_rate": fmt(safe_div(duplicates, total_reads)),
            "duplicate_flag_status": "marked" if duplicates is not None else "unknown",
            "primary_mapped_bases": fmt(mapped_bases),
            "estimated_autosome_depth": fmt(safe_div(mapped_bases, autosome_length)),
            "read_length_mean": fmt(stats.get("average length")),
            "read_length_median": fmt(median(expanded_lengths) if expanded_lengths else None),
            "read_length_n50": fmt(n50_from_lengths(read_lengths)),
            "mean_quality": fmt(stats.get("average quality")),
            "chrX_auto_ratio": fmt(safe_div(chr_x_mean, autosome_median)),
            "chrY_auto_ratio": fmt(safe_div(chr_y_mean, autosome_median)),
        }
        status, hard_fail, warnings = status_from_rules(sample_row, zero_rates)
        sample_row["sample_qc_status"] = status
        sample_row["hard_fail_metrics"] = ",".join(hard_fail)
        sample_row["warning_metrics"] = ",".join(warnings)
        sample_rows.append(sample_row)

        decision_rows.extend(
            [
                decision("bam_quickcheck_pass", sample_row["bam_quickcheck_pass"], "true", "PASS" if sample_row["bam_quickcheck_pass"] == "true" else "FAIL", "hard", "BAM structural check", sample_id),
                decision("bam_index_present", sample_row["bam_index_present"], "true", "PASS" if sample_row["bam_index_present"] == "true" else "FAIL", "hard", "BAM index is required", sample_id),
                decision("primary_mapping_rate", sample_row["primary_mapping_rate"], "pass >=0.90; warn 0.80-0.90; fail <0.80", "FAIL" if "primary_mapping_rate" in hard_fail else ("WARN" if "primary_mapping_rate" in warnings else "PASS"), "hard", "Primary mapping efficiency", sample_id),
                decision("estimated_autosome_depth", sample_row["estimated_autosome_depth"], "pass >=0.15x; warn 0.10x-0.15x; fail <0.10x", "FAIL" if "estimated_autosome_depth" in hard_fail else ("WARN" if "estimated_autosome_depth" in warnings else "PASS"), "hard", "Estimated autosome depth", sample_id),
            ]
        )
        for bin_size, zero_rate in zip(bin_sizes, zero_rates):
            decision_rows.append(
                decision("zero_bin_rate", zero_rate, f"{bin_size}: pass <=0.01; warn >0.01", "WARN" if zero_rate > 0.01 else "PASS", "warning", f"Zero-depth bin rate for {bin_size}", sample_id)
            )

    multi_rows = []
    by_class = defaultdict(list)
    for row in sample_rows:
        by_class[row["fragment_class"]].append(row)
    for fragment_class, rows in sorted(by_class.items()):
        statuses = [row["sample_qc_status"] for row in rows]
        mapping = [parse_number(row["primary_mapping_rate"]) for row in rows if parse_number(row["primary_mapping_rate"]) is not None]
        depth = [parse_number(row["estimated_autosome_depth"]) for row in rows if parse_number(row["estimated_autosome_depth"]) is not None]
        multi_rows.append(
            {
                "fragment_class": fragment_class,
                "n_samples": len(rows),
                "median_primary_mapping_rate": fmt(median(mapping) if mapping else None),
                "median_estimated_autosome_depth": fmt(median(depth) if depth else None),
                "n_pass": statuses.count("PASS"),
                "n_warn": statuses.count("WARN"),
                "n_fail": statuses.count("FAIL"),
            }
        )

    write_tsv(
        output_dir / "sample_bam_qc.tsv",
        sample_rows,
        [
            "sample_id",
            "fragment_class",
            "bam",
            "bai",
            "bam_quickcheck_pass",
            "bam_index_present",
            "total_primary_reads",
            "mapped_primary_reads",
            "primary_mapping_rate",
            "unmapped_rate",
            "secondary_rate",
            "supplementary_rate",
            "duplicate_flag_rate",
            "duplicate_flag_status",
            "primary_mapped_bases",
            "estimated_autosome_depth",
            "read_length_mean",
            "read_length_median",
            "read_length_n50",
            "mean_quality",
            "chrX_auto_ratio",
            "chrY_auto_ratio",
            "sample_qc_status",
            "hard_fail_metrics",
            "warning_metrics",
        ],
    )
    write_tsv(
        output_dir / "chromosome_coverage.tsv",
        chrom_rows,
        [
            "sample_id",
            "fragment_class",
            "chrom",
            "role",
            "chrom_length",
            "chr_mapped_reads",
            "chr_unmapped_reads",
            "chr_mean_depth",
            "chr_median_depth",
            "chr_fold_vs_autosome_median",
            "chr_robust_z",
            "chrom_status",
        ],
    )
    write_tsv(
        output_dir / "bin_coverage.tsv",
        bin_rows_out,
        [
            "sample_id",
            "fragment_class",
            "bin_size",
            "chrom",
            "start",
            "end",
            "gc",
            "excluded_frac",
            "raw_depth",
            "normalized_depth",
            "usable",
            "bin_flags",
        ],
    )
    write_tsv(
        output_dir / "bin_uniformity_summary.tsv",
        uniformity_rows,
        [
            "sample_id",
            "fragment_class",
            "bin_size",
            "n_bins",
            "usable_bins",
            "mean_depth",
            "median_depth",
            "bin_depth_cv",
            "bin_depth_mad_ratio",
            "bin_depth_iqr_ratio",
            "bin_depth_p10_p90_ratio",
            "bin_gini",
            "zero_bin_rate",
            "low_support_bin_rate",
            "outlier_bin_rate",
        ],
    )
    write_tsv(
        output_dir / "gc_bias_summary.tsv",
        gc_rows,
        [
            "sample_id",
            "fragment_class",
            "bin_size",
            "gc_depth_spearman",
            "gc_correction_residual_mad",
            "blacklist_overlap_fraction",
            "correction_needed",
        ],
    )
    write_tsv(
        output_dir / "qc_decisions.tsv",
        decision_rows,
        ["sample_id", "metric_id", "observed_value", "threshold", "status", "severity", "reason"],
    )
    write_tsv(
        output_dir / "multi_sample_qc_summary.tsv",
        multi_rows,
        [
            "fragment_class",
            "n_samples",
            "median_primary_mapping_rate",
            "median_estimated_autosome_depth",
            "n_pass",
            "n_warn",
            "n_fail",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description="Aggregate Nano-cnvseq BAM-QC outputs.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--raw-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--canonical-chroms", required=True)
    parser.add_argument("--bin-sizes", required=True, nargs="+")
    parser.add_argument("--excluded-overlap", nargs="*", default=[])
    parser.add_argument("--gc-table", nargs="*", default=[])
    args = parser.parse_args()
    aggregate(
        manifest_path=args.manifest,
        raw_dir=args.raw_dir,
        output_dir=args.output_dir,
        canonical_chroms_path=args.canonical_chroms,
        bin_sizes=args.bin_sizes,
        excluded_overlap_paths=parse_keyed_paths(args.excluded_overlap),
        gc_table_paths=parse_keyed_paths(args.gc_table),
    )


if __name__ == "__main__":
    main()
