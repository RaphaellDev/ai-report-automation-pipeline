# -*- coding: utf-8 -*-
"""
Styled Excel Report Generator.

Converts a processed CSV catalog into a formatted .xlsx workbook using OpenPyXL
with conditional pastel row shading, currency formatting, thin borders, and
automatic column width calculation.
"""

import argparse
import os

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def generate_styled_excel(input_csv: str, output_xlsx: str) -> None:
    """Builds a color-coded, presentation-ready Excel workbook from a CSV file."""
    print(f"[EXCEL] Generating styled workbook from '{input_csv}'...")

    if not os.path.exists(input_csv):
        raise FileNotFoundError(
            f"Input CSV '{input_csv}' not found. Run src/data_processor.py first."
        )

    df = pd.read_csv(input_csv)
    df.to_excel(output_xlsx, index=False, sheet_name="Catalog Report")

    workbook = load_workbook(output_xlsx)
    sheet = workbook.active

    # Pastel color palette for clean readability
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    budget_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    moderate_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    premium_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")

    tier_fills = {
        "BUDGET": budget_fill,
        "BARATO": budget_fill,
        "MODERATE": moderate_fill,
        "MODERADO": moderate_fill,
        "OK": moderate_fill,
        "PREMIUM": premium_fill,
        "CARO": premium_fill,
    }

    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    data_font = Font(name="Segoe UI", size=11, bold=False)

    align_left = Alignment(horizontal="left", vertical="center")
    align_center = Alignment(horizontal="center", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    thin_side = Side(border_style="thin", color="D9D9D9")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Style header row
    for col_idx in range(1, sheet.max_column + 1):
        cell = sheet.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = align_center
        cell.border = cell_border

    # Style data rows with tier-based conditional fill
    for row_idx in range(2, sheet.max_row + 1):
        tier_value = str(sheet.cell(row=row_idx, column=4).value or "").upper()
        row_fill = tier_fills.get(tier_value)

        for col_idx in range(1, sheet.max_column + 1):
            cell = sheet.cell(row=row_idx, column=col_idx)
            if row_fill:
                cell.fill = row_fill
            cell.font = data_font
            cell.border = cell_border

            if col_idx == 1:
                cell.alignment = align_left
            elif col_idx == 2:
                cell.alignment = align_right
                cell.number_format = '"£"#,##0.00'
            else:
                cell.alignment = align_center

    # Auto-fit column widths
    for col in sheet.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        sheet.column_dimensions[col_letter].width = max(max_len + 4, 14)

    workbook.save(output_xlsx)
    print(f"[EXCEL] Styled workbook saved to '{output_xlsx}'.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a styled Excel report from CSV.")
    parser.add_argument(
        "--input",
        default="processed_catalog.csv",
        help="Path to processed CSV file.",
    )
    parser.add_argument(
        "--output",
        default="styled_catalog_report.xlsx",
        help="Path to output Excel (.xlsx) file.",
    )
    args = parser.parse_args()
    generate_styled_excel(args.input, args.output)


if __name__ == "__main__":
    main()
