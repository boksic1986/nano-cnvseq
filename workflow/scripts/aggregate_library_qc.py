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


def parse_seqkit_stats(path: Path):
    if not path.exists():
        return {}
    rows = read_tsv(path)
    data_rows = [row for row in rows if row.get("file") and row.get("file") != "file"]
    if not data_rows:
        return {}
    row = data_rows[0]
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


def aggregate(manifest_path, raw_dir, bam_qc_dir, output_dir, preferred_bin_size="1000kb"):
    manifest = read_tsv(Path(manifest_path))
    raw_dir = Path(raw_dir)
    bam_qc_dir = Path(bam_qc_dir)
    output_dir = Path(output_dir)

    sample_bam = row_by_sample(read_tsv(bam_qc_dir / "sample_bam_qc.tsv"))
    uniformity = bin_row_by_sample(read_tsv(bam_qc_dir / "bin_uniformity_summary.tsv"), preferred_bin_size)

    fastq_rows = []
    alignment_rows = []
    summary_rows = []

    for sample in manifest:
        sample_id = sample["sample_id"]
        fastq_qc = parse_seqkit_stats(raw_dir / sample_id / "fastq.seqkit_stats.tsv")
        bam_qc = sample_bam.get(sample_id, {})
        bin_qc = uniformity.get(sample_id, {})

        fastq_row = {
            "sample_id": sample_id,
            "fragment_class": sample.get("fragment_class", NA),
            "fastq_dir": sample.get("fastq_dir", NA),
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

    write_tsv(
        output_dir / "fastq_qc.tsv",
        fastq_rows,
        [
            "sample_id",
            "fragment_class",
            "fastq_dir",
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


def main():
    parser = argparse.ArgumentParser(description="Aggregate Nano-cnvseq library QC outputs.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--raw-dir", required=True)
    parser.add_argument("--bam-qc-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--preferred-bin-size", default="1000kb")
    args = parser.parse_args()
    aggregate(
        manifest_path=args.manifest,
        raw_dir=args.raw_dir,
        bam_qc_dir=args.bam_qc_dir,
        output_dir=args.output_dir,
        preferred_bin_size=args.preferred_bin_size,
    )


if __name__ == "__main__":
    main()
