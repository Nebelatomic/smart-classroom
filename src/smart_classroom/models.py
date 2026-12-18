"""Gemeinsame Datentypen."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

# Messgrößen; die Namen entsprechen den MQTT-Topics aus der Aufgabenstellung.
METRICS = ("temperatur", "luftfeuchte", "luftdruck")


@dataclass(frozen=True)
class Reading:
    """Ein einzelner Messwert eines Sensors."""

    sensor: str
    metric: str
    value: float
    ts: int = field(default_factory=lambda: int(time.time()))
