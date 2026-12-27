from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

_REQUIRED_FIELDS = ("id", "path", "creator", "license", "attribution")
_MARKDOWN_SPECIAL = re.compile(r"([\\`*_{}\[\]()#+.!|>~-])")


class ManifestError(ValueError):
    """Raised when a media credit manifest is invalid."""


def load_manifest(path: Path) -> dict[str, object]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError(f"Cannot read manifest {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ManifestError("Manifest root must be a JSON object.")
    return data


def validate_manifest(
    data: dict[str, object], *, root: Path | None = None, check_files: bool = False
) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1.")

    assets = data.get("assets")
    if not isinstance(assets, list):
        return errors + ["assets must be a list."]

    seen_ids: set[str] = set()
    base = root.resolve() if root is not None else None
    for index, asset in enumerate(assets):
        prefix = f"assets[{index}]"
        if not isinstance(asset, dict):
            errors.append(f"{prefix} must be an object.")
            continue

        for field in _REQUIRED_FIELDS:
            value = asset.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} is required.")

        asset_id = asset.get("id")
        if isinstance(asset_id, str) and asset_id.strip():
            if asset_id in seen_ids:
                errors.append(f"{prefix}.id duplicates {asset_id!r}.")
            seen_ids.add(asset_id)

        source_url = asset.get("source_url")
        if source_url:
            if not isinstance(source_url, str):
                errors.append(f"{prefix}.source_url must be a URL string.")
            else:
                parsed = urlsplit(source_url)
                if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                    errors.append(f"{prefix}.source_url must use http or https.")

        relative_path = asset.get("path")
        if isinstance(relative_path, str) and relative_path.strip():
            file_path = Path(relative_path)
            if file_path.is_absolute() or ".." in file_path.parts:
                errors.append(f"{prefix}.path must be relative and stay within the project.")
            elif check_files:
                if base is None:
                    errors.append("A root directory is required when check_files is enabled.")
                else:
                    resolved = (base / file_path).resolve()
                    if not resolved.is_relative_to(base):
                        errors.append(f"{prefix}.path resolves outside the project.")
                    elif not resolved.is_file():
                        errors.append(f"{prefix}.path does not point to an existing file.")
    return errors


def _escape_markdown(value: str) -> str:
    single_line = " ".join(value.splitlines()).strip()
    return _MARKDOWN_SPECIAL.sub(r"\\\1", single_line)


def export_credits(data: dict[str, object]) -> str:
    errors = validate_manifest(data)
    if errors:
        raise ManifestError("\n".join(errors))

    assets = data["assets"]
    lines = ["# Media credits", "", "Credits recorded in the project manifest:", ""]
    for asset in assets:
        assert isinstance(asset, dict)
        lines.extend(
            [
                f"- **Asset:** `{_escape_markdown(str(asset['id']))}`",
                f"  - File: `{_escape_markdown(str(asset['path']))}`",
                f"  - Creator: {_escape_markdown(str(asset['creator']))}",
                f"  - License: {_escape_markdown(str(asset['license']))}",
                f"  - Attribution: {_escape_markdown(str(asset['attribution']))}",
            ]
        )
        source_url = asset.get("source_url")
        if isinstance(source_url, str) and source_url.strip():
            lines.append(f"  - Source: {_escape_markdown(source_url)}")
    return "\n".join(lines) + "\n"
