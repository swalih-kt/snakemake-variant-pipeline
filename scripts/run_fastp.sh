#!/bin/bash

set -e

INPUT=data/raw
OUTPUT=data/processed
REPORT=results/fastp

mkdir -p "$OUTPUT"
mkdir -p "$REPORT"

fastp \
-i "$INPUT/ERR15765428_1.fastq.gz" \
-I "$INPUT/ERR15765428_2.fastq.gz" \
-o "$OUTPUT/ERR15765428_trimmed_1.fastq.gz" \
-O "$OUTPUT/ERR15765428_trimmed_2.fastq.gz" \
-h "$REPORT/fastp.html" \
-j "$REPORT/fastp.json"

echo "fastp completed successfully!"
