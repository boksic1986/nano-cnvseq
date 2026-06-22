#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_cnvrev_pilot
#$ -pe make 1
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_pilot_20260622/logs/cnv_review_pilot.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_pilot_20260622/logs/cnv_review_pilot.err

set -euo pipefail

mkdir -p /sg2/33.chenjiucheng/nano-cnvseq_test/cnv_review_barcode_pilot_20260622/logs

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

snakemake \
  -s workflow/Snakefile.cnv_review \
  --configfile configs/cnv_review_barcode_pilot_config.yaml \
  --cores 1 \
  --rerun-incomplete \
  -p
