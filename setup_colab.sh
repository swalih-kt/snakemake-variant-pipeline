#!/bin/bash

set -e

echo "========================================"
echo " Bioinformatics Workflow Setup (Colab)"
echo "========================================"

echo ""
echo "Updating package list..."
apt-get update -qq

echo ""
echo "Installing system packages..."

apt-get install -y \
    default-jre \
    fastqc \
    bwa \
    samtools \
    bcftools \
    fastp \
    wget \
    unzip

echo ""
echo "Installing Python packages..."

pip install -q \
    multiqc \
    snakemake \
    pandas

echo ""
echo "Checking installations..."

echo ""
echo "FastQC:"
fastqc --version

echo ""
echo "BWA:"
bwa 2>&1 | head -n 2

echo ""
echo "Samtools:"
samtools --version | head -n 1

echo ""
echo "BCFtools:"
bcftools --version | head -n 1

echo ""
echo "Fastp:"
fastp --help >/dev/null
echo "fastp installed"

echo ""
echo "MultiQC:"
multiqc --version

echo ""
echo "Snakemake:"
snakemake --version

echo ""
echo "========================================"
echo " Setup Complete!"
echo "========================================"
