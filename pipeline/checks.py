import re
from dataclasses import dataclass

from .catalog import PARTNER_SYSTEM, Product
from .columns import COLUMNS_BY_KEY
from .values import NUMBER, parse_value, to_number

HIGH, MEDIUM, LOW = "High", "Medium", "Low"
SEVERITY_ORDER = {HIGH: 0, MEDIUM: 1, LOW: 2}

SUMMARY_FACT_RE = re.compile(rf"(?<![\w.])({NUMBER})(?:\s*[-–—~]\s*({NUMBER}))?\s?(TOPS|GB/s|GB|W)(?![A-Za-z/])")

KEY_SPECS = {
    "AI performance": ["ai_tops", "ai_tops_super", "fp4_tflops"],
    "memory": ["memory_gb"],
    "power draw in watts": ["power_max_w", "power_super_max_w", "max_power_consumption_w"],
    "temperature rating": ["operating_temp_max_c", "module_junction_max_c", "module_ttp_max_c"],
}
LOW_AMBIENT_LIMIT_C = 40


@dataclass
class Issue:
    product: str
    severity: str
    check: str
    detail: str
    source: str


def source_of(product: Product, column_key: str) -> str:
    cell = product.sources.get(column_key)
    page = f", page {cell.page}" if cell else ""
    return f"{product.sheet.file_name}{page}"


def check_extraction(product: Product) -> list[Issue]:
    return [Issue(product.name, MEDIUM, "Extraction", warning, product.sheet.file_name) for warning in product.sheet.warnings]


def check_missing_key_specs(product: Product) -> list[Issue]:
    missing = [label for label, keys in KEY_SPECS.items() if not any(key in product.values for key in keys)]
    if not missing:
        return []
    detail = f"Datasheet does not state: {', '.join(missing)}. Left blank rather than guessed."
    return [Issue(product.name, MEDIUM, "Missing key spec", detail, product.sheet.file_name)]


def check_units(product: Product) -> list[Issue]:
    return [
        Issue(product.name, MEDIUM, "Unexpected unit", f"{row.attribute} = '{row.value}': {problem}. Value left out of the Catalog sheet.", f"{product.sheet.file_name}, page {row.page}")
        for row, problem in product.unit_problems
    ]


def check_unmapped(product: Product) -> list[Issue]:
    if not product.unmapped_rows:
        return []
    names = ", ".join(f"{row.attribute} (page {row.page})" for row in product.unmapped_rows)
    detail = f"No catalog column for: {names}. Kept in the Specs sheet."
    return [Issue(product.name, LOW, "Unmapped attribute", detail, product.sheet.file_name)]


def table_numbers_by_unit(product: Product) -> dict[str, set[float]]:
    numbers: dict[str, set[float]] = {}
    for row in product.sheet.rows:
        parsed = parse_value(row.value, row.attribute)
        if parsed.low is None:
            continue
        bucket = numbers.setdefault(parsed.unit, set())
        bucket.update({round(float(parsed.low), 3), round(float(parsed.high), 3)})
    return numbers


def check_summary_against_table(product: Product) -> list[Issue]:
    table_numbers = table_numbers_by_unit(product)
    issues = []
    for match in SUMMARY_FACT_RE.finditer(product.sheet.summary):
        unit = match.group(3)
        stated = [to_number(group) for group in match.groups()[:2] if group]
        unmatched = [n for n in stated if round(float(n), 3) not in table_numbers.get(unit, set())]
        if unmatched:
            values = ", ".join(f"{n} {unit}" for n in unmatched)
            detail = f"Summary says '{match.group(0).strip()}' but no table value matches {values}. The catalog uses the table."
            issues.append(Issue(product.name, MEDIUM, "Summary vs table", detail, f"{product.sheet.file_name}, page 1"))
    return issues


def check_copy_paste_ratings(product: Product) -> list[Issue]:
    shock = product.values.get("shock_rating")
    vibration = product.values.get("vibration_rating")
    if shock and shock == vibration:
        detail = f"Shock and vibration ratings are identical ('{shock}'). Likely a copy error in the datasheet; confirm with the vendor."
        return [Issue(product.name, MEDIUM, "Suspicious value", detail, source_of(product, "shock_rating"))]
    return []


def check_low_ambient_limit(product: Product) -> list[Issue]:
    limit = product.values.get("operating_temp_max_c")
    if isinstance(limit, (int, float)) and limit < LOW_AMBIENT_LIMIT_C:
        detail = f"Max operating temperature is only {limit} °C. Fine for a lab dev kit, but not for field deployment."
        return [Issue(product.name, LOW, "Suspicious value", detail, source_of(product, "operating_temp_max_c"))]
    return []


def check_partner_against_module(products: list[Product]) -> list[Issue]:
    modules = {p.name.lower(): p for p in products if p.product_type != PARTNER_SYSTEM}
    issues = []
    for system in products:
        module_name = system.values.get("built_on_module")
        if system.product_type != PARTNER_SYSTEM or not module_name:
            continue
        module = modules.get(str(module_name).lower())
        if module is None:
            detail = f"Built on {module_name}, which has no datasheet in this set, so its module specs cannot be cross-checked."
            issues.append(Issue(system.name, LOW, "Cross-check", detail, source_of(system, "built_on_module")))
            continue
        system_tops, module_tops = system.values.get("ai_tops"), module.values.get("ai_tops")
        if system_tops is not None and module_tops is not None and system_tops != module_tops:
            basis = system.values.get("ai_tops_basis", "not stated")
            detail = f"Lists {system_tops} TOPS (basis: {basis}) but the {module.name} datasheet lists {module_tops} TOPS. Do not compare these numbers directly."
            issues.append(Issue(system.name, HIGH, "Cross-check", detail, source_of(system, "ai_tops")))
    return issues


def check_tops_basis(products: list[Product]) -> list[Issue]:
    unstated = [p.name for p in products if "ai_tops" in p.values and "ai_tops_basis" not in p.values]
    if not unstated:
        return []
    detail = (
        f"{len(unstated)} products give TOPS without saying sparse or dense: {', '.join(unstated)}. "
        "Ranking products by TOPS across vendors can mislead."
    )
    return [Issue("(several products)", HIGH, "Comparability", detail, COLUMNS_BY_KEY["ai_tops"].header)]


PER_PRODUCT_CHECKS = [
    check_extraction,
    check_missing_key_specs,
    check_units,
    check_summary_against_table,
    check_copy_paste_ratings,
    check_low_ambient_limit,
    check_unmapped,
]


def find_issues(products: list[Product]) -> list[Issue]:
    issues: list[Issue] = []
    for product in products:
        for check in PER_PRODUCT_CHECKS:
            issues.extend(check(product))
    issues.extend(check_partner_against_module(products))
    issues.extend(check_tops_basis(products))
    return sorted(issues, key=lambda issue: (SEVERITY_ORDER[issue.severity], issue.check, issue.product))
