import re
from dataclasses import dataclass

NUMBER = r"-?\d[\d,]*(?:\.\d+)?"
NUMBER_RE = re.compile(NUMBER)
RANGE_RE = re.compile(rf"^({NUMBER})\s*[-–—~]\s*({NUMBER})")
UNIT_IN_NAME_RE = re.compile(r"\(([^)]+)\)\s*$")
UNITS_ALLOWED_IN_NAME = {"GB/s", "TOPS", "TFLOPS", "W"}

UNIT_CONVERSIONS = {
    ("GB", "MB"): 1 / 1024,
    ("GB", "TB"): 1024,
    ("g", "kg"): 1000,
    ("W", "mW"): 1 / 1000,
}


@dataclass(frozen=True)
class ParsedValue:
    low: float | int | None
    high: float | int | None
    unit: str


def to_number(text: str) -> float | int:
    value = float(text.replace(",", ""))
    return int(value) if value.is_integer() else value


def normalize_name(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip().lower()


def unit_from_attribute(attribute: str) -> str:
    match = UNIT_IN_NAME_RE.search(attribute)
    if match and match.group(1) in UNITS_ALLOWED_IN_NAME:
        return match.group(1)
    return ""


def main_unit(unit_text: str) -> str:
    return unit_text.split()[0] if unit_text.split() else ""


def parse_value(value: str, attribute: str = "") -> ParsedValue:
    text = value.strip()
    range_match = RANGE_RE.match(text)
    if range_match:
        low = to_number(range_match.group(1))
        high = to_number(range_match.group(2))
        rest = text[range_match.end():]
    else:
        number_match = NUMBER_RE.match(text)
        if not number_match:
            return ParsedValue(None, None, "")
        low = high = to_number(number_match.group(0))
        rest = text[number_match.end():]
    unit = main_unit(rest) or unit_from_attribute(attribute)
    return ParsedValue(low, high, unit)


def convert_unit(number: float | int, unit: str, expected_unit: str) -> float | int | None:
    if not expected_unit or unit.lower() == expected_unit.lower():
        return number
    factor = UNIT_CONVERSIONS.get((expected_unit, unit))
    if factor is None:
        return None
    converted = number * factor
    return int(converted) if float(converted).is_integer() else round(converted, 3)


def parse_speed_gbps(value: str) -> float | int | None:
    parsed = parse_value(value)
    if parsed.high is None:
        return None
    unit = parsed.unit.lower()
    if unit.startswith("mb"):
        return parsed.high / 1000
    if unit.startswith("gb") or unit.startswith("g"):
        return parsed.high
    return None
