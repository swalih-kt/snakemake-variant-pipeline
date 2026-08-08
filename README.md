# E. coli WGS Variant Calling Pipeline

A reproducible **Snakemake-based whole-genome sequencing (WGS) variant calling workflow** for paired-end *Escherichia coli* Illumina sequencing data.

The workflow automates quality control, adapter/quality trimming, read alignment, BAM processing, alignment QC, variant calling, variant filtering, summary generation, and MultiQC reporting.

---

## 🧬 Workflow Overview

```text
Paired-end FASTQ
       │
       ▼
   FastQC
       │
       ▼
     fastp
       │
       ▼
FastQC (Trimmed Reads)
       │
       ▼
      BWA-MEM
       │
       ▼
      SAM
       │
       ▼
      BAM
       │
       ▼
   Sorted BAM
       │
       ▼
   BAM Index
       │
       ▼
  Alignment QC
  (samtools flagstat)
       │
       ▼
  bcftools mpileup
       │
       ▼
  bcftools call
       │
       ▼
    Raw VCF
       │
       ▼
 Variant Filtering
       │
       ▼
 Filtered VCF
       │
       ├──────────────► Variant Summary
       │
       ▼
     MultiQC
```

---

## 📁 Project Structure

```text
snakemake-variant-pipeline/
│
├── config/
│   ├── config.yaml
│   └── samples.tsv
│
├── data/
│   ├── raw/
│   │   └── *.fastq.gz
│   │
│   └── processed/
│       └── *_trimmed_*.fastq.gz
│
├── resources/
│   └── reference/
│       ├── ecoli.fa
│       ├── ecoli.fa.fai
│       ├── ecoli.fa.amb
│       ├── ecoli.fa.ann
│       ├── ecoli.fa.bwt
│       ├── ecoli.fa.pac
│       └── ecoli.fa.sa
│
├── results/
│   ├── fastqc/
│   ├── fastqc_trimmed/
│   ├── fastp/
│   ├── alignment/
│   ├── qc/
│   ├── variants/
│   └── multiqc/
│
├── workflow/
│   └── Snakefile
│
├── setup_colab.sh
│
└── README.md
```

---

## 🧪 Dataset

The workflow was tested using paired-end Illumina sequencing data from *E. coli*.

### Samples

| Sample      | Read 1                   | Read 2                   |
| ----------- | ------------------------ | ------------------------ |
| ERR17510797 | `ERR17510797_1.fastq.gz` | `ERR17510797_2.fastq.gz` |
| ERR17510801 | `ERR17510801_1.fastq.gz` | `ERR17510801_2.fastq.gz` |

Reference genome:

```text
Escherichia coli K-12 MG1655
GCF_000005845.2_ASM584v2
```

Reference file:

```text
resources/reference/ecoli.fa
```

---

# 🔬 Pipeline Steps

## 1. Raw Read Quality Control

**FastQC** is used to evaluate the quality of the original sequencing reads.

Outputs include:

```text
results/fastqc/
├── *_1_fastqc.html
├── *_1_fastqc.zip
├── *_2_fastqc.html
└── *_2_fastqc.zip
```

FastQC provides information about:

* Per-base sequence quality
* Per-sequence quality scores
* GC content
* Sequence duplication
* Adapter contamination
* Overrepresented sequences
* Read length distribution

---

## 2. Read Trimming

**fastp** is used for preprocessing paired-end reads.

The trimmed reads are stored in:

```text
data/processed/
```

Example:

```text
ERR17510797_trimmed_1.fastq.gz
ERR17510797_trimmed_2.fastq.gz
```

fastp also generates HTML and JSON quality-control reports:

```text
results/fastp/
├── ERR17510797.html
├── ERR17510797.json
├── ERR17510801.html
└── ERR17510801.json
```

---

## 3. Quality Control After Trimming

FastQC is run again on the trimmed reads to confirm that preprocessing improved or maintained read quality.

Results:

```text
results/fastqc_trimmed/
```

This allows comparison of sequencing quality before and after preprocessing.

---

## 4. Read Alignment

Trimmed reads are aligned against the *E. coli* reference genome using **BWA-MEM**.

Conceptually:

```text
Trimmed FASTQ
      │
      ▼
   BWA-MEM
      │
      ▼
     SAM
```

SAM files are generated in:

```text
results/alignment/
```

Example:

```text
ERR17510797.sam
ERR17510801.sam
```

---

## 5. SAM to BAM Conversion

SAM files are converted into compressed BAM files using **samtools**.

```text
SAM → BAM
```

Example:

```text
ERR17510797.bam
ERR17510801.bam
```

---

## 6. BAM Sorting

BAM files are sorted by genomic coordinate.

```text
BAM → Sorted BAM
```

Output:

```text
results/alignment/
├── ERR17510797.sorted.bam
└── ERR17510801.sorted.bam
```

---

## 7. BAM Indexing

Sorted BAM files are indexed using `samtools index`.

Output:

```text
ERR17510797.sorted.bam.bai
ERR17510801.sorted.bam.bai
```

The index allows efficient access to specific genomic regions.

---

## 8. Alignment Quality Control

`samtools flagstat` is used to evaluate alignment statistics.

Outputs:

```text
results/qc/
├── ERR17510797.flagstat.txt
└── ERR17510801.flagstat.txt
```

### Alignment results

| Sample      | Total Reads |        Mapped Reads |     Properly Paired |
| ----------- | ----------: | ------------------: | ------------------: |
| ERR17510797 |  16,932,812 | 12,013,610 (70.95%) | 11,019,070 (66.56%) |
| ERR17510801 |  16,566,792 | 11,323,640 (68.35%) | 10,745,216 (65.49%) |

The alignment results show approximately **68–71% mapped reads** for the two samples.

---

# 🧬 Variant Calling

Variant calling is performed using **bcftools**.

The workflow uses:

```text
samtools/bcftools mpileup
        │
        ▼
   Raw BCF
        │
        ▼
bcftools call
        │
        ▼
     Raw VCF
        │
        ▼
 Variant Filtering
        │
        ▼
   Filtered VCF
```

---

## 9. Raw Variant Calling

The first variant representation is stored as BCF:

```text
results/variants/
├── ERR17510797.raw.bcf
└── ERR17510801.raw.bcf
```

The BCF files are then converted into VCF format.

---

## 10. Variant Filtering

Variants are filtered using quality and read-depth criteria.

The filtering criteria used in the workflow include:

```text
QUAL >= 30
DP >= 10
```

Because VCF files can contain both `INFO/DP` and `FORMAT/DP`, the workflow explicitly handles the appropriate depth field during filtering.

Final filtered variants:

```text
results/variants/
├── ERR17510797.filtered.vcf
└── ERR17510801.filtered.vcf
```

---

# 📊 Variant Results

Final variant counts from the pipeline:

| Sample      | Total Variants |   SNPs | Indels |
| ----------- | -------------: | -----: | -----: |
| ERR17510797 |         90,209 | 89,706 |    503 |
| ERR17510801 |         54,614 | 54,244 |    370 |

### Variant composition

Most detected variants were SNPs, with a smaller number of insertions/deletions.

For example:

```text
ERR17510797
├── SNPs   : 89,706
└── Indels :    503

ERR17510801
├── SNPs   : 54,244
└── Indels :    370
```

---

# 📈 MultiQC

**MultiQC** is used to aggregate quality-control results from multiple tools into a single report.

The final report is generated at:

```text
results/multiqc/multiqc_report.html
```

The report provides a centralized overview of:

* FastQC results
* fastp statistics
* Alignment statistics
* Other available QC metrics

---

# ⚙️ Configuration

The pipeline uses a YAML configuration file:

```text
config/config.yaml
```

Example configuration:

```yaml
threads: 2

raw_dir: data/raw
processed_dir: data/processed
results_dir: results

fastqc: fastqc
```

Sample information is maintained in:

```text
config/samples.tsv
```

Example:

```text
sample
ERR17510797
ERR17510801
```

---

# 🚀 Running the Pipeline

## 1. Clone the repository

```bash
git clone https://github.com/swalih-kt/snakemake-variant-pipeline.git
cd snakemake-variant-pipeline
```

---

## 2. Install dependencies

The workflow requires:

* Snakemake
* FastQC
* fastp
* BWA
* samtools
* bcftools
* MultiQC
* Python
* pandas

On Ubuntu/Debian:

```bash
sudo apt update

sudo apt install -y \
    default-jre \
    fastqc \
    bwa \
    samtools \
    bcftools \
    wget \
    unzip
```

Install Python-based tools:

```bash
pip install snakemake pandas multiqc
```

Install `fastp` according to your system or Conda environment.

---

## 3. Prepare the reference genome

Place the reference genome in:

```text
resources/reference/ecoli.fa
```

Create the required BWA index:

```bash
bwa index resources/reference/ecoli.fa
```

Create the samtools FASTA index:

```bash
samtools faidx resources/reference/ecoli.fa
```

---

## 4. Add FASTQ files

Place paired-end reads in:

```text
data/raw/
```

The expected naming convention is:

```text
SAMPLE_1.fastq.gz
SAMPLE_2.fastq.gz
```

For example:

```text
data/raw/
├── ERR17510797_1.fastq.gz
├── ERR17510797_2.fastq.gz
├── ERR17510801_1.fastq.gz
└── ERR17510801_2.fastq.gz
```

---

## 5. Test the workflow with a dry run

Before executing the complete pipeline:

```bash
snakemake -s workflow/Snakefile --cores 2 -n
```

This builds the Snakemake DAG without executing commands.

---

## 6. Run the complete workflow

```bash
snakemake -s workflow/Snakefile --cores 2
```

For a workflow with incomplete files:

```bash
snakemake -s workflow/Snakefile --cores 2 --rerun-incomplete
```

If Snakemake reports a stale lock:

```bash
snakemake --unlock
```

Then rerun:

```bash
snakemake -s workflow/Snakefile --cores 2
```

---

# 🐍 Why Snakemake?

Snakemake provides:

* Reproducible workflows
* Automatic dependency management
* Parallel execution
* Rule-based pipeline design
* Automatic detection of completed files
* Easy scaling from individual samples to large cohorts
* Workflow DAG visualization
* Checkpointing and recovery from failed jobs

For example:

```text
FASTQ
  ↓
FastQC
  ↓
fastp
  ↓
BWA
  ↓
samtools
  ↓
bcftools
  ↓
VCF
```

Each step is represented as a Snakemake rule, allowing the workflow to automatically determine which steps need to be executed.

---

# 🧪 Reproducibility

The workflow separates:

```text
Configuration
     ↓
Sample Metadata
     ↓
Workflow Rules
     ↓
Raw Data
     ↓
Processed Data
     ↓
Results
```

This makes it possible to change the input samples without rewriting the workflow itself.

---

# 💻 Running on Google Colab

The workflow was developed and tested in a Google Colab Linux environment.

The project includes:

```text
setup_colab.sh
```

which can be used to install the required system dependencies.

Example:

```bash
bash setup_colab.sh
```

---

# 📦 Important Note About Large Files

Raw sequencing files and large alignment/variant files are intentionally **not recommended for GitHub**.

Examples of files that should normally remain outside Git:

```text
*.fastq
*.fastq.gz
*.sam
*.bam
*.bai
*.bcf
```

For a reproducible project, keep:

* Workflow code
* Configuration
* Sample metadata
* Documentation
* Small summary results

in GitHub, while storing large sequencing data in an appropriate data repository or storage system.

---

# 📁 Main Results

The completed workflow generates:

```text
results/
│
├── fastqc/
│   └── Raw-read QC reports
│
├── fastqc_trimmed/
│   └── Post-trimming QC reports
│
├── fastp/
│   └── Trimming reports
│
├── alignment/
│   ├── SAM
│   ├── BAM
│   ├── Sorted BAM
│   └── BAM index
│
├── qc/
│   └── Alignment statistics
│
├── variants/
│   ├── Raw BCF
│   ├── Raw VCF
│   ├── Filtered VCF
│   └── Variant summary
│
└── multiqc/
    └── MultiQC report
```

---

# 🛠️ Tools Used

| Tool          | Purpose                               |
| ------------- | ------------------------------------- |
| **Snakemake** | Workflow management                   |
| **FastQC**    | Raw and trimmed read QC               |
| **fastp**     | Read trimming and preprocessing       |
| **BWA-MEM**   | Sequence alignment                    |
| **samtools**  | SAM/BAM processing and QC             |
| **bcftools**  | Variant calling and filtering         |
| **MultiQC**   | Aggregated QC reporting               |
| **Python**    | Workflow support and reporting        |
| **pandas**    | Sample and variant summary processing |

---

# 🎯 Skills Demonstrated

This project demonstrates practical experience in:

* Next-generation sequencing (NGS)
* Whole-genome sequencing analysis
* Illumina paired-end data processing
* Quality control
* Adapter/quality trimming
* Reference genome alignment
* SAM/BAM manipulation
* BAM sorting and indexing
* Alignment QC
* Variant calling
* SNP and indel identification
* Variant quality filtering
* Workflow automation
* Snakemake
* Reproducible bioinformatics
* Linux command-line analysis
* Python-based workflow development

---

# 👨‍💻 Author

**Mohammed Swalih KT**

Bioinformatics | NGS | Computational Genomics

GitHub:
https://github.com/swalih-kt

Project repository:
https://github.com/swalih-kt/snakemake-variant-pipeline

---

# 📜 License

This project is intended for educational, research, and portfolio purposes.

Please check the licenses of individual third-party tools and reference datasets before redistribution or commercial use.
