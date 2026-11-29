"""Serial protocol shared by the GUI and hardware-free tests."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class SensorReading:
    ph: float
    tds: float
    distance_cm: float
    valid_count: int


def parse_reading(line: str) -> SensorReading:
    fields = line.strip().split(",")
    if len(fields) != 4:
        raise ValueError("Expected pH,TDS,distance_cm,valid_count")
    ph, tds, distance = map(float, fields[:3])
    count = int(fields[3])
    if not all(isfinite(v) for v in (ph, tds, distance)) or count < 0:
        raise ValueError("Non-finite sensor value or negative count")
    return SensorReading(ph, tds, distance, count)


def target_class_ids(names, include_teddy=False):
    """Resolve names from the model rather than assuming a numeric class ID."""
    desired = {"person", "teddy bear"} if include_teddy else {"person"}
    pairs = names.items() if isinstance(names, dict) else enumerate(names)
    return [int(key) for key, value in pairs if value in desired]
