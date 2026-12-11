import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber

TABLE_HEADER = ("spec type", "attribute", "value")
SECTION_HEADING = "specifications"
PAGE_FOOTER_RE = re.compile(r"^Page \d+$")


@dataclass
class SpecRow:
    spec_type: str
    attribute: str
    value: str
    page: int


@dataclass
class Datasheet:
    file_name: str
    title: str
    summary: str
    page_count: int
    rows: list[SpecRow]
    warnings: list[str] = field(default_factory=list)


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = text.replace(" ", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip()


def read_title_and_summary(first_page) -> tuple[str, str]:
    lines = [clean_text(line) for line in (first_page.extract_text() or "").splitlines()]
    lines = [line for line in lines if line and not PAGE_FOOTER_RE.match(line)]
    if not lines:
        return "", ""
    summary_lines = []
    for line in lines[1:]:
        if line.lower() == SECTION_HEADING:
            break
        summary_lines.append(line)
    return lines[0], " ".join(summary_lines)


def read_spec_rows(page, page_number: int, warnings: list[str]) -> list[SpecRow]:
    rows = []
    for table in page.extract_tables():
        for raw_cells in table:
            cells = [clean_text(cell) for cell in raw_cells]
            if len(cells) != 3:
                warnings.append(f"Page {page_number}: skipped a table row with {len(cells)} cells: {cells}")
                continue
            if tuple(cell.lower() for cell in cells) == TABLE_HEADER:
                continue
            spec_type, attribute, value = cells
            if not attribute:
                continue
            rows.append(SpecRow(spec_type, attribute, value, page_number))
    return rows


def read_datasheet(pdf_path: Path) -> Datasheet:
    warnings: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        title, summary = read_title_and_summary(pdf.pages[0])
        rows = []
        for page_number, page in enumerate(pdf.pages, start=1):
            rows.extend(read_spec_rows(page, page_number, warnings))
        page_count = len(pdf.pages)
    if not title:
        warnings.append("No title found on page 1")
    if not rows:
        warnings.append("No specification table found")
    return Datasheet(pdf_path.name, title, summary, page_count, rows, warnings)
