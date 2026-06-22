import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


def load_aggregator(repo_root: Path):
    script = repo_root / "workflow" / "scripts" / "aggregate_cnv_review.py"
    spec = importlib.util.spec_from_file_location("aggregate_cnv_review", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def read_tsv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


class AggregateCnvReviewTest(unittest.TestCase):
    def test_bin_copy_number_and_segments_are_autosome_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            input_tables = tmp_path / "input" / "tables"
            write_text(
                input_tables / "bin_coverage.tsv",
                "sample_id\tfragment_class\tbin_size\tchrom\tstart\tend\tgc\texcluded_frac\traw_depth\tnormalized_depth\tusable\tbin_flags\n"
                "BC89\tbarcode_combined\t1000kb\tchr1\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC89\tbarcode_combined\t1000kb\tchr1\t1000\t2000\t0.4\t0\t11\t1.1\ttrue\t\n"
                "BC89\tbarcode_combined\t1000kb\tchr1\t2000\t3000\t0.4\t0\t18\t1.8\ttrue\t\n"
                "BC89\tbarcode_combined\t1000kb\tchr1\t3000\t4000\t0.4\t0\t19\t1.9\ttrue\t\n"
                "BC89\tbarcode_combined\t1000kb\tchr1\t4000\t5000\t0.4\t0\t20\t2.0\ttrue\t\n"
                "BC89\tbarcode_combined\t1000kb\tchrX\t0\t1000\t0.4\t0\t18\t1.8\ttrue\t\n",
            )
            write_text(
                input_tables / "chromosome_coverage.tsv",
                "sample_id\tfragment_class\tchrom\trole\tchrom_length\tchr_mean_depth\tchr_fold_vs_autosome_median\tchr_robust_z\tchrom_status\n"
                "BC89\tbarcode_combined\tchr1\tautosome\t5000\t15.6\t1.0\t0.1\tPASS\n"
                "BC89\tbarcode_combined\tchrX\tsex_x\t1000\t18\t1.2\t3.2\tWARN\n",
            )
            write_text(
                input_tables / "barcode_library_qc_comparison.tsv",
                "sample_id\tfragment_class\tprimary_mapping_rate\tmapped_bases_per_fastq_base\testimated_autosome_depth\tprimary_mapping_status\tqc_status\tcnv_ready_status\treview_reasons\n"
                "BC89\tbarcode_combined\t0.907036\t0.639313\t0.379916\tPASS\tPASS\tCNV-ready\tnone\n",
            )
            write_text(
                input_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tchrX_auto_ratio\tchrY_auto_ratio\n"
                "BC89\tbarcode_combined\t0.092964\t0.2\t0.04\t0.5\t0.02\n",
            )
            samples = tmp_path / "samples.tsv"
            write_text(
                samples,
                "sample_id\texpected_sex\tqc_status\tcnv_ready_status\n"
                "BC89\tmale\tPASS\tCNV-ready\n",
            )
            expected = tmp_path / "expected.tsv"
            write_text(
                expected,
                "sample_id\texpected_category\texpected_locus\texpected_classification\n"
                "BC89\tmetadata_only\tNA\tNA\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                input_tables_dir=input_tables,
                output_dir=out_dir,
                sample_manifest_path=samples,
                expected_categories_path=expected,
                bin_sizes=["1000kb"],
                preferred_bin_size="1000kb",
            )

            profile = read_tsv(out_dir / "bin_cn_profile.tsv")
            chr1_rows = [row for row in profile if row["chrom"] == "chr1"]
            self.assertEqual(chr1_rows[0]["depth_ratio"], "0.952381")
            self.assertEqual(chr1_rows[2]["copy_number"], "3.428571")
            self.assertEqual(chr1_rows[2]["bin_call"], "gain")

            segments = read_tsv(out_dir / "segment_candidates.tsv")
            self.assertEqual(len(segments), 1)
            segment = segments[0]
            self.assertEqual(segment["sample_id"], "BC89")
            self.assertEqual(segment["chrom"], "chr1")
            self.assertEqual(segment["start"], "2000")
            self.assertEqual(segment["end"], "5000")
            self.assertEqual(segment["call_type"], "gain")
            self.assertEqual(segment["bin_count"], "3")
            self.assertEqual(segment["confidence"], "high")

    def test_chromosome_and_sex_reviews_keep_sex_signal_separate(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            input_tables = tmp_path / "input" / "tables"
            write_text(
                input_tables / "bin_coverage.tsv",
                "sample_id\tfragment_class\tbin_size\tchrom\tstart\tend\tgc\texcluded_frac\traw_depth\tnormalized_depth\tusable\tbin_flags\n"
                "BC90\tbarcode_combined\t1000kb\tchr1\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC90\tbarcode_combined\t1000kb\tchr2\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC90\tbarcode_combined\t1000kb\tchrX\t0\t1000\t0.4\t0\t5\t0.5\ttrue\t\n",
            )
            write_text(
                input_tables / "chromosome_coverage.tsv",
                "sample_id\tfragment_class\tchrom\trole\tchrom_length\tchr_mean_depth\tchr_fold_vs_autosome_median\tchr_robust_z\tchrom_status\n"
                "BC90\tbarcode_combined\tchr1\tautosome\t1000\t10\t1.0\t0\tPASS\n"
                "BC90\tbarcode_combined\tchr2\tautosome\t1000\t10\t1.0\t0\tPASS\n"
                "BC90\tbarcode_combined\tchrX\tsex_x\t1000\t5\t0.5\t-3.5\tWARN\n",
            )
            write_text(
                input_tables / "barcode_library_qc_comparison.tsv",
                "sample_id\tfragment_class\tprimary_mapping_rate\tmapped_bases_per_fastq_base\testimated_autosome_depth\tprimary_mapping_status\tqc_status\tcnv_ready_status\treview_reasons\n"
                "BC90\tbarcode_combined\t0.886144\t0.62\t0.386679\tWARN\tWARN\tneeds review\tprimary_mapping\n",
            )
            write_text(
                input_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tchrX_auto_ratio\tchrY_auto_ratio\n"
                "BC90\tbarcode_combined\t0.113856\t0.2\t0.04\t0.5\t0.0\n",
            )
            samples = tmp_path / "samples.tsv"
            write_text(
                samples,
                "sample_id\texpected_sex\tqc_status\tcnv_ready_status\n"
                "BC90\tfemale\tWARN\tneeds review\n",
            )
            expected = tmp_path / "expected.tsv"
            write_text(
                expected,
                "sample_id\texpected_category\texpected_locus\texpected_classification\n"
                "BC90\tmetadata_only\tNA\tNA\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                input_tables_dir=input_tables,
                output_dir=out_dir,
                sample_manifest_path=samples,
                expected_categories_path=expected,
                bin_sizes=["1000kb"],
                preferred_bin_size="1000kb",
            )

            chrom_rows = read_tsv(out_dir / "chromosome_signal_summary.tsv")
            chr_x = next(row for row in chrom_rows if row["chrom"] == "chrX")
            self.assertEqual(chr_x["signal_level"], "flag")
            self.assertEqual(chr_x["signal_scope"], "sex_chromosome_review")

            sex_rows = read_tsv(out_dir / "sex_chromosome_review.tsv")
            self.assertEqual(sex_rows[0]["expected_sex"], "female")
            self.assertEqual(sex_rows[0]["inferred_sex"], "female")
            self.assertEqual(sex_rows[0]["sex_review_status"], "PASS")

            segments = read_tsv(out_dir / "segment_candidates.tsv")
            self.assertEqual(segments, [])

    def test_expected_category_comparison_is_deidentified(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            input_tables = tmp_path / "input" / "tables"
            write_text(
                input_tables / "bin_coverage.tsv",
                "sample_id\tfragment_class\tbin_size\tchrom\tstart\tend\tgc\texcluded_frac\traw_depth\tnormalized_depth\tusable\tbin_flags\n"
                "BC93\tbarcode_combined\t1000kb\tchr15\t0\t1000\t0.4\t0\t4\t0.4\ttrue\t\n"
                "BC93\tbarcode_combined\t1000kb\tchr15\t1000\t2000\t0.4\t0\t4\t0.4\ttrue\t\n"
                "BC93\tbarcode_combined\t1000kb\tchr1\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC93\tbarcode_combined\t1000kb\tchr2\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n",
            )
            write_text(
                input_tables / "chromosome_coverage.tsv",
                "sample_id\tfragment_class\tchrom\trole\tchrom_length\tchr_mean_depth\tchr_fold_vs_autosome_median\tchr_robust_z\tchrom_status\n"
                "BC93\tbarcode_combined\tchr15\tautosome\t2000\t4\t0.4\t-4.2\tWARN\n"
                "BC93\tbarcode_combined\tchr1\tautosome\t1000\t10\t1.0\t0\tPASS\n"
                "BC93\tbarcode_combined\tchr2\tautosome\t1000\t10\t1.0\t0\tPASS\n",
            )
            write_text(
                input_tables / "barcode_library_qc_comparison.tsv",
                "sample_id\tfragment_class\tprimary_mapping_rate\tmapped_bases_per_fastq_base\testimated_autosome_depth\tprimary_mapping_status\tqc_status\tcnv_ready_status\treview_reasons\n"
                "BC93\tbarcode_combined\t0.904639\t0.64\t0.365586\tPASS\tPASS\tCNV-ready\tnone\n",
            )
            write_text(
                input_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tchrX_auto_ratio\tchrY_auto_ratio\n"
                "BC93\tbarcode_combined\t0.095361\t0.2\t0.04\t1\t0.02\n",
            )
            samples = tmp_path / "samples.tsv"
            write_text(
                samples,
                "sample_id\texpected_sex\tqc_status\tcnv_ready_status\n"
                "BC93\tunknown\tPASS\tCNV-ready\n",
            )
            expected = tmp_path / "expected.tsv"
            write_text(
                expected,
                "sample_id\texpected_category\texpected_locus\texpected_classification\n"
                "BC93\tpathogenic_deletion\tchr15\tpathogenic\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                input_tables_dir=input_tables,
                output_dir=out_dir,
                sample_manifest_path=samples,
                expected_categories_path=expected,
                bin_sizes=["1000kb"],
                preferred_bin_size="1000kb",
            )

            comparison = read_tsv(out_dir / "report_category_comparison.tsv")
            self.assertEqual(len(comparison), 1)
            row = comparison[0]
            self.assertEqual(row["sample_id"], "BC93")
            self.assertEqual(row["expected_category"], "pathogenic_deletion")
            self.assertEqual(row["observed_signal"], "loss")
            self.assertEqual(row["category_match_status"], "consistent")
            self.assertNotIn("name", row)
            self.assertNotIn("patient", row)
            self.assertNotIn("report_text", row)

    def test_zero_depth_segment_keeps_log2_ratio_na(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            input_tables = tmp_path / "input" / "tables"
            write_text(
                input_tables / "bin_coverage.tsv",
                "sample_id\tfragment_class\tbin_size\tchrom\tstart\tend\tgc\texcluded_frac\traw_depth\tnormalized_depth\tusable\tbin_flags\n"
                "BC96\tbarcode_combined\t1000kb\tchr1\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC96\tbarcode_combined\t1000kb\tchr1\t1000\t2000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC96\tbarcode_combined\t1000kb\tchr2\t0\t1000\t0.4\t0\t0\t0\ttrue\t\n"
                "BC96\tbarcode_combined\t1000kb\tchr2\t1000\t2000\t0.4\t0\t0\t0\ttrue\t\n"
                "BC96\tbarcode_combined\t1000kb\tchr2\t2000\t3000\t0.4\t0\t0\t0\ttrue\t\n",
            )
            write_text(
                input_tables / "chromosome_coverage.tsv",
                "sample_id\tfragment_class\tchrom\trole\tchrom_length\tchr_mean_depth\tchr_fold_vs_autosome_median\tchr_robust_z\tchrom_status\n"
                "BC96\tbarcode_combined\tchr1\tautosome\t2000\t10\t1.0\t0\tPASS\n"
                "BC96\tbarcode_combined\tchr2\tautosome\t3000\t0\t0\t-4.5\tWARN\n",
            )
            write_text(
                input_tables / "barcode_library_qc_comparison.tsv",
                "sample_id\tfragment_class\tprimary_mapping_rate\tmapped_bases_per_fastq_base\testimated_autosome_depth\tprimary_mapping_status\tqc_status\tcnv_ready_status\treview_reasons\n"
                "BC96\tbarcode_combined\t0.896205\t0.63\t0.364998\tWARN\tWARN\tneeds review\tprimary_mapping\n",
            )
            write_text(
                input_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tchrX_auto_ratio\tchrY_auto_ratio\n"
                "BC96\tbarcode_combined\t0.103795\t0.2\t0.04\t1\t0.02\n",
            )
            samples = tmp_path / "samples.tsv"
            write_text(
                samples,
                "sample_id\texpected_sex\tqc_status\tcnv_ready_status\n"
                "BC96\tunknown\tWARN\tneeds review\n",
            )
            expected = tmp_path / "expected.tsv"
            write_text(
                expected,
                "sample_id\texpected_category\texpected_locus\texpected_classification\n"
                "BC96\tnegative_no_detected_cnv\tNA\tnegative\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                input_tables_dir=input_tables,
                output_dir=out_dir,
                sample_manifest_path=samples,
                expected_categories_path=expected,
                bin_sizes=["1000kb"],
                preferred_bin_size="1000kb",
            )

            segments = read_tsv(out_dir / "segment_candidates.tsv")
            self.assertEqual(len(segments), 1)
            self.assertEqual(segments[0]["call_type"], "deletion")
            self.assertEqual(segments[0]["median_copy_number"], "0")
            self.assertEqual(segments[0]["median_log2_ratio"], "NA")

    def test_sex_chromosome_expected_category_uses_chromosome_signal(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            input_tables = tmp_path / "input" / "tables"
            write_text(
                input_tables / "bin_coverage.tsv",
                "sample_id\tfragment_class\tbin_size\tchrom\tstart\tend\tgc\texcluded_frac\traw_depth\tnormalized_depth\tusable\tbin_flags\n"
                "BC95\tbarcode_combined\t1000kb\tchr1\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC95\tbarcode_combined\t1000kb\tchr2\t0\t1000\t0.4\t0\t10\t1\ttrue\t\n"
                "BC95\tbarcode_combined\t1000kb\tchrX\t0\t1000\t0.4\t0\t6\t0.6\ttrue\t\n",
            )
            write_text(
                input_tables / "chromosome_coverage.tsv",
                "sample_id\tfragment_class\tchrom\trole\tchrom_length\tchr_mean_depth\tchr_fold_vs_autosome_median\tchr_robust_z\tchrom_status\n"
                "BC95\tbarcode_combined\tchr1\tautosome\t1000\t10\t1.0\t0\tPASS\n"
                "BC95\tbarcode_combined\tchr2\tautosome\t1000\t10\t1.0\t0\tPASS\n"
                "BC95\tbarcode_combined\tchrX\tsex_x\t1000\t6\t0.6\t-4.1\tWARN\n",
            )
            write_text(
                input_tables / "barcode_library_qc_comparison.tsv",
                "sample_id\tfragment_class\tprimary_mapping_rate\tmapped_bases_per_fastq_base\testimated_autosome_depth\tprimary_mapping_status\tqc_status\tcnv_ready_status\treview_reasons\n"
                "BC95\tbarcode_combined\t0.894093\t0.62\t0.397609\tWARN\tWARN\tneeds review\tprimary_mapping\n",
            )
            write_text(
                input_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tchrX_auto_ratio\tchrY_auto_ratio\n"
                "BC95\tbarcode_combined\t0.105907\t0.2\t0.04\t0.6\t0.02\n",
            )
            samples = tmp_path / "samples.tsv"
            write_text(
                samples,
                "sample_id\texpected_sex\tqc_status\tcnv_ready_status\n"
                "BC95\tunknown\tWARN\tneeds review\n",
            )
            expected = tmp_path / "expected.tsv"
            write_text(
                expected,
                "sample_id\texpected_category\texpected_locus\texpected_classification\n"
                "BC95\tpathogenic_45x_mosaic\tsex_chromosome\tpathogenic\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                input_tables_dir=input_tables,
                output_dir=out_dir,
                sample_manifest_path=samples,
                expected_categories_path=expected,
                bin_sizes=["1000kb"],
                preferred_bin_size="1000kb",
            )

            comparison = read_tsv(out_dir / "report_category_comparison.tsv")
            self.assertEqual(comparison[0]["observed_signal"], "loss")
            self.assertEqual(comparison[0]["category_match_status"], "consistent")
            self.assertEqual(comparison[0]["review_notes"], "expected_locus_signal_observed")


if __name__ == "__main__":
    unittest.main()
