#!/usr/bin/env python3
"""Write the FASTQ file list for one minimap2 QC sample."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


FASTQ_SUFFIXES = (".fastq", ".fq", ".fastq.gz", ".fq.gz")


def read_manifest(path: Path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return {row["sample_id"]: row for row in csv.DictReader(handle, delimiter="\t")}


def is_fastq(path: str):
    lower = path.lower()
    return lower.endswith(FASTQ_SUFFIXES)


def primary_fastq_path(path: str):
    name = Path(path).name
    lower = name.lower()
    if lower.endswith(".gz"):
        lower = lower[:-3]
    for suffix in (".fastq", ".fq"):
        if lower.endswith(suffix):
            stem = lower[: -len(suffix)]
            break
    else:
        return False
    if stem == "none" or stem == "none_fail":
        return False
    if stem.endswith("_fail"):
        return False
    return True


def split_fastq_paths(value: str):
    return [item.strip() for item in value.split(";") if item.strip()]


def discover_fastq_dir(path: str):
    fastq_dir = Path(path)
    return sorted(
        str(child)
        for child in fastq_dir.iterdir()
        if child.is_file() and is_fastq(child.name) and primary_fastq_path(child.name)
    )


def sample_fastq_paths(sample_row):
    explicit_paths = split_fastq_paths(sample_row.get("fastq_paths", ""))
    if explicit_paths:
        return [path for path in explicit_paths if is_fastq(path) and primary_fastq_path(path)]
    fastq_dir = sample_row.get("fastq_dir", "").strip()
    if not fastq_dir:
        raise ValueError("sample has neither fastq_paths nor fastq_dir")
    return discover_fastq_dir(fastq_dir)


def write_fastq_file_list(manifest_path, sample_id, output_path):
    manifest = read_manifest(Path(manifest_path))
    if sample_id not in manifest:
        raise KeyError(f"sample not found in manifest: {sample_id}")
    paths = sample_fastq_paths(manifest[sample_id])
    if not paths:
        raise ValueError(f"no primary FASTQ files found for sample: {sample_id}")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(paths) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--sample-id", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    write_fastq_file_list(args.manifest, args.sample_id, args.output)


if __name__ == "__main__":
    main()
