"""Publiziert die rohen Messwerte an den zentralen MQTT-Server.

Topic-Schema laut Aufgabe:  <PREFIX>/<GRUPPE>/<sensor>/<messwert>
Payload: nur die Zahl, z. B. "21.5"
"""

from __future__ import annotations

import logging

import paho.mqtt.client as mqtt

from .models import Reading

log = logging.getLogger(__name__)


def build_topic(prefix: str, group_id: str, sensor: str, metric: str) -> str:
    return f"{prefix}/{group_id}/{sensor}/{metric}"


def format_payload(value: float) -> str:
    return f"{value:.1f}"


class MqttPublisher:
    def __init__(
        self,
        host: str,
        port: int,
        prefix: str,
        group_id: str,
        username: str | None = None,
        password: str | None = None,
    ) -> None:
        self._prefix = prefix
        self._group_id = group_id
        self._client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=f"smart-classroom-{group_id}"
        )
        if username:
            self._client.username_pw_set(username, password)
        self._client.on_connect = self._on_connect
        self._client.on_disconnect = self._on_disconnect
        # connect_async + loop_start: Verbindung wird im Hintergrund aufgebaut und bei Bedarf erneuert
        self._client.connect_async(host, port, keepalive=60)
        self._client.loop_start()

    def publish(self, readings: list[Reading]) -> None:
        for reading in readings:
            topic = build_topic(self._prefix, self._group_id, reading.sensor, reading.metric)
            self._client.publish(topic, payload=format_payload(reading.value), qos=1)

    def close(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()

    def _on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        log.info("MQTT verbunden (Reason-Code: %s)", reason_code)

    def _on_disconnect(self, client, userdata, flags, reason_code, properties) -> None:
        log.warning("MQTT getrennt (Reason-Code: %s) – Wiederverbindung läuft", reason_code)
