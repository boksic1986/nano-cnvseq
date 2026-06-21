import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


def load_aggregator(repo_root: Path):
    script = repo_root / "workflow" / "scripts" / "aggregate_library_qc.py"
    spec = importlib.util.spec_from_file_location("aggregate_library_qc", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def read_tsv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


class AggregateLibraryQcTest(unittest.TestCase):
    def test_aggregate_library_qc_joins_fastq_alignment_and_bin_readiness(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            manifest = tmp_path / "minimap2_qc_samples.tsv"
            write_text(
                manifest,
                "sample_id\tfragment_class\tfastq_dir\treference_fasta\treference_fai\texpected_sex\texpected_depth_class\n"
                "sampleA\t500bp\t/fastq/sampleA\t/ref.fa\t/ref.fa.fai\tunknown\t0.2x_real\n",
            )

            seqkit_stats = tmp_path / "raw" / "sampleA" / "fastq.seqkit_stats.tsv"
            write_text(
                seqkit_stats,
                "file\tformat\ttype\tnum_seqs\tsum_len\tmin_len\tavg_len\tmax_len\tQ1\tQ2\tQ3\tsum_gap\tN50\tQ20(%)\tQ30(%)\n"
                "-\tFASTQ\tDNA\t100\t50,000\t100\t500.0\t900\t300\t500\t700\t0\t520\t91.5\t55.0\n",
            )

            bam_tables = tmp_path / "bam_tables"
            write_text(
                bam_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tmapped_primary_reads\tprimary_mapping_rate\tprimary_mapped_bases\testimated_autosome_depth\tread_length_median\tread_length_n50\tsample_qc_status\n"
                "sampleA\t500bp\t90\t0.9\t40000\t0.21\t480\t520\tPASS\n",
            )
            write_text(
                bam_tables / "bin_uniformity_summary.tsv",
                "sample_id\tfragment_class\tbin_size\tzero_bin_rate\tbin_depth_mad_ratio\n"
                "sampleA\t500bp\t1000kb\t0.001\t0.05\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                manifest_path=manifest,
                raw_dir=tmp_path / "raw",
                bam_qc_dir=bam_tables,
                output_dir=out_dir,
                preferred_bin_size="1000kb",
            )

            fastq_rows = read_tsv(out_dir / "fastq_qc.tsv")
            self.assertEqual(len(fastq_rows), 1)
            self.assertEqual(fastq_rows[0]["sample_id"], "sampleA")
            self.assertEqual(fastq_rows[0]["fastq_read_count"], "100")
            self.assertEqual(fastq_rows[0]["fastq_total_bases"], "50000")
            self.assertEqual(fastq_rows[0]["fastq_n50"], "520")
            self.assertEqual(fastq_rows[0]["fastq_q20_pct"], "91.5")

            alignment_rows = read_tsv(out_dir / "alignment_qc.tsv")
            self.assertEqual(len(alignment_rows), 1)
            self.assertEqual(alignment_rows[0]["sample_id"], "sampleA")
            self.assertAlmostEqual(float(alignment_rows[0]["fastq_to_mapped_read_rate"]), 0.9)
            self.assertAlmostEqual(float(alignment_rows[0]["mapped_bases_per_fastq_base"]), 0.8)

            summary_rows = read_tsv(out_dir / "library_qc_summary.tsv")
            self.assertEqual(len(summary_rows), 1)
            summary = summary_rows[0]
            self.assertEqual(summary["sample_id"], "sampleA")
            self.assertEqual(summary["fragment_class"], "500bp")
            self.assertEqual(summary["library_qc_status"], "PASS")
            self.assertEqual(summary["bin_1000kb_zero_bin_rate"], "0.001")

    def test_aggregate_library_qc_compares_real_samples_to_baseline(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            aggregator = load_aggregator(repo_root)

            manifest = tmp_path / "minimap2_qc_samples.tsv"
            write_text(
                manifest,
                "sample_id\tfragment_class\tsample_role\tfastq_dir\treference_fasta\treference_fai\texpected_sex\texpected_depth_class\n"
                "baseline500\t500bp\tbaseline\t/fastq/baseline500\t/ref.fa\t/ref.fa.fai\tunknown\t1.4x_exploratory\n"
                "baseline1000\t1000bp\tbaseline\t/fastq/baseline1000\t/ref.fa\t/ref.fa.fai\tunknown\t3.1x_exploratory\n"
                "realA\treal_low_depth\treal\t/fastq/realA\t/ref.fa\t/ref.fa.fai\tunknown\t0.17-0.20x_real\n",
            )

            for sample_id, reads, bases in [
                ("baseline500", 1000, 400000),
                ("baseline1000", 2000, 900000),
                ("realA", 2400, 900000),
            ]:
                write_text(
                    tmp_path / "raw" / sample_id / "fastq.seqkit_stats.tsv",
                    "file\tformat\ttype\tnum_seqs\tsum_len\tmin_len\tavg_len\tmax_len\tQ1\tQ2\tQ3\tsum_gap\tN50\tQ20(%)\tQ30(%)\n"
                    f"-\tFASTQ\tDNA\t{reads}\t{bases}\t100\t375.0\t900\t300\t375\t700\t0\t420\t78.0\t38.0\n",
                )

            bam_tables = tmp_path / "bam_tables"
            write_text(
                bam_tables / "sample_bam_qc.tsv",
                "sample_id\tfragment_class\tmapped_primary_reads\tprimary_mapping_rate\tunmapped_rate\tsecondary_rate\tsupplementary_rate\tprimary_mapped_bases\testimated_autosome_depth\tread_length_median\tread_length_n50\tsample_qc_status\n"
                "baseline500\t500bp\t970\t0.970\t0.030\t0.270\t0.045\t352000\t1.30\t340\t392\tPASS\n"
                "baseline1000\t1000bp\t1920\t0.960\t0.040\t0.260\t0.043\t809000\t3.04\t381\t483\tPASS\n"
                "realA\treal_low_depth\t2232\t0.930\t0.070\t0.250\t0.040\t774000\t0.18\t365\t430\tPASS\n",
            )
            write_text(
                bam_tables / "bin_uniformity_summary.tsv",
                "sample_id\tfragment_class\tbin_size\tzero_bin_rate\tbin_depth_mad_ratio\tbin_depth_p10_p90_ratio\n"
                "baseline500\t500bp\t1000kb\t0\t0.024\t0.892\n"
                "baseline1000\t1000bp\t1000kb\t0\t0.025\t0.897\n"
                "realA\treal_low_depth\t1000kb\t0.002\t0.070\t0.820\n",
            )

            out_dir = tmp_path / "out"
            aggregator.aggregate(
                manifest_path=manifest,
                raw_dir=tmp_path / "raw",
                bam_qc_dir=bam_tables,
                output_dir=out_dir,
                preferred_bin_size="1000kb",
            )

            alignment_rows = {row["sample_id"]: row for row in read_tsv(out_dir / "alignment_qc.tsv")}
            self.assertEqual(alignment_rows["realA"]["unmapped_rate"], "0.070")
            self.assertEqual(alignment_rows["realA"]["secondary_rate"], "0.250")
            self.assertEqual(alignment_rows["realA"]["supplementary_rate"], "0.040")

            comparison_rows = read_tsv(out_dir / "real_sample_library_qc_comparison.tsv")
            self.assertEqual(len(comparison_rows), 1)
            comparison = comparison_rows[0]
            self.assertEqual(comparison["sample_id"], "realA")
            self.assertEqual(comparison["baseline_mad_ratio"], "0.0245")
            self.assertEqual(comparison["cnv_ready_status"], "CNV-ready")
            self.assertEqual(comparison["qc_status"], "PASS")
            self.assertEqual(comparison["primary_mapping_status"], "PASS")
            self.assertEqual(comparison["depth_status"], "PASS")
            self.assertEqual(comparison["zero_bin_status"], "PASS")
            self.assertEqual(comparison["bin_uniformity_status"], "PASS")


if __name__ == "__main__":
    unittest.main()
