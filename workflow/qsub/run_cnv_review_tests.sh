#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_cnvrev_test
#$ -pe make 1
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622/logs/cnv_review_test.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622/logs/cnv_review_test.err

set -euo pipefail

mkdir -p /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_20260622/logs

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

python -m unittest tests.test_aggregate_cnv_review -v
