#!/usr/bin/env python3
"""Create review-only CNV signal tables from barcode-level QC outputs."""

from __future__ import annotations

import argparse
import csv
import html
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


NA = "NA"
AUTOSOMES = {f"chr{idx}" for idx in range(1, 23)}
SEX_CHROMS = {"chrX", "chrY"}
CHROM_ORDER = [f"chr{idx}" for idx in range(1, 23)] + ["chrX", "chrY"]
CHROM_SORT = {chrom: idx for idx, chrom in enumerate(CHROM_ORDER)}


def read_tsv(path: Path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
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


def median_or_none(values):
    values = [value for value in values if value is not None]
    if not values:
        return None
    return median(values)


def log2_or_none(value):
    if value is None or value <= 0:
        return None
    return math.log2(value)


def role_for_chrom(chrom):
    if chrom in AUTOSOMES:
        return "autosome"
    if chrom == "chrX":
        return "sex_x"
    if chrom == "chrY":
        return "sex_y"
    return "other"


def truthy(value):
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def by_sample(rows):
    return {row["sample_id"]: row for row in rows}


def sample_ids_from_manifest(path: Path):
    return [row["sample_id"] for row in read_tsv(path)]


def bin_call(copy_number, role):
    if role != "autosome" or copy_number is None:
        return "sex_chromosome_review" if role in {"sex_x", "sex_y"} else "filtered"
    if copy_number <= 0.6:
        return "deletion"
    if copy_number <= 1.2:
        return "loss"
    if copy_number >= 4.0:
        return "amplification"
    if copy_number >= 2.8:
        return "gain"
    return "neutral"


def call_direction(call_type):
    if call_type in {"gain", "amplification"}:
        return "gain"
    if call_type in {"loss", "deletion"}:
        return "loss"
    return "neutral"


def strongest_call(call_types):
    order = ["neutral", "gain", "loss", "amplification", "deletion"]
    return max(call_types, key=lambda call: order.index(call) if call in order else 0)


def choose_baseline_depth(rows):
    neutral_candidates = []
    all_depths = []
    for row in rows:
        depth = parse_number(row.get("raw_depth"))
        if depth is None:
            continue
        all_depths.append(float(depth))
        normalized = parse_number(row.get("normalized_depth"))
        if normalized is not None and 0.75 <= normalized <= 1.25:
            neutral_candidates.append(float(depth))
    if neutral_candidates:
        return median(neutral_candidates)
    if all_depths:
        return median(all_depths)
    return None


def build_bin_profile(bin_rows, sample_ids, bin_sizes, comparison_by_sample):
    grouped = defaultdict(list)
    for row in bin_rows:
        sample_id = row.get("sample_id")
        bin_size = row.get("bin_size")
        if sample_id in sample_ids and bin_size in bin_sizes:
            grouped[(sample_id, bin_size)].append(row)

    baseline_depth = {}
    for key, rows in grouped.items():
        usable_autosome = [
            row
            for row in rows
            if role_for_chrom(row.get("chrom")) == "autosome" and truthy(row.get("usable"))
        ]
        baseline_depth[key] = choose_baseline_depth(usable_autosome)

    profile_rows = []
    for sample_id in sample_ids:
        comparison = comparison_by_sample.get(sample_id, {})
        for bin_size in bin_sizes:
            rows = sorted(
                grouped.get((sample_id, bin_size), []),
                key=lambda row: (CHROM_SORT.get(row.get("chrom"), 999), parse_number(row.get("start")) or 0),
            )
            sample_baseline = baseline_depth.get((sample_id, bin_size))
            for row in rows:
                chrom = row.get("chrom", "")
                role = role_for_chrom(chrom)
                raw_depth = parse_number(row.get("raw_depth"))
                ratio = safe_div(raw_depth, sample_baseline)
                copy_number = 2 * ratio if ratio is not None else None
                call = bin_call(copy_number, role)
                notes = []
                if not truthy(row.get("usable")):
                    notes.append("not_usable")
                if role in {"sex_x", "sex_y"}:
                    notes.append("sex_chromosome_review")
                if raw_depth is None:
                    notes.append("missing_depth")
                profile_rows.append(
                    {
                        "sample_id": sample_id,
                        "qc_status": comparison.get("qc_status", NA),
                        "cnv_ready_status": comparison.get("cnv_ready_status", NA),
                        "bin_size": bin_size,
                        "chrom": chrom,
                        "start": row.get("start", NA),
                        "end": row.get("end", NA),
                        "role": role,
                        "usable": row.get("usable", NA),
                        "raw_depth": fmt(raw_depth),
                        "baseline_depth": fmt(sample_baseline),
                        "depth_ratio": fmt(ratio),
                        "log2_ratio": fmt(log2_or_none(ratio)),
                        "copy_number": fmt(copy_number),
                        "bin_call": call,
                        "filter_notes": ";".join(notes) if notes else "none",
                    }
                )
    return profile_rows


def segment_confidence(bin_count, length_bp):
    if bin_count >= 3 and length_bp >= 1:
        return "high"
    if bin_count == 2:
        return "moderate"
    return "low"


def flush_segment(segment_rows, current):
    if not current:
        return
    copy_numbers = [parse_number(row["copy_number"]) for row in current["rows"]]
    log2_ratios = [parse_number(row["log2_ratio"]) for row in current["rows"]]
    start = min(parse_number(row["start"]) for row in current["rows"])
    end = max(parse_number(row["end"]) for row in current["rows"])
    call_type = strongest_call([row["bin_call"] for row in current["rows"]])
    bin_count = len(current["rows"])
    length_bp = end - start
    segment_rows.append(
        {
            "sample_id": current["sample_id"],
            "bin_size": current["bin_size"],
            "chrom": current["chrom"],
            "start": fmt(start),
            "end": fmt(end),
            "length_bp": fmt(length_bp),
            "bin_count": fmt(bin_count),
            "call_type": call_type,
            "direction": current["direction"],
            "median_copy_number": fmt(median_or_none(copy_numbers)),
            "median_log2_ratio": fmt(median_or_none(log2_ratios)),
            "confidence": segment_confidence(bin_count, length_bp),
            "filter_notes": "review_only",
        }
    )


def build_segments(profile_rows):
    segment_rows = []
    sortable = sorted(
        profile_rows,
        key=lambda row: (
            row["sample_id"],
            row["bin_size"],
            CHROM_SORT.get(row["chrom"], 999),
            parse_number(row["start"]) or 0,
        ),
    )
    current = None
    for row in sortable:
        direction = call_direction(row.get("bin_call"))
        if row.get("role") != "autosome" or row.get("usable") != "true" or direction == "neutral":
            flush_segment(segment_rows, current)
            current = None
            continue
        start = parse_number(row.get("start"))
        can_merge = (
            current
            and current["sample_id"] == row["sample_id"]
            and current["bin_size"] == row["bin_size"]
            and current["chrom"] == row["chrom"]
            and current["direction"] == direction
            and start is not None
            and start <= current["end"]
        )
        if not can_merge:
            flush_segment(segment_rows, current)
            current = {
                "sample_id": row["sample_id"],
                "bin_size": row["bin_size"],
                "chrom": row["chrom"],
                "direction": direction,
                "rows": [],
                "end": parse_number(row.get("end")) or 0,
            }
        current["rows"].append(row)
        current["end"] = max(current["end"], parse_number(row.get("end")) or current["end"])
    flush_segment(segment_rows, current)
    return segment_rows


def build_chromosome_summary(chrom_rows, sample_ids, comparison_by_sample):
    rows = []
    for row in chrom_rows:
        sample_id = row.get("sample_id")
        if sample_id not in sample_ids:
            continue
        role = row.get("role") or role_for_chrom(row.get("chrom"))
        fold = parse_number(row.get("chr_fold_vs_autosome_median"))
        z_score = parse_number(row.get("chr_robust_z"))
        signal_level = "neutral"
        if z_score is not None and abs(z_score) >= 4:
            signal_level = "strong_flag"
        elif z_score is not None and abs(z_score) >= 3:
            signal_level = "flag"
        direction = "neutral"
        if z_score is not None and z_score > 0:
            direction = "gain"
        elif z_score is not None and z_score < 0:
            direction = "loss"
        comparison = comparison_by_sample.get(sample_id, {})
        rows.append(
            {
                "sample_id": sample_id,
                "qc_status": comparison.get("qc_status", NA),
                "cnv_ready_status": comparison.get("cnv_ready_status", NA),
                "chrom": row.get("chrom", NA),
                "role": role,
                "chr_mean_depth": row.get("chr_mean_depth", NA),
                "chr_fold_vs_autosome_median": fmt(fold),
                "chr_log2_ratio": fmt(log2_or_none(fold)),
                "chr_robust_z": fmt(z_score),
                "signal_direction": direction,
                "signal_level": signal_level,
                "signal_scope": "sex_chromosome_review" if role in {"sex_x", "sex_y"} else "autosome_cnv_review",
                "mapping_caveat": "primary_mapping"
                if "primary_mapping" in comparison.get("review_reasons", "")
                else "none",
            }
        )
    return rows


def infer_sex(chr_x_ratio, chr_y_ratio):
    y = parse_number(chr_y_ratio)
    x = parse_number(chr_x_ratio)
    if y is not None and y <= 0.05:
        return "female"
    if y is not None and y > 0.05 and x is not None and x <= 0.75:
        return "male"
    return "unknown"


def build_sex_review(sample_manifest, sample_bam_by_sample):
    rows = []
    for sample in sample_manifest:
        sample_id = sample["sample_id"]
        bam = sample_bam_by_sample.get(sample_id, {})
        inferred = infer_sex(bam.get("chrX_auto_ratio"), bam.get("chrY_auto_ratio"))
        expected = sample.get("expected_sex", "unknown") or "unknown"
        if expected == "unknown":
            status = "REVIEW"
            notes = "expected_sex_unknown"
        elif inferred == "unknown":
            status = "REVIEW"
            notes = "inferred_sex_unknown"
        elif inferred == expected:
            status = "PASS"
            notes = "consistent"
        else:
            status = "WARN"
            notes = "expected_inferred_mismatch"
        rows.append(
            {
                "sample_id": sample_id,
                "expected_sex": expected,
                "inferred_sex": inferred,
                "chrX_auto_ratio": bam.get("chrX_auto_ratio", NA),
                "chrY_auto_ratio": bam.get("chrY_auto_ratio", NA),
                "sex_review_status": status,
                "sex_review_notes": notes,
            }
        )
    return rows


def build_mapping_loss_triage(sample_manifest, sample_bam_by_sample, comparison_by_sample):
    rows = []
    for sample in sample_manifest:
        sample_id = sample["sample_id"]
        bam = sample_bam_by_sample.get(sample_id, {})
        comparison = comparison_by_sample.get(sample_id, {})
        primary_mapping = parse_number(comparison.get("primary_mapping_rate"))
        primary_status = comparison.get("primary_mapping_status", NA)
        needs_review = primary_status != "PASS" or (primary_mapping is not None and primary_mapping < 0.90)
        rows.append(
            {
                "sample_id": sample_id,
                "cnv_ready_status": comparison.get("cnv_ready_status", sample.get("cnv_ready_status", NA)),
                "primary_mapping_rate": comparison.get("primary_mapping_rate", NA),
                "primary_mapping_status": primary_status,
                "mapped_bases_per_fastq_base": comparison.get("mapped_bases_per_fastq_base", NA),
                "unmapped_rate": bam.get("unmapped_rate", NA),
                "secondary_rate": bam.get("secondary_rate", NA),
                "supplementary_rate": bam.get("supplementary_rate", NA),
                "mapping_loss_status": "REVIEW" if needs_review else "PASS",
                "recommended_follow_up": "review_unmapped_secondary_supplementary_low_mapq"
                if needs_review
                else "none",
            }
        )
    return rows


def expected_direction(category):
    lower = (category or "").lower()
    if any(token in lower for token in ["deletion", "loss", "45x"]):
        return "loss"
    if any(token in lower for token in ["duplication", "gain", "trisomy"]):
        return "gain"
    if "negative" in lower or "no_detected" in lower:
        return "none"
    return "unknown"


def locus_matches(chrom, expected_locus):
    locus = (expected_locus or "").strip()
    if locus in {"", NA}:
        return False
    if locus == "sex_chromosome":
        return chrom in SEX_CHROMS
    return locus.startswith(chrom)


def build_report_category_comparison(expected_rows, comparison_by_sample, chrom_rows, segment_rows):
    chrom_by_sample = defaultdict(list)
    for row in chrom_rows:
        chrom_by_sample[row["sample_id"]].append(row)
    seg_by_sample = defaultdict(list)
    for row in segment_rows:
        seg_by_sample[row["sample_id"]].append(row)

    rows = []
    for expected in expected_rows:
        sample_id = expected["sample_id"]
        category = expected.get("expected_category", NA)
        locus = expected.get("expected_locus", NA)
        direction = expected_direction(category)
        segments = seg_by_sample.get(sample_id, [])
        matching_segments = [
            row
            for row in segments
            if locus_matches(row["chrom"], locus) and call_direction(row["call_type"]) == direction
        ]
        matching_chrom_flags = [
            row
            for row in chrom_by_sample.get(sample_id, [])
            if row["signal_level"] in {"flag", "strong_flag"}
            and locus_matches(row["chrom"], locus)
            and row["signal_direction"] == direction
        ]
        any_segments = segments
        observed_signal = "none"
        observed_loci = "none"
        if matching_segments:
            observed_signal = direction
            observed_loci = ";".join(
                f"{row['chrom']}:{row['start']}-{row['end']}:{row['call_type']}"
                for row in matching_segments
            )
        elif matching_chrom_flags:
            observed_signal = direction
            observed_loci = ";".join(
                f"{row['chrom']}:{row['signal_direction']}:{row['chr_robust_z']}"
                for row in matching_chrom_flags
            )
        elif any_segments:
            observed_signal = ";".join(sorted({call_direction(row["call_type"]) for row in any_segments}))
            observed_loci = ";".join(
                f"{row['chrom']}:{row['start']}-{row['end']}:{row['call_type']}"
                for row in any_segments[:5]
            )

        strongest = "none"
        flagged = [
            row
            for row in chrom_by_sample.get(sample_id, [])
            if row["signal_level"] in {"flag", "strong_flag"}
        ]
        if flagged:
            flagged = sorted(
                flagged,
                key=lambda row: abs(parse_number(row["chr_robust_z"]) or 0),
                reverse=True,
            )
            top = flagged[0]
            strongest = f"{top['chrom']}:{top['signal_direction']}:{top['chr_robust_z']}"

        if "metadata_only" in category:
            status = "not_evaluated"
            notes = "metadata_sample_not_report_label"
        elif direction == "none":
            status = "consistent" if not segments and not flagged else "review"
            notes = "negative_category"
        elif matching_segments or matching_chrom_flags:
            status = "consistent"
            notes = "expected_locus_signal_observed"
        else:
            status = "not_observed"
            notes = "expected_locus_signal_not_observed"

        comparison = comparison_by_sample.get(sample_id, {})
        rows.append(
            {
                "sample_id": sample_id,
                "expected_category": category,
                "expected_locus": locus,
                "expected_classification": expected.get("expected_classification", NA),
                "qc_status": comparison.get("qc_status", NA),
                "cnv_ready_status": comparison.get("cnv_ready_status", NA),
                "observed_signal": observed_signal,
                "observed_loci": observed_loci,
                "strongest_chromosome_signal": strongest,
                "segment_count": fmt(len(segments)),
                "category_match_status": status,
                "review_notes": notes,
            }
        )
    return rows


def svg_polyline(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def render_svg_plot(sample_id, bin_size, rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width = 1000
    height = 280
    left = 52
    right = 20
    top = 22
    bottom = 44
    inner_w = width - left - right
    inner_h = height - top - bottom
    data = [
        row
        for row in rows
        if row["sample_id"] == sample_id
        and row["bin_size"] == bin_size
        and row["role"] == "autosome"
        and row["usable"] == "true"
    ]
    if not data:
        output_path.write_text(
            f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{width}\" height=\"{height}\"><text x=\"20\" y=\"40\">No usable data</text></svg>\n",
            encoding="utf-8",
        )
        return
    data = sorted(data, key=lambda row: (CHROM_SORT.get(row["chrom"], 999), parse_number(row["start"]) or 0))
    max_cn = max(4.5, max(parse_number(row["copy_number"]) or 0 for row in data))

    def x_at(index):
        if len(data) == 1:
            return left + inner_w / 2
        return left + (inner_w * index / (len(data) - 1))

    def y_at(copy_number):
        value = min(max(copy_number or 0, 0), max_cn)
        return top + inner_h - (inner_h * value / max_cn)

    points = [
        (x_at(idx), y_at(parse_number(row["copy_number"])))
        for idx, row in enumerate(data)
    ]
    chrom_indices = defaultdict(list)
    for idx, row in enumerate(data):
        chrom_indices[row["chrom"]].append(idx)
    chrom_labels = []
    for chrom in CHROM_ORDER[:22]:
        indices = chrom_indices.get(chrom)
        if not indices:
            continue
        mid = (indices[0] + indices[-1]) / 2
        chrom_labels.append(
            f"<text x=\"{x_at(mid):.1f}\" y=\"{height - 16}\" text-anchor=\"middle\" font-size=\"9\" fill=\"#444\">{html.escape(chrom.replace('chr', ''))}</text>"
        )
    reference_lines = []
    for value, label in [(1, "CN1"), (2, "CN2"), (3, "CN3")]:
        y = y_at(value)
        reference_lines.append(
            f"<line x1=\"{left}\" y1=\"{y:.1f}\" x2=\"{width - right}\" y2=\"{y:.1f}\" stroke=\"#d0d0d0\" stroke-width=\"1\"/>"
            f"<text x=\"12\" y=\"{y + 4:.1f}\" font-size=\"10\" fill=\"#666\">{label}</text>"
        )
    svg = (
        f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{width}\" height=\"{height}\" viewBox=\"0 0 {width} {height}\">\n"
        "<rect width=\"100%\" height=\"100%\" fill=\"white\"/>\n"
        f"<text x=\"{left}\" y=\"15\" font-size=\"14\" font-family=\"Arial\" fill=\"#222\">{html.escape(sample_id)} {html.escape(bin_size)} genome-wide CN profile</text>\n"
        + "\n".join(reference_lines)
        + f"\n<polyline points=\"{svg_polyline(points)}\" fill=\"none\" stroke=\"#1f77b4\" stroke-width=\"1.4\"/>\n"
        f"<line x1=\"{left}\" y1=\"{top}\" x2=\"{left}\" y2=\"{height - bottom}\" stroke=\"#555\" stroke-width=\"1\"/>\n"
        f"<line x1=\"{left}\" y1=\"{height - bottom}\" x2=\"{width - right}\" y2=\"{height - bottom}\" stroke=\"#555\" stroke-width=\"1\"/>\n"
        + "\n".join(chrom_labels)
        + "\n</svg>\n"
    )
    output_path.write_text(svg, encoding="utf-8")


def write_plots(plots_dir, sample_ids, bin_sizes, profile_rows):
    for sample_id in sample_ids:
        for bin_size in bin_sizes:
            render_svg_plot(
                sample_id,
                bin_size,
                profile_rows,
                Path(plots_dir) / f"{sample_id}.{bin_size}.genome_wide_cn.svg",
            )


def aggregate(
    input_tables_dir,
    output_dir,
    sample_manifest_path,
    expected_categories_path,
    bin_sizes,
    preferred_bin_size="1000kb",
    plots_dir=None,
):
    input_tables_dir = Path(input_tables_dir)
    output_dir = Path(output_dir)
    sample_manifest = read_tsv(Path(sample_manifest_path))
    sample_ids = [row["sample_id"] for row in sample_manifest]
    expected_rows = [
        row
        for row in read_tsv(Path(expected_categories_path))
        if row.get("sample_id") in set(sample_ids)
    ]

    bin_rows = read_tsv(input_tables_dir / "bin_coverage.tsv")
    raw_chrom_rows = read_tsv(input_tables_dir / "chromosome_coverage.tsv")
    comparison_by_sample = by_sample(read_tsv(input_tables_dir / "barcode_library_qc_comparison.tsv"))
    sample_bam_by_sample = by_sample(read_tsv(input_tables_dir / "sample_bam_qc.tsv"))

    profile_rows = build_bin_profile(bin_rows, sample_ids, bin_sizes, comparison_by_sample)
    segment_rows = build_segments(profile_rows)
    chromosome_rows = build_chromosome_summary(raw_chrom_rows, sample_ids, comparison_by_sample)
    sex_rows = build_sex_review(sample_manifest, sample_bam_by_sample)
    mapping_rows = build_mapping_loss_triage(sample_manifest, sample_bam_by_sample, comparison_by_sample)
    report_rows = build_report_category_comparison(
        expected_rows,
        comparison_by_sample,
        chromosome_rows,
        [row for row in segment_rows if row["bin_size"] == preferred_bin_size],
    )

    write_tsv(
        output_dir / "chromosome_signal_summary.tsv",
        chromosome_rows,
        [
            "sample_id",
            "qc_status",
            "cnv_ready_status",
            "chrom",
            "role",
            "chr_mean_depth",
            "chr_fold_vs_autosome_median",
            "chr_log2_ratio",
            "chr_robust_z",
            "signal_direction",
            "signal_level",
            "signal_scope",
            "mapping_caveat",
        ],
    )
    write_tsv(
        output_dir / "sex_chromosome_review.tsv",
        sex_rows,
        [
            "sample_id",
            "expected_sex",
            "inferred_sex",
            "chrX_auto_ratio",
            "chrY_auto_ratio",
            "sex_review_status",
            "sex_review_notes",
        ],
    )
    write_tsv(
        output_dir / "bin_cn_profile.tsv",
        profile_rows,
        [
            "sample_id",
            "qc_status",
            "cnv_ready_status",
            "bin_size",
            "chrom",
            "start",
            "end",
            "role",
            "usable",
            "raw_depth",
            "baseline_depth",
            "depth_ratio",
            "log2_ratio",
            "copy_number",
            "bin_call",
            "filter_notes",
        ],
    )
    write_tsv(
        output_dir / "segment_candidates.tsv",
        segment_rows,
        [
            "sample_id",
            "bin_size",
            "chrom",
            "start",
            "end",
            "length_bp",
            "bin_count",
            "call_type",
            "direction",
            "median_copy_number",
            "median_log2_ratio",
            "confidence",
            "filter_notes",
        ],
    )
    write_tsv(
        output_dir / "report_category_comparison.tsv",
        report_rows,
        [
            "sample_id",
            "expected_category",
            "expected_locus",
            "expected_classification",
            "qc_status",
            "cnv_ready_status",
            "observed_signal",
            "observed_loci",
            "strongest_chromosome_signal",
            "segment_count",
            "category_match_status",
            "review_notes",
        ],
    )
    write_tsv(
        output_dir / "mapping_loss_triage.tsv",
        mapping_rows,
        [
            "sample_id",
            "cnv_ready_status",
            "primary_mapping_rate",
            "primary_mapping_status",
            "mapped_bases_per_fastq_base",
            "unmapped_rate",
            "secondary_rate",
            "supplementary_rate",
            "mapping_loss_status",
            "recommended_follow_up",
        ],
    )
    write_plots(plots_dir or (output_dir / "plots"), sample_ids, bin_sizes, profile_rows)


def main():
    parser = argparse.ArgumentParser(description="Aggregate barcode-level CNV review outputs.")
    parser.add_argument("--input-tables-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--sample-manifest", required=True)
    parser.add_argument("--expected-categories", required=True)
    parser.add_argument("--bin-sizes", required=True, nargs="+")
    parser.add_argument("--preferred-bin-size", default="1000kb")
    parser.add_argument("--plots-dir", default="")
    args = parser.parse_args()
    aggregate(
        input_tables_dir=args.input_tables_dir,
        output_dir=args.output_dir,
        sample_manifest_path=args.sample_manifest,
        expected_categories_path=args.expected_categories,
        bin_sizes=args.bin_sizes,
        preferred_bin_size=args.preferred_bin_size,
        plots_dir=args.plots_dir or None,
    )


if __name__ == "__main__":
    main()
