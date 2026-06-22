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


PLOT_Y_MIN = -1.25
PLOT_Y_MAX = 1.0
COLOR_NEUTRAL = "#4a4a4a"
COLOR_GAIN = "#d95f02"
COLOR_LOSS = "#1f78b4"
COLOR_FILTERED = "#c9ced6"
COLOR_PASS = "#2e7d32"
COLOR_REVIEW = "#d9822b"
COLOR_FAIL = "#b42318"


def escape_text(value):
    return html.escape(str(value if value is not None else NA))


def clamp(value, lower, upper):
    return min(max(value, lower), upper)


def first_number(row, fields):
    for field in fields:
        value = parse_number(row.get(field))
        if value is not None:
            return float(value)
    return None


def status_color(status):
    text = str(status or "").lower()
    if "fail" in text or "not ready" in text:
        return COLOR_FAIL
    if "ready" in text or "pass" in text:
        return COLOR_PASS
    if "review" in text or "warn" in text:
        return COLOR_REVIEW
    return "#697386"


def call_color(row):
    if row.get("usable") != "true" or row.get("filter_notes") not in {"", "none", None}:
        return COLOR_FILTERED
    call = row.get("bin_call")
    if call in {"gain", "amplification"}:
        return COLOR_GAIN
    if call in {"loss", "deletion"}:
        return COLOR_LOSS
    return COLOR_NEUTRAL


def call_class(row):
    if row.get("usable") != "true" or row.get("filter_notes") not in {"", "none", None}:
        return "filtered"
    call = row.get("bin_call")
    if call in {"gain", "amplification"}:
        return "gain"
    if call in {"loss", "deletion"}:
        return "loss"
    return "neutral"


def log2_value_for_plot(row):
    value = parse_number(row.get("log2_ratio"))
    if value is not None:
        return float(value)
    ratio = parse_number(row.get("depth_ratio"))
    if ratio == 0:
        return PLOT_Y_MIN
    copy_number = parse_number(row.get("copy_number"))
    if copy_number == 0:
        return PLOT_Y_MIN
    return None


def segment_log2_for_plot(segment):
    value = parse_number(segment.get("median_log2_ratio"))
    if value is not None:
        return float(value)
    copy_number = parse_number(segment.get("median_copy_number"))
    if copy_number is None:
        return None
    if copy_number <= 0:
        return PLOT_Y_MIN
    return log2_or_none(copy_number / 2)


def read_optional_tsv(path: Path):
    if Path(path).exists():
        return read_tsv(path)
    return []


def render_svg_plot(sample_id, bin_size, rows, segment_rows, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width = 1000
    height = 330
    left = 66
    right = 26
    top = 36
    bottom = 54
    inner_w = width - left - right
    inner_h = height - top - bottom
    data = [
        row
        for row in rows
        if row["sample_id"] == sample_id
        and row["bin_size"] == bin_size
        and row["role"] == "autosome"
    ]
    if not data:
        output_path.write_text(
            f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{width}\" height=\"{height}\"><text x=\"20\" y=\"40\">No usable data</text></svg>\n",
            encoding="utf-8",
        )
        return
    data = sorted(data, key=lambda row: (CHROM_SORT.get(row["chrom"], 999), parse_number(row["start"]) or 0))

    def x_at(index):
        if len(data) == 1:
            return left + inner_w / 2
        return left + (inner_w * index / (len(data) - 1))

    def y_at(log2_ratio):
        value = clamp(log2_ratio, PLOT_Y_MIN, PLOT_Y_MAX)
        fraction = (value - PLOT_Y_MIN) / (PLOT_Y_MAX - PLOT_Y_MIN)
        return top + inner_h - inner_h * fraction

    chrom_indices = defaultdict(list)
    for idx, row in enumerate(data):
        chrom_indices[row["chrom"]].append(idx)
    background_bands = []
    chrom_boundaries = []
    chrom_labels = []
    for band_idx, chrom in enumerate(CHROM_ORDER[:22]):
        indices = chrom_indices.get(chrom)
        if not indices:
            continue
        x1 = x_at(indices[0])
        x2 = x_at(indices[-1])
        if len(indices) == 1:
            half = max(3, inner_w / max(len(data), 1) * 0.45)
            x1 -= half
            x2 += half
        if band_idx % 2 == 1:
            background_bands.append(
                f"<rect x=\"{x1:.1f}\" y=\"{top}\" width=\"{max(1, x2 - x1):.1f}\" height=\"{inner_h}\" fill=\"#f7f8fa\"/>"
            )
        if indices[-1] < len(data) - 1:
            chrom_boundaries.append(
                f"<line x1=\"{x_at(indices[-1]):.1f}\" y1=\"{top}\" x2=\"{x_at(indices[-1]):.1f}\" y2=\"{height - bottom}\" stroke=\"#eceff3\" stroke-width=\"1\"/>"
            )
        mid = (indices[0] + indices[-1]) / 2
        chrom_labels.append(
            f"<text x=\"{x_at(mid):.1f}\" y=\"{height - 20}\" text-anchor=\"middle\" font-size=\"9\" fill=\"#444\">{escape_text(chrom.replace('chr', ''))}</text>"
        )
    reference_lines = []
    for value, label, klass, color, dash in [
        (0.0, "2n", "neutral-line", "#5b6470", ""),
        (-1.0, "1n", "one-n-line", COLOR_LOSS, "1 4"),
        (math.log2(1.5), "3n", "three-n-line", COLOR_GAIN, "1 4"),
    ]:
        y = y_at(value)
        dash_attr = f" stroke-dasharray=\"{dash}\" stroke-linecap=\"round\"" if dash else ""
        reference_lines.append(
            f"<line class=\"reference-line {klass}\" x1=\"{left}\" y1=\"{y:.1f}\" x2=\"{width - right}\" y2=\"{y:.1f}\" stroke=\"{color}\" stroke-width=\"1\"{dash_attr}/>"
            f"<text x=\"20\" y=\"{y + 4:.1f}\" font-size=\"10\" fill=\"{color}\">{label}</text>"
        )
    y_labels = []
    for value, label in [(PLOT_Y_MIN, "-1.25"), (-1.0, "-1.0"), (0.0, "0"), (math.log2(1.5), "0.58"), (PLOT_Y_MAX, "1.0")]:
        y = y_at(value)
        y_labels.append(
            f"<text x=\"{left - 8}\" y=\"{y + 3:.1f}\" text-anchor=\"end\" font-size=\"9\" fill=\"#59636e\">{label}</text>"
        )
    mark_width = max(2.2, min(9.0, inner_w / max(len(data), 1) * 0.65))
    bin_marks = []
    clipped_marks = []
    for idx, row in enumerate(data):
        value = log2_value_for_plot(row)
        if value is None:
            continue
        clipped = None
        if value > PLOT_Y_MAX:
            clipped = "high"
        elif value < PLOT_Y_MIN:
            clipped = "low"
        y = y_at(value)
        x = x_at(idx)
        color = call_color(row)
        klass = call_class(row)
        opacity = "0.45" if klass == "filtered" else "0.78"
        bin_marks.append(
            f"<line class=\"bin-mark bin-{klass}\" x1=\"{x - mark_width / 2:.1f}\" y1=\"{y:.1f}\" x2=\"{x + mark_width / 2:.1f}\" y2=\"{y:.1f}\" stroke=\"{color}\" stroke-width=\"1.5\" stroke-linecap=\"round\" opacity=\"{opacity}\"/>"
        )
        if clipped == "high":
            clipped_marks.append(
                f"<path class=\"clipped-high\" d=\"M {x - 3:.1f} {top + 5:.1f} L {x + 3:.1f} {top + 5:.1f} L {x:.1f} {top:.1f} Z\" fill=\"{color}\" opacity=\"0.9\"/>"
            )
        elif clipped == "low":
            clipped_marks.append(
                f"<path class=\"clipped-low\" d=\"M {x - 3:.1f} {height - bottom - 5:.1f} L {x + 3:.1f} {height - bottom - 5:.1f} L {x:.1f} {height - bottom:.1f} Z\" fill=\"{color}\" opacity=\"0.9\"/>"
            )
    segment_lines = []
    data_with_index = list(enumerate(data))
    for segment in segment_rows:
        if segment.get("sample_id") != sample_id or segment.get("bin_size") != bin_size:
            continue
        value = segment_log2_for_plot(segment)
        if value is None:
            continue
        chrom = segment.get("chrom")
        start = parse_number(segment.get("start"))
        end = parse_number(segment.get("end"))
        if start is None or end is None:
            continue
        indices = [
            idx
            for idx, row in data_with_index
            if row.get("chrom") == chrom
            and (parse_number(row.get("start")) or 0) < end
            and (parse_number(row.get("end")) or 0) > start
        ]
        if not indices:
            continue
        x1 = x_at(min(indices)) - mark_width / 2
        x2 = x_at(max(indices)) + mark_width / 2
        y = y_at(value)
        direction = segment.get("direction") or call_direction(segment.get("call_type"))
        color = COLOR_GAIN if direction == "gain" else COLOR_LOSS if direction == "loss" else "#111"
        segment_lines.append(
            f"<line class=\"segment-line segment-{escape_text(direction)}\" x1=\"{x1:.1f}\" y1=\"{y:.1f}\" x2=\"{x2:.1f}\" y2=\"{y:.1f}\" stroke=\"#ffffff\" stroke-width=\"5\" stroke-linecap=\"round\" opacity=\"0.95\"/>"
        )
        segment_lines.append(
            f"<line class=\"segment-line segment-{escape_text(direction)}\" x1=\"{x1:.1f}\" y1=\"{y:.1f}\" x2=\"{x2:.1f}\" y2=\"{y:.1f}\" stroke=\"{color}\" stroke-width=\"2.4\" stroke-linecap=\"round\"/>"
        )
    svg = (
        f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{width}\" height=\"{height}\" viewBox=\"0 0 {width} {height}\">\n"
        "<rect width=\"100%\" height=\"100%\" fill=\"white\"/>\n"
        f"<text x=\"{left}\" y=\"20\" font-size=\"14\" font-family=\"Arial\" fill=\"#222\">{escape_text(sample_id)} {escape_text(bin_size)} genome-wide log2 CN profile</text>\n"
        f"<text x=\"{left}\" y=\"{height - 6}\" font-size=\"10\" font-family=\"Arial\" fill=\"#59636e\">chromosome</text>\n"
        f"<text x=\"18\" y=\"{top - 10}\" font-size=\"10\" font-family=\"Arial\" fill=\"#59636e\">log2</text>\n"
        + "\n".join(background_bands)
        + "\n".join(reference_lines)
        + "\n"
        + "\n".join(chrom_boundaries)
        + "\n"
        + "\n".join(bin_marks)
        + "\n"
        + "\n".join(segment_lines)
        + "\n"
        + "\n".join(clipped_marks)
        + "\n"
        f"<line x1=\"{left}\" y1=\"{top}\" x2=\"{left}\" y2=\"{height - bottom}\" stroke=\"#555\" stroke-width=\"1\"/>\n"
        f"<line x1=\"{left}\" y1=\"{height - bottom}\" x2=\"{width - right}\" y2=\"{height - bottom}\" stroke=\"#555\" stroke-width=\"1\"/>\n"
        + "\n".join(y_labels)
        + "\n"
        + "\n".join(chrom_labels)
        + "\n</svg>\n"
    )
    output_path.write_text(svg, encoding="utf-8")


def write_plots(plots_dir, sample_ids, bin_sizes, profile_rows, segment_rows):
    for sample_id in sample_ids:
        for bin_size in bin_sizes:
            render_svg_plot(
                sample_id,
                bin_size,
                profile_rows,
                segment_rows,
                Path(plots_dir) / f"{sample_id}.{bin_size}.genome_wide_cn.svg",
            )


def write_simple_svg(path: Path, title, body, width=1100, height=420):
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = (
        f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{width}\" height=\"{height}\" viewBox=\"0 0 {width} {height}\">\n"
        "<rect width=\"100%\" height=\"100%\" fill=\"white\"/>\n"
        f"<text x=\"28\" y=\"28\" font-family=\"Arial\" font-size=\"16\" fill=\"#1f2933\">{escape_text(title)}</text>\n"
        f"{body}\n</svg>\n"
    )
    path.write_text(svg, encoding="utf-8")


def metric_bar(x, y, width, value, max_value, color, label, klass="metric-bar"):
    value = 0 if value is None else max(0, value)
    max_value = max(max_value or 1, value, 1e-9)
    filled = width * value / max_value
    return (
        f"<rect x=\"{x}\" y=\"{y}\" width=\"{width}\" height=\"9\" rx=\"1.5\" fill=\"#edf1f5\"/>"
        f"<rect class=\"{klass}\" x=\"{x}\" y=\"{y}\" width=\"{filled:.1f}\" height=\"9\" rx=\"1.5\" fill=\"{color}\"/>"
        f"<text x=\"{x + width + 6}\" y=\"{y + 8}\" font-size=\"9\" fill=\"#374151\">{escape_text(label)}</text>"
    )


def render_qc_overview(qc_plots_dir, sample_ids, comparison_by_sample):
    row_h = 34
    width = 1120
    height = 92 + row_h * len(sample_ids)
    left = 88
    panels = [
        ("Primary mapping", "primary_mapping_rate", 1.0, 170),
        ("Mapped-base conversion", "mapped_bases_per_fastq_base", 1.0, 410),
        ("Autosome depth", "estimated_autosome_depth", 0.5, 680),
    ]
    parts = [
        f"<text x=\"{left}\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">sample</text>",
        f"<text x=\"930\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">CNV-ready status</text>",
    ]
    for title, _, _, x in panels:
        parts.append(f"<text x=\"{x}\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">{escape_text(title)}</text>")
    for idx, sample_id in enumerate(sample_ids):
        row = comparison_by_sample.get(sample_id, {})
        y = 78 + idx * row_h
        status = row.get("cnv_ready_status", row.get("qc_status", NA))
        color = status_color(status)
        parts.append(f"<text x=\"{left}\" y=\"{y + 9}\" font-size=\"11\" fill=\"#222\">{escape_text(sample_id)}</text>")
        for _, field, max_value, x in panels:
            value = first_number(row, [field])
            label = fmt(value, 3) if value is not None else NA
            parts.append(metric_bar(x, y, 150, value, max_value, color, label))
        parts.append(
            f"<circle class=\"qc-status\" cx=\"920\" cy=\"{y + 5}\" r=\"5\" fill=\"{color}\"/>"
            f"<text x=\"934\" y=\"{y + 9}\" font-size=\"11\" fill=\"#222\">{escape_text(status)}</text>"
        )
    write_simple_svg(Path(qc_plots_dir) / "barcode_library_qc_overview.svg", "Barcode library QC overview", "\n".join(parts), width, height)


def render_mapping_loss(qc_plots_dir, sample_ids, sample_bam_by_sample):
    row_h = 32
    width = 980
    height = 104 + row_h * len(sample_ids)
    left = 86
    bar_x = 160
    bar_w = 560
    colors = {"unmapped": "#7aa6c2", "secondary": "#f2a65a", "supplementary": "#8d99ae"}
    parts = [
        f"<text x=\"{left}\" y=\"58\" font-size=\"11\" fill=\"#5f6b7a\">sample</text>",
        f"<text x=\"{bar_x}\" y=\"58\" font-size=\"11\" fill=\"#5f6b7a\">mapping loss composition</text>",
    ]
    legend_x = bar_x
    for name, color in colors.items():
        parts.append(f"<rect x=\"{legend_x}\" y=\"76\" width=\"10\" height=\"10\" fill=\"{color}\"/>")
        parts.append(f"<text x=\"{legend_x + 14}\" y=\"85\" font-size=\"10\" fill=\"#374151\">{name}</text>")
        legend_x += 112
    max_sum = 0.2
    values_by_sample = {}
    for sample_id in sample_ids:
        row = sample_bam_by_sample.get(sample_id, {})
        values = {
            "unmapped": first_number(row, ["unmapped_rate"]),
            "secondary": first_number(row, ["secondary_rate"]),
            "supplementary": first_number(row, ["supplementary_rate"]),
        }
        total = sum(value or 0 for value in values.values())
        max_sum = max(max_sum, total)
        values_by_sample[sample_id] = values
    for idx, sample_id in enumerate(sample_ids):
        y = 102 + idx * row_h
        parts.append(f"<text x=\"{left}\" y=\"{y + 11}\" font-size=\"11\" fill=\"#222\">{escape_text(sample_id)}</text>")
        x = bar_x
        total = sum(value or 0 for value in values_by_sample[sample_id].values())
        for name, value in values_by_sample[sample_id].items():
            width_value = bar_w * ((value or 0) / max_sum)
            parts.append(f"<rect x=\"{x:.1f}\" y=\"{y}\" width=\"{width_value:.1f}\" height=\"14\" fill=\"{colors[name]}\"/>")
            x += width_value
        parts.append(f"<text x=\"{bar_x + bar_w + 10}\" y=\"{y + 11}\" font-size=\"10\" fill=\"#374151\">total {fmt(total, 3)}</text>")
    write_simple_svg(Path(qc_plots_dir) / "mapping_loss_composition.svg", "Mapping loss composition", "\n".join(parts), width, height)


def render_uniformity(qc_plots_dir, sample_ids, uniformity_rows):
    rows = [row for row in uniformity_rows if row.get("sample_id") in sample_ids]
    bin_sizes = sorted({row.get("bin_size") for row in rows if row.get("bin_size")}, key=lambda value: parse_number(str(value).replace("kb", "")) or 0)
    if not bin_sizes:
        write_simple_svg(Path(qc_plots_dir) / "bin_uniformity_by_size.svg", "Bin uniformity by size", "<text x=\"28\" y=\"70\">No bin uniformity data</text>", 900, 180)
        return
    row_h = 34
    col_w = 150
    width = 140 + col_w * len(bin_sizes) + 160
    height = 104 + row_h * len(sample_ids)
    parts = [
        "<text x=\"28\" y=\"58\" font-size=\"11\" fill=\"#5f6b7a\">zero-bin rate and MAD ratio</text>",
    ]
    left = 96
    for col_idx, bin_size in enumerate(bin_sizes):
        x = left + col_idx * col_w
        parts.append(f"<text x=\"{x}\" y=\"82\" font-size=\"10\" fill=\"#374151\">{escape_text(bin_size)}</text>")
    lookup = {(row.get("sample_id"), row.get("bin_size")): row for row in rows}
    for idx, sample_id in enumerate(sample_ids):
        y = 104 + idx * row_h
        parts.append(f"<text x=\"28\" y=\"{y + 10}\" font-size=\"11\" fill=\"#222\">{escape_text(sample_id)}</text>")
        for col_idx, bin_size in enumerate(bin_sizes):
            row = lookup.get((sample_id, bin_size), {})
            x = left + col_idx * col_w
            zero = first_number(row, ["zero_bin_rate"])
            mad = first_number(row, ["bin_depth_mad_ratio"])
            parts.append(metric_bar(x, y - 2, 54, zero, 0.08, "#8d99ae", f"zero {fmt(zero, 3)}", "zero-bin-rate"))
            parts.append(metric_bar(x, y + 13, 54, mad, 0.5, "#d9822b", f"MAD ratio {fmt(mad, 3)}", "mad-ratio"))
    write_simple_svg(Path(qc_plots_dir) / "bin_uniformity_by_size.svg", "Bin uniformity by size", "\n".join(parts), width, height)


def render_sex_ratio(qc_plots_dir, sample_ids, sex_rows):
    lookup = by_sample(sex_rows)
    row_h = 34
    width = 980
    height = 84 + row_h * len(sample_ids)
    left = 90
    parts = [
        f"<text x=\"{left}\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">sample</text>",
        "<text x=\"170\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">chrX/autosome</text>",
        "<text x=\"410\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">chrY/autosome</text>",
        "<text x=\"650\" y=\"56\" font-size=\"11\" fill=\"#5f6b7a\">expected / inferred sex</text>",
    ]
    for idx, sample_id in enumerate(sample_ids):
        row = lookup.get(sample_id, {})
        y = 78 + idx * row_h
        color = status_color(row.get("sex_review_status"))
        x_ratio = first_number(row, ["chrX_auto_ratio"])
        y_ratio = first_number(row, ["chrY_auto_ratio"])
        parts.append(f"<text x=\"{left}\" y=\"{y + 9}\" font-size=\"11\" fill=\"#222\">{escape_text(sample_id)}</text>")
        parts.append(metric_bar(170, y, 150, x_ratio, 1.2, COLOR_LOSS, fmt(x_ratio, 3), "chrX-ratio"))
        parts.append(metric_bar(410, y, 150, y_ratio, 1.2, COLOR_GAIN, fmt(y_ratio, 3), "chrY-ratio"))
        parts.append(
            f"<circle cx=\"642\" cy=\"{y + 5}\" r=\"5\" fill=\"{color}\"/>"
            f"<text x=\"654\" y=\"{y + 9}\" font-size=\"11\" fill=\"#222\">{escape_text(row.get('expected_sex', NA))} / {escape_text(row.get('inferred_sex', NA))}</text>"
        )
    write_simple_svg(Path(qc_plots_dir) / "sex_chromosome_ratio.svg", "Sex chromosome ratio review", "\n".join(parts), width, height)


def render_component_yield(qc_plots_dir, sample_ids, component_rows):
    grouped = defaultdict(lambda: defaultdict(float))
    for row in component_rows:
        sample_id = row.get("sample_id")
        if sample_id not in sample_ids:
            continue
        read_class = (row.get("read_class") or "unknown").lower()
        bases = first_number(row, ["fastq_total_bases", "total_bases", "bases"])
        grouped[sample_id][read_class] += bases or 0
    row_h = 34
    width = 980
    height = 104 + row_h * len(sample_ids)
    left = 86
    bar_x = 160
    bar_w = 560
    colors = {"pass": COLOR_PASS, "fail": COLOR_FAIL, "unknown": "#8d99ae"}
    max_total = max([sum(values.values()) for values in grouped.values()] + [1])
    parts = [
        f"<text x=\"{left}\" y=\"58\" font-size=\"11\" fill=\"#5f6b7a\">sample</text>",
        f"<text x=\"{bar_x}\" y=\"58\" font-size=\"11\" fill=\"#5f6b7a\">component FASTQ yield</text>",
    ]
    legend_x = bar_x
    for name in ["pass", "fail"]:
        parts.append(f"<rect x=\"{legend_x}\" y=\"76\" width=\"10\" height=\"10\" fill=\"{colors[name]}\"/>")
        parts.append(f"<text x=\"{legend_x + 14}\" y=\"85\" font-size=\"10\" fill=\"#374151\">{name}</text>")
        legend_x += 80
    for idx, sample_id in enumerate(sample_ids):
        y = 102 + idx * row_h
        values = grouped.get(sample_id, {})
        x = bar_x
        total = sum(values.values())
        parts.append(f"<text x=\"{left}\" y=\"{y + 11}\" font-size=\"11\" fill=\"#222\">{escape_text(sample_id)}</text>")
        for name in ["pass", "fail", "unknown"]:
            value = values.get(name, 0)
            width_value = bar_w * value / max_total if max_total else 0
            if width_value > 0:
                parts.append(f"<rect x=\"{x:.1f}\" y=\"{y}\" width=\"{width_value:.1f}\" height=\"14\" fill=\"{colors.get(name, '#8d99ae')}\"/>")
                x += width_value
        parts.append(f"<text x=\"{bar_x + bar_w + 10}\" y=\"{y + 11}\" font-size=\"10\" fill=\"#374151\">{fmt(total / 1_000_000, 2)} Mb</text>")
    write_simple_svg(Path(qc_plots_dir) / "barcode_component_yield.svg", "Barcode component FASTQ yield", "\n".join(parts), width, height)


def write_qc_plots(qc_plots_dir, sample_ids, comparison_by_sample, sample_bam_by_sample, uniformity_rows, component_rows, sex_rows):
    render_qc_overview(qc_plots_dir, sample_ids, comparison_by_sample)
    render_mapping_loss(qc_plots_dir, sample_ids, sample_bam_by_sample)
    render_uniformity(qc_plots_dir, sample_ids, uniformity_rows)
    render_sex_ratio(qc_plots_dir, sample_ids, sex_rows)
    render_component_yield(qc_plots_dir, sample_ids, component_rows)


def aggregate(
    input_tables_dir,
    output_dir,
    sample_manifest_path,
    expected_categories_path,
    bin_sizes,
    preferred_bin_size="1000kb",
    plots_dir=None,
    qc_plots_dir=None,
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
    uniformity_rows = read_optional_tsv(input_tables_dir / "bin_uniformity_summary.tsv")
    component_rows = read_optional_tsv(input_tables_dir / "barcode_component_fastq_qc.tsv")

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
    write_plots(plots_dir or (output_dir / "plots"), sample_ids, bin_sizes, profile_rows, segment_rows)
    if qc_plots_dir:
        write_qc_plots(
            qc_plots_dir,
            sample_ids,
            comparison_by_sample,
            sample_bam_by_sample,
            uniformity_rows,
            component_rows,
            sex_rows,
        )


def main():
    parser = argparse.ArgumentParser(description="Aggregate barcode-level CNV review outputs.")
    parser.add_argument("--input-tables-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--sample-manifest", required=True)
    parser.add_argument("--expected-categories", required=True)
    parser.add_argument("--bin-sizes", required=True, nargs="+")
    parser.add_argument("--preferred-bin-size", default="1000kb")
    parser.add_argument("--plots-dir", default="")
    parser.add_argument("--qc-plots-dir", default="")
    args = parser.parse_args()
    aggregate(
        input_tables_dir=args.input_tables_dir,
        output_dir=args.output_dir,
        sample_manifest_path=args.sample_manifest,
        expected_categories_path=args.expected_categories,
        bin_sizes=args.bin_sizes,
        preferred_bin_size=args.preferred_bin_size,
        plots_dir=args.plots_dir or None,
        qc_plots_dir=args.qc_plots_dir or None,
    )


if __name__ == "__main__":
    main()
