"""LED-Ampel an den GPIO-Pins: grün, gelb, rot. Ohne GPIO (Simulation) wird nur geloggt."""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)


class TrafficLight:
    def __init__(self, pins: dict[str, int] | None) -> None:
        self._leds: dict[str, object] = {}
        if pins:
            from gpiozero import LED  # Import erst hier, damit der Simulator ohne Pi läuft

            self._leds = {color: LED(pin) for color, pin in pins.items()}
        self._state: str | None = None

    def show(self, level: str) -> None:
        if level == self._state:
            return
        self._state = level
        if not self._leds:
            log.info("Ampel (Simulation): %s", level)
            return
        for color, led in self._leds.items():
            if color == level:
                led.on()  # type: ignore[attr-defined]
            else:
                led.off()  # type: ignore[attr-defined]

    def close(self) -> None:
        for led in self._leds.values():
            led.close()  # type: ignore[attr-defined]
