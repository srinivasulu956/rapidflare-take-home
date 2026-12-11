from dataclasses import dataclass, field

from .columns import COLUMNS, Column
from .extract import Datasheet, SpecRow
from .values import convert_unit, normalize_name, parse_speed_gbps, parse_value

PARTNER_SYSTEM = "Partner system"
NVIDIA = "NVIDIA"
SEPARATORS = {"-", "–", "—", "|", ":"}


@dataclass
class CellSource:
    page: int
    as_written: str


@dataclass
class Product:
    sheet: Datasheet
    values: dict[str, object] = field(default_factory=dict)
    sources: dict[str, CellSource] = field(default_factory=dict)
    unmapped_rows: list[SpecRow] = field(default_factory=list)
    unit_problems: list[tuple[SpecRow, str]] = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.values["product"]

    @property
    def product_type(self) -> str:
        return self.values.get("product_type", "")


def index_rows(sheet: Datasheet) -> dict[str, SpecRow]:
    rows_by_attribute: dict[str, SpecRow] = {}
    for row in sheet.rows:
        key = normalize_name(row.attribute)
        if key in rows_by_attribute:
            sheet.warnings.append(f"Attribute '{row.attribute}' appears twice; kept the page {rows_by_attribute[key].page} value")
            continue
        rows_by_attribute[key] = row
    return rows_by_attribute


def cell_value(column: Column, row: SpecRow, product: Product):
    if column.kind == "text":
        return row.value
    if column.kind == "speed":
        return parse_speed_gbps(row.value)
    parsed = parse_value(row.value, row.attribute)
    number = parsed.low if column.kind == "low" else parsed.high
    if number is None:
        product.unit_problems.append((row, f"expected a number in {column.unit or 'any unit'}"))
        return None
    converted = convert_unit(number, parsed.unit, column.unit)
    if converted is None:
        product.unit_problems.append((row, f"unit '{parsed.unit}' where {column.header} expects {column.unit}"))
    return converted


def product_name(sheet: Datasheet, manufacturer: str) -> str:
    title = sheet.title or sheet.file_name
    if not manufacturer or manufacturer == NVIDIA or title.lower().startswith(manufacturer.lower()):
        return title
    manufacturer_words = {word.lower() for word in manufacturer.split()}
    title_words = title.split()
    while title_words and (title_words[0].lower() in manufacturer_words or title_words[0] in SEPARATORS):
        title_words.pop(0)
    return " ".join([manufacturer, *title_words])


def build_product(sheet: Datasheet) -> Product:
    product = Product(sheet)
    rows_by_attribute = index_rows(sheet)
    used_attributes: set[str] = set()

    for column in COLUMNS:
        if column.attribute is None:
            continue
        key = normalize_name(column.attribute)
        row = rows_by_attribute.get(key)
        if row is None:
            continue
        used_attributes.add(key)
        value = cell_value(column, row, product)
        if value is None or value == "":
            continue
        product.values[column.key] = value
        product.sources[column.key] = CellSource(row.page, row.value)

    has_manufacturer_row = "manufacturer" in product.values
    if not has_manufacturer_row and str(product.values.get("platform", "")).startswith(NVIDIA):
        product.values["manufacturer"] = NVIDIA
    if "product_type" not in product.values and has_manufacturer_row:
        product.values["product_type"] = PARTNER_SYSTEM

    product.values["product"] = product_name(sheet, product.values.get("manufacturer", ""))
    product.values["summary"] = sheet.summary
    product.values["source_file"] = sheet.file_name
    pages = sorted({row.page for row in sheet.rows})
    product.values["source_pages"] = ", ".join(str(page) for page in pages)
    product.sources["product"] = CellSource(1, sheet.title)
    product.sources["summary"] = CellSource(1, sheet.summary)

    product.unmapped_rows = [row for key, row in rows_by_attribute.items() if key not in used_attributes]
    return product


TYPE_ORDER = {"System-on-Module": 0, "Developer Kit": 1, "Board Kit": 2, PARTNER_SYSTEM: 3}


def build_catalog(sheets: list[Datasheet]) -> list[Product]:
    products = [build_product(sheet) for sheet in sheets]
    return sorted(products, key=lambda p: (TYPE_ORDER.get(p.product_type, 9), p.values.get("platform", ""), p.name))
