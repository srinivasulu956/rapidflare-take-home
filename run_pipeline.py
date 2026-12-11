import argparse
from collections import Counter
from pathlib import Path

from pipeline.catalog import build_catalog
from pipeline.checks import find_issues
from pipeline.columns import COLUMNS
from pipeline.extract import read_datasheet
from pipeline.workbook import write_workbook

DEFAULT_INPUT = Path("datasheets")
DEFAULT_OUTPUT = Path("output/nvidia_marketplace_catalog.xlsx")


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn product datasheet PDFs into one Excel catalog. No LLM calls.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Folder with the datasheet PDFs (searched recursively)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Excel file to write")
    args = parser.parse_args()

    pdf_paths = sorted(args.input.rglob("*.pdf"))
    if not pdf_paths:
        raise SystemExit(f"No PDF files found in {args.input.resolve()}")

    print(f"Reading {len(pdf_paths)} datasheets from {args.input}")
    sheets = []
    for pdf_path in pdf_paths:
        sheet = read_datasheet(pdf_path)
        pages = sorted({row.page for row in sheet.rows})
        flag = f"  ! {len(sheet.warnings)} warning(s)" if sheet.warnings else ""
        print(f"  {pdf_path.name:<62} {len(sheet.rows):>3} specs  pages {pages}{flag}")
        sheets.append(sheet)

    products = build_catalog(sheets)
    issues = find_issues(products)
    write_workbook(args.output, products, issues)

    severity_counts = Counter(issue.severity for issue in issues)
    unmapped = sorted({row.attribute for product in products for row in product.unmapped_rows})
    print(f"Catalog: {len(products)} products x {len(COLUMNS)} columns")
    print(f"Specs extracted: {sum(len(sheet.rows) for sheet in sheets)}")
    print(f"Data issues: {len(issues)} (High {severity_counts['High']}, Medium {severity_counts['Medium']}, Low {severity_counts['Low']})")
    print(f"Unmapped attributes: {', '.join(unmapped) if unmapped else 'none'}")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
