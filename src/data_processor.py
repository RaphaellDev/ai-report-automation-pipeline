# -*- coding: utf-8 -*-
"""
Catalog Data Transformation Pipeline (ETL).

Reads raw JSON product/catalog records, normalizes currency strings to floats,
standardizes stock availability, assigns price tiers, and exports a clean CSV
ready for styled Excel reporting.
"""

import argparse
import os
import re

import pandas as pd


def categorize_price(value: float) -> str:
    """Classifies numeric prices into budget tiers."""
    if value <= 20.0:
        return "BUDGET"
    if value <= 40.0:
        return "MODERATE"
    return "PREMIUM"


def parse_price(raw_price: object) -> float:
    """Strips currency symbols and whitespace, returning a numeric float."""
    cleaned = re.sub(r"[^\d.,]", "", str(raw_price)).replace(",", ".")
    return float(cleaned)


def process_catalog(input_json: str, output_csv: str) -> pd.DataFrame:
    """Transforms raw catalog JSON into a standardized CSV dataset."""
    print(f"[ETL] Reading raw dataset from '{input_json}'...")
    if not os.path.exists(input_json):
        raise FileNotFoundError(f"Input file '{input_json}' was not found.")

    df = pd.read_json(input_json)

    df["numeric_price"] = df["price"].apply(parse_price)
    df["availability"] = df["stock"].apply(
        lambda val: "AVAILABLE" if "in stock" in str(val).lower() else "UNAVAILABLE"
    )
    df["price_tier"] = df["numeric_price"].apply(categorize_price)

    final_df = df[["title", "numeric_price", "availability", "price_tier"]].rename(
        columns={
            "title": "ITEM TITLE",
            "numeric_price": "PRICE",
            "availability": "AVAILABILITY",
            "price_tier": "PRICE TIER",
        }
    )

    final_df.to_csv(output_csv, index=False, encoding="utf-8")
    print(f"[ETL] Processed {len(final_df)} rows -> '{output_csv}'.")
    print(final_df.head(5).to_string(index=False))
    return final_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Transform raw catalog JSON into clean CSV.")
    parser.add_argument(
        "--input",
        default="sample_data/sample_catalog.json",
        help="Path to raw JSON input file.",
    )
    parser.add_argument(
        "--output",
        default="processed_catalog.csv",
        help="Path to output CSV file.",
    )
    args = parser.parse_args()
    process_catalog(args.input, args.output)


if __name__ == "__main__":
    main()
