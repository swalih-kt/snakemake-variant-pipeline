
import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt
from cyvcf2 import VCF


def analyze_vcf(vcf_file, sample_name, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    total_variants = 0
    snps = 0
    indels = 0
    qual_values = []
    dp_values = []

    vcf = VCF(vcf_file)

    for variant in vcf:

        total_variants += 1

        # SNP / INDEL classification
        if variant.is_snp:
            snps += 1
        elif variant.is_indel:
            indels += 1

        # QUAL
        if variant.QUAL is not None:
            qual_values.append(variant.QUAL)

        # INFO/DP
        try:
            dp = variant.INFO.get("DP")
            if dp is not None:
                dp_values.append(dp)
        except Exception:
            pass

    return {
        "Sample": sample_name,
        "Total_Variants": total_variants,
        "SNPs": snps,
        "Indels": indels,
        "QUAL": qual_values,
        "DP": dp_values
    }


def main():

    parser = argparse.ArgumentParser(
        description="Analyze filtered VCF files and generate variant summaries and plots."
    )

    parser.add_argument(
        "--vcfs",
        nargs="+",
        required=True,
        help="Input filtered VCF files"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output directory"
    )

    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    summaries = []
    all_results = []

    for vcf_file in args.vcfs:

        filename = os.path.basename(vcf_file)

        sample_name = filename.replace(".filtered.vcf", "")

        print(f"Analyzing: {sample_name}")

        result = analyze_vcf(
            vcf_file,
            sample_name,
            args.output
        )

        summaries.append({
            "Sample": result["Sample"],
            "Total_Variants": result["Total_Variants"],
            "SNPs": result["SNPs"],
            "Indels": result["Indels"]
        })

        all_results.append(result)

    # ---------------------------------------------------------
    # Variant summary
    # ---------------------------------------------------------

    summary_df = pd.DataFrame(summaries)

    summary_file = os.path.join(
        args.output,
        "variant_summary.tsv"
    )

    summary_df.to_csv(
        summary_file,
        sep="\t",
        index=False
    )

    print("\nVariant Summary:")
    print(summary_df.to_string(index=False))

    # ---------------------------------------------------------
    # SNP vs Indel plot
    # ---------------------------------------------------------

    plot_df = summary_df.set_index("Sample")[
        ["SNPs", "Indels"]
    ]

    ax = plot_df.plot(
        kind="bar",
        figsize=(8, 6)
    )

    ax.set_title("SNP and Indel Counts")
    ax.set_ylabel("Number of Variants")
    ax.set_xlabel("Sample")

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        os.path.join(
            args.output,
            "snp_indel_comparison.png"
        ),
        dpi=300
    )

    plt.close()

    # ---------------------------------------------------------
    # Total variant plot
    # ---------------------------------------------------------

    ax = summary_df.plot(
        x="Sample",
        y="Total_Variants",
        kind="bar",
        figsize=(8, 6),
        legend=False
    )

    ax.set_title("Total Variants per Sample")
    ax.set_ylabel("Number of Variants")
    ax.set_xlabel("Sample")

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        os.path.join(
            args.output,
            "variant_counts.png"
        ),
        dpi=300
    )

    plt.close()

    # ---------------------------------------------------------
    # QUAL distribution
    # ---------------------------------------------------------

    plt.figure(figsize=(8, 6))

    for result in all_results:

        if result["QUAL"]:

            plt.hist(
                result["QUAL"],
                bins=50,
                alpha=0.5,
                label=result["Sample"]
            )

    plt.xlabel("Variant QUAL")
    plt.ylabel("Number of Variants")
    plt.title("Variant Quality Distribution")
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        os.path.join(
            args.output,
            "variant_quality.png"
        ),
        dpi=300
    )

    plt.close()

    print("\nAnalysis completed successfully.")

    print(f"Results written to: {args.output}")


if __name__ == "__main__":
    main()
