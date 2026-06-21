import csv
import gzip
import importlib.util
import unittest
from pathlib import Path


def load_aggregator(repo_root: Path):
    script = repo_root / "workflow" / "scripts" / "aggregate_bam_qc.py"
    spec = importlib.util.spec_from_file_location("aggregate_bam_qc", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_gzip(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        handle.write(text)


def read_tsv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


class AggregateBamQcTest(unittest.TestCase):
    def test_aggregate_fixture_outputs_qc_tables(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            manifest = tmp_path / "manifest.tsv"
            fake_bam = tmp_path / "data" / "sampleA.bam"
            fake_bai = tmp_path / "data" / "sampleA.bam.bai"
            write_text(fake_bam, "")
            write_text(fake_bai, "")
            write_text(
                manifest,
                "sample_id\tfragment_class\tbam\tbai\treference_fasta\treference_fai\n"
                f"sampleA\t500bp\t{fake_bam}\t{fake_bai}\t/ref.fa\t/ref.fa.fai\n",
            )

            canonical = tmp_path / "canonical_chroms.tsv"
            write_text(
                canonical,
                "chrom\tlength\trole\n"
                "chr1\t1000\tautosome\n"
                "chr2\t1000\tautosome\n"
                "chrX\t1000\tsex_x\n"
                "chrY\t1000\tsex_y\n",
            )

            stats = tmp_path / "raw" / "sampleA" / "samtools.stats.txt"
            write_text(
                stats,
                "\n".join(
                    [
                        "SN\traw total sequences:\t100",
                        "SN\treads mapped:\t95",
                        "SN\treads unmapped:\t5",
                        "SN\treads duplicated:\t2",
                        "SN\tbases mapped (cigar):\t4000",
                        "SN\taverage length:\t40",
                        "SN\tmaximum length:\t100",
                        "SN\taverage quality:\t12.5",
                        "FFQ\t0\t10\t20",
                        "FFQ\t10\t20\t30",
                        "FFQ\t20\t30\t40",
                        "",
                    ]
                ),
            )

            flagstat = tmp_path / "raw" / "sampleA" / "samtools.flagstat.txt"
            write_text(
                flagstat,
                "\n".join(
                    [
                        "100 + 0 in total (QC-passed reads + QC-failed reads)",
                        "95 + 0 mapped (95.00% : N/A)",
                        "2 + 0 duplicates",
                        "1 + 0 secondary",
                        "4 + 0 supplementary",
                        "",
                    ]
                ),
            )

            idxstats = tmp_path / "raw" / "sampleA" / "samtools.idxstats.txt"
            write_text(
                idxstats,
                "chr1\t1000\t50\t0\nchr2\t1000\t45\t0\nchrX\t1000\t25\t0\nchrY\t1000\t2\t0\n",
            )

            qcheck = tmp_path / "raw" / "sampleA" / "quickcheck.ok"
            write_text(qcheck, "OK\n")

            chrom_summary = tmp_path / "raw" / "sampleA" / "chrom.mosdepth.summary.txt"
            write_text(
                chrom_summary,
                "chrom\tlength\tbases\tmean\tmin\tmax\n"
                "chr1\t1000\t1000\t1.0\t0\t3\n"
                "chr2\t1000\t900\t0.9\t0\t3\n"
                "chrX\t1000\t500\t0.5\t0\t2\n"
                "chrY\t1000\t100\t0.1\t0\t1\n"
                "total\t4000\t2500\t0.625\t0\t3\n",
            )

            bed_1000 = tmp_path / "raw" / "sampleA" / "1000kb.regions.bed.gz"
            write_gzip(
                bed_1000,
                "chr1\t0\t500\t1.0\n"
                "chr1\t500\t1000\t1.2\n"
                "chr2\t0\t500\t0.8\n"
                "chr2\t500\t1000\t0.9\n"
                "chrX\t0\t500\t0.5\n"
                "chrY\t0\t500\t0.1\n",
            )
            excluded = tmp_path / "excluded.1000kb.txt"
            write_text(
                excluded,
                "chr2\t500\t1000\tchr2\t500\t1000\tgap\t500\n",
            )
            gc_table = tmp_path / "gc.1000kb.txt"
            write_text(
                gc_table,
                "#1_usercol\t2_usercol\t3_usercol\t4_pct_at\t5_pct_gc\t6_num_A\t7_num_C\t8_num_G\t9_num_T\t10_num_N\t11_num_oth\t12_seq_len\n"
                "chr1\t0\t500\t0.5\t0.5\t125\t125\t125\t125\t0\t0\t500\n"
                "chr1\t500\t1000\t0.5\t0.5\t125\t125\t125\t125\t0\t0\t500\n"
                "chr2\t0\t500\t0.5\t0.5\t125\t125\t125\t125\t0\t0\t500\n"
                "chr2\t500\t1000\t0.5\t0.5\t125\t125\t125\t125\t0\t0\t500\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                manifest_path=manifest,
                raw_dir=tmp_path / "raw",
                output_dir=out_dir,
                canonical_chroms_path=canonical,
                bin_sizes=["1000kb"],
                excluded_overlap_paths={"1000kb": excluded},
                gc_table_paths={"1000kb": gc_table},
            )

            sample_rows = read_tsv(out_dir / "sample_bam_qc.tsv")
            self.assertEqual(len(sample_rows), 1)
            sample = sample_rows[0]
            self.assertEqual(sample["sample_id"], "sampleA")
            self.assertEqual(sample["fragment_class"], "500bp")
            self.assertEqual(sample["bam_quickcheck_pass"], "true")
            self.assertAlmostEqual(float(sample["primary_mapping_rate"]), 0.95)
            self.assertAlmostEqual(float(sample["duplicate_flag_rate"]), 0.02)
            self.assertEqual(sample["sample_qc_status"], "PASS")

            chrom_rows = read_tsv(out_dir / "chromosome_coverage.tsv")
            self.assertEqual({row["chrom"] for row in chrom_rows}, {"chr1", "chr2", "chrX", "chrY"})
            chr1 = next(row for row in chrom_rows if row["chrom"] == "chr1")
            self.assertAlmostEqual(float(chr1["chr_fold_vs_autosome_median"]), 1.0 / 0.95, places=6)

            uniformity_rows = read_tsv(out_dir / "bin_uniformity_summary.tsv")
            self.assertEqual(len(uniformity_rows), 1)
            uniformity = uniformity_rows[0]
            self.assertEqual(uniformity["bin_size"], "1000kb")
            self.assertEqual(uniformity["n_bins"], "3")
            self.assertEqual(uniformity["usable_bins"], "3")
            self.assertEqual(float(uniformity["zero_bin_rate"]), 0.0)

            decisions = read_tsv(out_dir / "qc_decisions.tsv")
            self.assertGreaterEqual(
                {row["metric_id"] for row in decisions},
                {
                    "bam_quickcheck_pass",
                    "bam_index_present",
                    "primary_mapping_rate",
                    "estimated_autosome_depth",
                    "zero_bin_rate",
                },
            )


if __name__ == "__main__":
    unittest.main()
