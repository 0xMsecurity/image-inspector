from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class MetadataReport:
    file_name: str
    file_format: str
    width: int
    height: int
    gps_latitude: float | None = None
    gps_longitude: float | None = None
    camera_make: str | None = None
    camera_model: str | None = None
    datetime_original: str | None = None
    software: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_text(self) -> str:
        lines = [
            f"File: {self.file_name}",
            f"Format: {self.file_format}",
            f"Dimensions: {self.width}x{self.height}",
            f"Lat/Lon: {self._fmt_coord(self.gps_latitude)} / {self._fmt_coord(self.gps_longitude)}",
            f"Device: {self._fmt_device()}",
            f"Date: {self.datetime_original or 'Not found'}",
            f"Software: {self.software or 'Not found'}",
        ]
        if self.extra:
            lines.append("Extra:")
            for key, value in self.extra.items():
                lines.append(f"  - {key}: {value}")
        return "\n".join(lines)

    @staticmethod
    def _fmt_coord(value: float | None) -> str:
        return f"{value:.8f}" if value is not None else "Not found"

    def _fmt_device(self) -> str:
        device = " ".join(part for part in [self.camera_make, self.camera_model] if part)
        return device if device else "Not found"


@dataclass(slots=True)
class StegoReport:
    file_name: str
    found: bool
    method: str
    hidden_data: str | None = None
    notes: list[str] = field(default_factory=list)

    def to_text(self) -> str:
        if self.found and self.hidden_data:
            return self.hidden_data.strip() + "\n"
        lines = [
            f"File: {self.file_name}",
            "Hidden data: Not found",
            f"Method: {self.method}",
        ]
        if self.notes:
            lines.append("Notes:")
            lines.extend(f"- {note}" for note in self.notes)
        return "\n".join(lines) + "\n"


@dataclass(slots=True)
class CliResult:
    success: bool
    report_text: str
    output_path: Path | None = None
