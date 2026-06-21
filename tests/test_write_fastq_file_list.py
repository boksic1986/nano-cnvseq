import importlib.util
import tempfile
import unittest
from pathlib import Path


def load_writer(repo_root: Path):
    script = repo_root / "workflow" / "scripts" / "write_fastq_file_list.py"
    spec = importlib.util.spec_from_file_location("write_fastq_file_list", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class WriteFastqFileListTest(unittest.TestCase):
    def test_writes_explicit_fastq_paths_and_filters_non_primary_barcode_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            writer = load_writer(repo_root)

            manifest = tmp_path / "samples.tsv"
            write_text(
                manifest,
                "sample_id\tfastq_dir\tfastq_paths\n"
                "BC89\t\t"
                "/run1/barcode/BC89.fastq;"
                "/run1/barcode/BC89_fail.fastq;"
                "/run2/barcode/BC89.fastq;"
                "/run2/barcode/none.fastq;"
                "/run3/barcode/BC89.fastq\n",
            )

            output = tmp_path / "fastq_files.txt"
            writer.write_fastq_file_list(manifest, "BC89", output)

            self.assertEqual(
                output.read_text(encoding="utf-8").splitlines(),
                [
                    "/run1/barcode/BC89.fastq",
                    "/run2/barcode/BC89.fastq",
                    "/run3/barcode/BC89.fastq",
                ],
            )

    def test_discovers_directory_fastqs_without_fail_or_none_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            repo_root = Path(__file__).resolve().parents[1]
            writer = load_writer(repo_root)

            fastq_dir = tmp_path / "barcode"
            for name in ["BC90.fastq", "BC90_fail.fastq", "none.fastq", "reads_1.fastq.gz"]:
                write_text(fastq_dir / name, "@r\nA\n+\nI\n")
            manifest = tmp_path / "samples.tsv"
            write_text(
                manifest,
                "sample_id\tfastq_dir\tfastq_paths\n"
                f"sampleA\t{fastq_dir}\t\n",
            )

            output = tmp_path / "fastq_files.txt"
            writer.write_fastq_file_list(manifest, "sampleA", output)

            self.assertEqual(
                output.read_text(encoding="utf-8").splitlines(),
                [
                    str(fastq_dir / "BC90.fastq"),
                    str(fastq_dir / "reads_1.fastq.gz"),
                ],
            )


if __name__ == "__main__":
    unittest.main()
