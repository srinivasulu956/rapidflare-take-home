from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from .catalog import Product
from .checks import Issue
from .columns import COLUMNS
from .values import normalize_name, parse_value

HEADER_FONT = Font(bold=True, color="FFFFFF")
GROUP_COLORS = {
    "Identity": "1F3A5F",
    "AI performance": "76B900",
    "Compute": "4A7A1F",
    "Memory & storage": "2E6E8E",
    "Power": "B5651D",
    "Thermal & environment": "A23B3B",
    "I/O & connectivity": "5B4A8B",
    "Mechanical": "5F5F5F",
    "Software & compliance": "3B6E5B",
    "Source": "333333",
}
DEFAULT_HEADER_COLOR = "1F3A5F"
SEVERITY_COLORS = {"High": "F8D7DA", "Medium": "FFF3CD", "Low": "E2E3E5"}
MAX_COLUMN_WIDTH = 48
MIN_COLUMN_WIDTH = 10
WRAPPED_COLUMNS = {"summary", "detail"}


def style_header(sheet: Worksheet, colors: list[str]) -> None:
    for cell, color in zip(sheet[1], colors):
        cell.font = HEADER_FONT
        cell.fill = PatternFill("solid", fgColor=color)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    sheet.row_dimensions[1].height = 45
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = sheet.dimensions


def fit_columns(sheet: Worksheet, wrapped: set[int] = frozenset()) -> None:
    for index, column_cells in enumerate(sheet.columns, start=1):
        longest = max((len(str(cell.value)) for cell in column_cells[1:] if cell.value is not None), default=0)
        header = len(str(column_cells[0].value or ""))
        width = max(MIN_COLUMN_WIDTH, min(MAX_COLUMN_WIDTH, max(longest, header // 2) + 2))
        sheet.column_dimensions[get_column_letter(index)].width = width
        if index in wrapped:
            for cell in column_cells[1:]:
                cell.alignment = Alignment(wrap_text=True, vertical="top")


def write_catalog(sheet: Worksheet, products: list[Product]) -> None:
    sheet.append([column.header for column in COLUMNS])
    for row_index, product in enumerate(products, start=2):
        sheet.append([product.values.get(column.key) for column in COLUMNS])
        for column_index, column in enumerate(COLUMNS, start=1):
            source = product.sources.get(column.key)
            if source is None or column.key == "summary":
                continue
            note = f"Source: {product.sheet.file_name}, page {source.page}\nAs written: {source.as_written}"
            comment = Comment(note, "ingestion pipeline")
            comment.width, comment.height = 320, 90
            sheet.cell(row=row_index, column=column_index).comment = comment
    style_header(sheet, [GROUP_COLORS.get(column.group, DEFAULT_HEADER_COLOR) for column in COLUMNS])
    wrapped = {index for index, column in enumerate(COLUMNS, start=1) if column.key in WRAPPED_COLUMNS}
    fit_columns(sheet, wrapped)


def catalog_columns_for(attribute: str) -> str:
    key = normalize_name(attribute)
    return ", ".join(column.header for column in COLUMNS if column.attribute and normalize_name(column.attribute) == key)


def write_specs(sheet: Worksheet, products: list[Product]) -> None:
    headers = ["Product", "Spec type", "Attribute", "Value as written", "Number (low)", "Number (high)", "Unit", "Catalog column", "Source datasheet", "Page"]
    sheet.append(headers)
    for product in products:
        for row in product.sheet.rows:
            parsed = parse_value(row.value, row.attribute)
            sheet.append([
                product.name, row.spec_type, row.attribute, row.value,
                parsed.low, parsed.high, parsed.unit or None,
                catalog_columns_for(row.attribute) or "(not mapped)",
                product.sheet.file_name, row.page,
            ])
    style_header(sheet, [DEFAULT_HEADER_COLOR] * len(headers))
    fit_columns(sheet)


def write_issues(sheet: Worksheet, issues: list[Issue]) -> None:
    headers = ["Severity", "Check", "Product", "Detail", "Source"]
    sheet.append(headers)
    for issue in issues:
        sheet.append([issue.severity, issue.check, issue.product, issue.detail, issue.source])
        sheet.cell(row=sheet.max_row, column=1).fill = PatternFill("solid", fgColor=SEVERITY_COLORS[issue.severity])
    style_header(sheet, [DEFAULT_HEADER_COLOR] * len(headers))
    fit_columns(sheet, {4})


def write_column_guide(sheet: Worksheet, products: list[Product]) -> None:
    headers = ["Catalog column", "Group", "Unit", "Datasheet attribute", "Products with a value", "Meaning"]
    sheet.append(headers)
    for column in COLUMNS:
        filled = sum(1 for product in products if product.values.get(column.key) not in (None, ""))
        source = column.attribute or "(derived by the pipeline)"
        if column.kind == "low":
            source += " (lower end of range)"
        elif column.kind == "high":
            source += " (upper end of range)"
        sheet.append([column.header, column.group, column.unit or None, source, f"{filled} of {len(products)}", column.meaning or None])
    style_header(sheet, [DEFAULT_HEADER_COLOR] * len(headers))
    fit_columns(sheet, {6})


def write_workbook(path: Path, products: list[Product], issues: list[Issue]) -> None:
    workbook = Workbook()
    write_catalog(workbook.active, products)
    workbook.active.title = "Catalog"
    write_specs(workbook.create_sheet("Specs"), products)
    write_issues(workbook.create_sheet("Data Issues"), issues)
    write_column_guide(workbook.create_sheet("Column Guide"), products)
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
