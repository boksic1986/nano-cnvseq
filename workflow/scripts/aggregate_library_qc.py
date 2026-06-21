#!/usr/bin/env python3
"""Aggregate FASTQ, alignment, and BAM-QC outputs for Nano-cnvseq library QC."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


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


def parse_number(value):
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if text in {"", NA, "nan", "None"}:
        return None
    try:
        if any(ch in text for ch in ".eE"):
            return float(text)
        return int(text)
    except ValueError:
        return None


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


def safe_div(numerator, denominator):
    if numerator is None or denominator in {None, 0}:
        return None
    return numerator / denominator


def row_by_sample(rows):
    return {row["sample_id"]: row for row in rows}


def bin_row_by_sample(rows, preferred_bin_size):
    result = {}
    for row in rows:
        if row.get("bin_size") == preferred_bin_size:
            result[row["sample_id"]] = row
    return result


def median(values):
    numeric = sorted(value for value in values if value is not None)
    if not numeric:
        return None
    midpoint = len(numeric) // 2
    if len(numeric) % 2:
        return numeric[midpoint]
    return (numeric[midpoint - 1] + numeric[midpoint]) / 2


def sample_role(sample):
    role = sample.get("sample_role", "").strip().lower()
    if role:
        return role
    expected_depth = sample.get("expected_depth_class", "").lower()
    if "exploratory" in expected_depth:
        return "baseline"
    if "real" in expected_depth:
        return "real"
    return "unknown"


def parse_seqkit_stats(path: Path):
    if not path.exists():
        return {}
    rows = read_tsv(path)
    data_rows = [row for row in rows if row.get("file") and row.get("file") != "file"]
    if not data_rows:
        return {}
    return parse_seqkit_stats_row(data_rows[0])


def parse_seqkit_stats_row(row):
    return {
        "fastq_read_count": parse_number(row.get("num_seqs")),
        "fastq_total_bases": parse_number(row.get("sum_len")),
        "fastq_min_length": parse_number(row.get("min_len")),
        "fastq_mean_length": parse_number(row.get("avg_len")),
        "fastq_max_length": parse_number(row.get("max_len")),
        "fastq_n50": parse_number(row.get("N50")),
        "fastq_q20_pct": parse_number(row.get("Q20(%)")),
        "fastq_q30_pct": parse_number(row.get("Q30(%)")),
    }


def library_status(fastq_qc, bam_qc):
    read_count = parse_number(fastq_qc.get("fastq_read_count"))
    mapping_rate = parse_number(bam_qc.get("primary_mapping_rate"))
    bam_status = bam_qc.get("sample_qc_status", NA)
    if read_count in {None, 0}:
        return "FAIL"
    if bam_status == "FAIL" or (mapping_rate is not None and mapping_rate < 0.80):
        return "FAIL"
    if bam_status == "WARN" or (mapping_rate is not None and mapping_rate < 0.90):
        return "WARN"
    return "PASS"


def metric_status(value, pass_min=None, warn_min=None, pass_max=None, fail_max=None):
    parsed = parse_number(value)
    if parsed is None:
        return "FAIL"
    if pass_min is not None:
        if parsed >= pass_min:
            return "PASS"
        if warn_min is not None and parsed >= warn_min:
            return "WARN"
        return "FAIL"
    if pass_max is not None:
        if parsed <= pass_max:
            return "PASS"
        if fail_max is not None and parsed > fail_max:
            return "FAIL"
        return "WARN"
    return "PASS"


def combined_real_sample_status(statuses):
    if any(status == "FAIL" for status in statuses):
        return "FAIL", "not ready"
    if any(status == "WARN" for status in statuses):
        return "WARN", "needs review"
    return "PASS", "CNV-ready"


def status_reasons(status_map):
    reasons = [metric for metric, status in status_map.items() if status != "PASS"]
    return ";".join(reasons) if reasons else "none"


def aggregate(
    manifest_path,
    raw_dir,
    bam_qc_dir,
    output_dir,
    preferred_bin_size="1000kb",
    barcode_components_path=None,
    barcode_component_stats_path=None,
):
    manifest = read_tsv(Path(manifest_path))
    raw_dir = Path(raw_dir)
    bam_qc_dir = Path(bam_qc_dir)
    output_dir = Path(output_dir)

    sample_bam = row_by_sample(read_tsv(bam_qc_dir / "sample_bam_qc.tsv"))
    uniformity = bin_row_by_sample(read_tsv(bam_qc_dir / "bin_uniformity_summary.tsv"), preferred_bin_size)

    fastq_rows = []
    alignment_rows = []
    summary_rows = []
    comparison_candidates = []

    for sample in manifest:
        sample_id = sample["sample_id"]
        role = sample_role(sample)
        fastq_qc = parse_seqkit_stats(raw_dir / sample_id / "fastq.seqkit_stats.tsv")
        bam_qc = sample_bam.get(sample_id, {})
        bin_qc = uniformity.get(sample_id, {})

        fastq_row = {
            "sample_id": sample_id,
            "fragment_class": sample.get("fragment_class", NA),
            "fastq_dir": sample.get("fastq_dir", NA),
            "fastq_paths": sample.get("fastq_paths", NA),
            **{key: fmt(value) for key, value in fastq_qc.items()},
        }
        fastq_rows.append(fastq_row)

        read_count = parse_number(fastq_row.get("fastq_read_count"))
        total_bases = parse_number(fastq_row.get("fastq_total_bases"))
        mapped_reads = parse_number(bam_qc.get("mapped_primary_reads"))
        mapped_bases = parse_number(bam_qc.get("primary_mapped_bases"))
        alignment_row = {
            "sample_id": sample_id,
            "fragment_class": sample.get("fragment_class", NA),
            "primary_mapping_rate": bam_qc.get("primary_mapping_rate", NA),
            "mapped_primary_reads": bam_qc.get("mapped_primary_reads", NA),
            "primary_mapped_bases": bam_qc.get("primary_mapped_bases", NA),
            "estimated_autosome_depth": bam_qc.get("estimated_autosome_depth", NA),
            "unmapped_rate": bam_qc.get("unmapped_rate", NA),
            "secondary_rate": bam_qc.get("secondary_rate", NA),
            "supplementary_rate": bam_qc.get("supplementary_rate", NA),
            "fastq_to_mapped_read_rate": fmt(safe_div(mapped_reads, read_count)),
            "mapped_bases_per_fastq_base": fmt(safe_div(mapped_bases, total_bases)),
            "sample_qc_status": bam_qc.get("sample_qc_status", NA),
        }
        alignment_rows.append(alignment_row)

        bin_zero_field = f"bin_{preferred_bin_size}_zero_bin_rate"
        bin_mad_field = f"bin_{preferred_bin_size}_mad_ratio"
        summary_rows.append(
            {
                "sample_id": sample_id,
                "fragment_class": sample.get("fragment_class", NA),
                "fastq_read_count": fastq_row.get("fastq_read_count", NA),
                "fastq_total_bases": fastq_row.get("fastq_total_bases", NA),
                "fastq_mean_length": fastq_row.get("fastq_mean_length", NA),
                "fastq_n50": fastq_row.get("fastq_n50", NA),
                "fastq_q20_pct": fastq_row.get("fastq_q20_pct", NA),
                "primary_mapping_rate": alignment_row["primary_mapping_rate"],
                "mapped_primary_reads": alignment_row["mapped_primary_reads"],
                "primary_mapped_bases": alignment_row["primary_mapped_bases"],
                "estimated_autosome_depth": alignment_row["estimated_autosome_depth"],
                "read_length_median_bam": bam_qc.get("read_length_median", NA),
                "read_length_n50_bam": bam_qc.get("read_length_n50", NA),
                bin_zero_field: bin_qc.get("zero_bin_rate", NA),
                bin_mad_field: bin_qc.get("bin_depth_mad_ratio", NA),
                "sample_qc_status": bam_qc.get("sample_qc_status", NA),
                "library_qc_status": library_status(fastq_row, bam_qc),
            }
        )
        comparison_candidates.append(
            {
                "sample": sample,
                "sample_id": sample_id,
                "role": role,
                "fastq_row": fastq_row,
                "alignment_row": alignment_row,
                "bam_qc": bam_qc,
                "bin_qc": bin_qc,
            }
        )

    baseline_mapping_rate = median(
        parse_number(row["alignment_row"].get("primary_mapping_rate"))
        for row in comparison_candidates
        if row["role"] == "baseline"
    )
    baseline_depth = median(
        parse_number(row["alignment_row"].get("estimated_autosome_depth"))
        for row in comparison_candidates
        if row["role"] == "baseline"
    )
    baseline_mad_ratio = median(
        parse_number(row["bin_qc"].get("bin_depth_mad_ratio"))
        for row in comparison_candidates
        if row["role"] == "baseline"
    )
    baseline_mapped_base_conversion = median(
        parse_number(row["alignment_row"].get("mapped_bases_per_fastq_base"))
        for row in comparison_candidates
        if row["role"] == "baseline"
    )

    comparison_rows = []
    mad_pass_max = max(0.12, (baseline_mad_ratio or 0) * 4)
    mad_fail_max = max(0.20, (baseline_mad_ratio or 0) * 8)
    for row in comparison_candidates:
        if row["role"] != "real":
            continue
        alignment_row = row["alignment_row"]
        bin_qc = row["bin_qc"]
        statuses = {
            "primary_mapping": metric_status(
                alignment_row.get("primary_mapping_rate"), pass_min=0.90, warn_min=0.80
            ),
            "depth": metric_status(
                alignment_row.get("estimated_autosome_depth"), pass_min=0.15, warn_min=0.10
            ),
            "zero_bin": metric_status(
                bin_qc.get("zero_bin_rate"), pass_max=0.01, fail_max=0.05
            ),
            "bin_uniformity": metric_status(
                bin_qc.get("bin_depth_mad_ratio"), pass_max=mad_pass_max, fail_max=mad_fail_max
            ),
        }
        qc_status, cnv_ready_status = combined_real_sample_status(statuses.values())
        comparison_rows.append(
            {
                "sample_id": row["sample_id"],
                "fragment_class": row["sample"].get("fragment_class", NA),
                "fastq_read_count": row["fastq_row"].get("fastq_read_count", NA),
                "fastq_total_bases": row["fastq_row"].get("fastq_total_bases", NA),
                "primary_mapping_rate": alignment_row.get("primary_mapping_rate", NA),
                "mapped_bases_per_fastq_base": alignment_row.get("mapped_bases_per_fastq_base", NA),
                "estimated_autosome_depth": alignment_row.get("estimated_autosome_depth", NA),
                f"bin_{preferred_bin_size}_zero_bin_rate": bin_qc.get("zero_bin_rate", NA),
                f"bin_{preferred_bin_size}_mad_ratio": bin_qc.get("bin_depth_mad_ratio", NA),
                "baseline_primary_mapping_rate": fmt(baseline_mapping_rate),
                "baseline_estimated_autosome_depth": fmt(baseline_depth),
                "baseline_mapped_bases_per_fastq_base": fmt(baseline_mapped_base_conversion),
                "baseline_mad_ratio": fmt(baseline_mad_ratio),
                "primary_mapping_status": statuses["primary_mapping"],
                "depth_status": statuses["depth"],
                "zero_bin_status": statuses["zero_bin"],
                "bin_uniformity_status": statuses["bin_uniformity"],
                "qc_status": qc_status,
                "cnv_ready_status": cnv_ready_status,
                "review_reasons": status_reasons(statuses),
            }
        )

    write_tsv(
        output_dir / "fastq_qc.tsv",
        fastq_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_dir",
            "fastq_paths",
            "fastq_read_count",
            "fastq_total_bases",
            "fastq_min_length",
            "fastq_mean_length",
            "fastq_max_length",
            "fastq_n50",
            "fastq_q20_pct",
            "fastq_q30_pct",
        ],
    )
    write_tsv(
        output_dir / "alignment_qc.tsv",
        alignment_rows,
        [
            "sample_id",
            "fragment_class",
            "primary_mapping_rate",
            "mapped_primary_reads",
            "primary_mapped_bases",
            "estimated_autosome_depth",
            "unmapped_rate",
            "secondary_rate",
            "supplementary_rate",
            "fastq_to_mapped_read_rate",
            "mapped_bases_per_fastq_base",
            "sample_qc_status",
        ],
    )
    write_tsv(
        output_dir / "library_qc_summary.tsv",
        summary_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_read_count",
            "fastq_total_bases",
            "fastq_mean_length",
            "fastq_n50",
            "fastq_q20_pct",
            "primary_mapping_rate",
            "mapped_primary_reads",
            "primary_mapped_bases",
            "estimated_autosome_depth",
            "read_length_median_bam",
            "read_length_n50_bam",
            f"bin_{preferred_bin_size}_zero_bin_rate",
            f"bin_{preferred_bin_size}_mad_ratio",
            "sample_qc_status",
            "library_qc_status",
        ],
    )
    write_tsv(
        output_dir / "barcode_library_qc_summary.tsv",
        summary_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_read_count",
            "fastq_total_bases",
            "fastq_mean_length",
            "fastq_n50",
            "fastq_q20_pct",
            "primary_mapping_rate",
            "mapped_primary_reads",
            "primary_mapped_bases",
            "estimated_autosome_depth",
            "read_length_median_bam",
            "read_length_n50_bam",
            f"bin_{preferred_bin_size}_zero_bin_rate",
            f"bin_{preferred_bin_size}_mad_ratio",
            "sample_qc_status",
            "library_qc_status",
        ],
    )
    write_tsv(
        output_dir / "real_sample_library_qc_comparison.tsv",
        comparison_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_read_count",
            "fastq_total_bases",
            "primary_mapping_rate",
            "mapped_bases_per_fastq_base",
            "estimated_autosome_depth",
            f"bin_{preferred_bin_size}_zero_bin_rate",
            f"bin_{preferred_bin_size}_mad_ratio",
            "baseline_primary_mapping_rate",
            "baseline_estimated_autosome_depth",
            "baseline_mapped_bases_per_fastq_base",
            "baseline_mad_ratio",
            "primary_mapping_status",
            "depth_status",
            "zero_bin_status",
            "bin_uniformity_status",
            "qc_status",
            "cnv_ready_status",
            "review_reasons",
        ],
    )
    write_tsv(
        output_dir / "barcode_library_qc_comparison.tsv",
        comparison_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_read_count",
            "fastq_total_bases",
            "primary_mapping_rate",
            "mapped_bases_per_fastq_base",
            "estimated_autosome_depth",
            f"bin_{preferred_bin_size}_zero_bin_rate",
            f"bin_{preferred_bin_size}_mad_ratio",
            "baseline_primary_mapping_rate",
            "baseline_estimated_autosome_depth",
            "baseline_mapped_bases_per_fastq_base",
            "baseline_mad_ratio",
            "primary_mapping_status",
            "depth_status",
            "zero_bin_status",
            "bin_uniformity_status",
            "qc_status",
            "cnv_ready_status",
            "review_reasons",
        ],
    )
    write_barcode_component_qc(
        output_dir / "barcode_component_fastq_qc.tsv",
        barcode_components_path,
        barcode_component_stats_path,
    )


def write_barcode_component_qc(output_path, components_path=None, stats_path=None):
    fieldnames = [
        "sample_id",
        "run_id",
        "run_label",
        "barcode",
        "read_class",
        "fastq_path",
        "fastq_read_count",
        "fastq_total_bases",
        "fastq_min_length",
        "fastq_mean_length",
        "fastq_max_length",
        "fastq_n50",
        "fastq_q20_pct",
        "fastq_q30_pct",
    ]
    if not components_path:
        write_tsv(output_path, [], fieldnames)
        return

    components_path = Path(components_path)
    if not components_path.exists():
        write_tsv(output_path, [], fieldnames)
        return
    components = read_tsv(components_path)
    stats_by_file = {}
    if stats_path and Path(stats_path).exists():
        for row in read_tsv(Path(stats_path)):
            path = row.get("file")
            if path:
                stats_by_file[path] = parse_seqkit_stats_row(row)

    rows = []
    for component in components:
        stats = stats_by_file.get(component.get("fastq_path", ""), {})
        rows.append(
            {
                "sample_id": component.get("sample_id", NA),
                "run_id": component.get("run_id", NA),
                "run_label": component.get("run_label", NA),
                "barcode": component.get("barcode", NA),
                "read_class": component.get("read_class", NA),
                "fastq_path": component.get("fastq_path", NA),
                **{key: fmt(value) for key, value in stats.items()},
            }
        )
    write_tsv(output_path, rows, fieldnames)


def main():
    parser = argparse.ArgumentParser(description="Aggregate Nano-cnvseq library QC outputs.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--raw-dir", required=True)
    parser.add_argument("--bam-qc-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--preferred-bin-size", default="1000kb")
    parser.add_argument("--barcode-components", default="")
    parser.add_argument("--barcode-component-stats", default="")
    args = parser.parse_args()
    aggregate(
        manifest_path=args.manifest,
        raw_dir=args.raw_dir,
        bam_qc_dir=args.bam_qc_dir,
        output_dir=args.output_dir,
        preferred_bin_size=args.preferred_bin_size,
        barcode_components_path=args.barcode_components,
        barcode_component_stats_path=args.barcode_component_stats,
    )


if __name__ == "__main__":
    main()
