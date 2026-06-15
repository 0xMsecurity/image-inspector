from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import ExifTags, Image

from .models import MetadataReport

GPS_INFO_TAG = next(k for k, v in ExifTags.TAGS.items() if v == "GPSInfo")
GPS_TAGS = ExifTags.GPSTAGS


def _rational_to_float(value: Any) -> float:
    try:
        return float(value)
    except Exception:
        if isinstance(value, tuple) and len(value) == 2 and value[1] != 0:
            return value[0] / value[1]
        raise


def _dms_to_decimal(values: Any, ref: str | None) -> float | None:
    if not values or not ref:
        return None
    try:
        degrees = _rational_to_float(values[0])
        minutes = _rational_to_float(values[1])
        seconds = _rational_to_float(values[2])
        decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
        if ref.upper() in {"S", "W"}:
            decimal *= -1
        return decimal
    except Exception:
        return None


def _parse_exif_gps(exif_data: dict[int, Any], exif: Any) -> tuple[float | None, float | None]:
    gps = exif_data.get(GPS_INFO_TAG)
    if isinstance(gps, dict):
        decoded = {GPS_TAGS.get(key, key): value for key, value in gps.items()}
        lat = _dms_to_decimal(decoded.get("GPSLatitude"), decoded.get("GPSLatitudeRef"))
        lon = _dms_to_decimal(decoded.get("GPSLongitude"), decoded.get("GPSLongitudeRef"))
        return lat, lon
    try:
        gps_ifd = exif.get_ifd(GPS_INFO_TAG)
    except Exception:
        gps_ifd = None
    if not gps_ifd:
        return None, None
    decoded = {GPS_TAGS.get(key, key): value for key, value in gps_ifd.items()}
    lat = _dms_to_decimal(decoded.get("GPSLatitude"), decoded.get("GPSLatitudeRef"))
    lon = _dms_to_decimal(decoded.get("GPSLongitude"), decoded.get("GPSLongitudeRef"))
    return lat, lon


def _parse_xmp_lat_lon(xmp_bytes: bytes | None) -> tuple[float | None, float | None]:
    if not xmp_bytes:
        return None, None
    try:
        root = ET.fromstring(xmp_bytes.decode("utf-8", errors="ignore"))
    except ET.ParseError:
        return None, None

    namespace = {
        "exif": "http://ns.adobe.com/exif/1.0/",
    }
    lat_text = root.findtext(".//exif:GPSLatitude", namespaces=namespace)
    lon_text = root.findtext(".//exif:GPSLongitude", namespaces=namespace)

    def parse_xmp_coord(text: str | None) -> float | None:
        if not text:
            return None
        text = text.strip()
        try:
            numeric = text[:-1]
            ref = text[-1].upper()
            parts = numeric.split(",")
            if len(parts) != 2:
                return None
            degrees = float(parts[0])
            minutes = float(parts[1])
            decimal = degrees + (minutes / 60.0)
            if ref in {"S", "W"}:
                decimal *= -1
            return decimal
        except Exception:
            return None

    return parse_xmp_coord(lat_text), parse_xmp_coord(lon_text)


def extract_metadata(path: str | Path) -> MetadataReport:
    image_path = Path(path)
    with Image.open(image_path) as image:
        exif = image.getexif()
        exif_data = dict(exif.items())
        lat, lon = _parse_exif_gps(exif_data, exif)
        if lat is None or lon is None:
            xmp_lat, xmp_lon = _parse_xmp_lat_lon(image.info.get("xmp"))
            lat = lat if lat is not None else xmp_lat
            lon = lon if lon is not None else xmp_lon

        tags_by_name = {ExifTags.TAGS.get(k, k): v for k, v in exif_data.items()}
        report = MetadataReport(
            file_name=image_path.name,
            file_format=image.format or "Unknown",
            width=image.width,
            height=image.height,
            gps_latitude=lat,
            gps_longitude=lon,
            camera_make=_clean_value(tags_by_name.get("Make")),
            camera_model=_clean_value(tags_by_name.get("Model")),
            datetime_original=_clean_value(tags_by_name.get("DateTimeOriginal") or tags_by_name.get("DateTime")),
            software=_clean_value(tags_by_name.get("Software")),
            extra={},
        )

        for extra_key in ["Artist", "Copyright", "HostComputer"]:
            value = _clean_value(tags_by_name.get(extra_key))
            if value:
                report.extra[extra_key] = value

        if image.info.get("dpi"):
            report.extra["DPI"] = image.info["dpi"]
        if image.info.get("jfif_version"):
            report.extra["JFIFVersion"] = image.info["jfif_version"]
        if image.info.get("icc_profile"):
            report.extra["ICCProfile"] = "Present"
        if image.info.get("xmp"):
            report.extra["XMP"] = "Present"

        return report


def _clean_value(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    value = str(value).strip()
    return value or None
