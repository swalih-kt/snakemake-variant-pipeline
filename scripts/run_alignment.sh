#!/bin/bash

set -e

REFERENCE=resources/reference/ecoli.fa
INPUT=data/processed
OUTPUT=results/alignment

mkdir -p "$OUTPUT"

echo "Running BWA..."

bwa mem \
-t 2 \
"$REFERENCE" \
"$INPUT/ERR17510797_trimmed_1.fastq.gz" \
"$INPUT/ERR17510797_trimmed_2.fastq.gz" \
> "$OUTPUT/ERR17510797.sam"

echo "Converting SAM to BAM..."

samtools view \
-bS \
"$OUTPUT/ERR17510797.sam" \
-o "$OUTPUT/ERR17510797.bam"

echo "Sorting BAM..."

samtools sort \
"$OUTPUT/ERR17510797.bam" \
-o "$OUTPUT/ERR17510797.sorted.bam"

echo "Indexing BAM..."

samtools index \
"$OUTPUT/ERR17510797.sorted.bam"

echo "Alignment completed successfully!"
