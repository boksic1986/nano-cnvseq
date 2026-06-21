#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_libqc_test
#$ -pe make 1
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622/logs/library_qc_test.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_barcode_20260622/logs/library_qc_test.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

python -m unittest tests.test_write_fastq_file_list tests.test_aggregate_library_qc -v
