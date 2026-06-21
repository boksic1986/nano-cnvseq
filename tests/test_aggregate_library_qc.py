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


if __name__ == "__main__":
    unittest.main()
