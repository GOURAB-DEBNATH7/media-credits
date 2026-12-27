from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import ManifestError, export_credits, load_manifest, validate_manifest

_TEMPLATE = {"schema_version": 1, "assets": []}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track media provenance and export attribution.")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Create an empty manifest template.")
    init.add_argument("manifest", type=Path)
    init.add_argument("--force", action="store_true", help="Replace an existing manifest.")

    validate = commands.add_parser("validate", help="Check manifest fields and optionally asset files.")
    validate.add_argument("manifest", type=Path)
    validate.add_argument("--check-files", action="store_true")

    export = commands.add_parser("export", help="Export an attribution Markdown file.")
    export.add_argument("manifest", type=Path)
    export.add_argument("--output", type=Path, default=Path("CREDITS.md"))
    export.add_argument("--force", action="store_true", help="Replace an existing output file.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "init":
            if args.manifest.exists() and not args.force:
                raise ManifestError(f"{args.manifest} already exists; pass --force to replace it.")
            args.manifest.parent.mkdir(parents=True, exist_ok=True)
            args.manifest.write_text(json.dumps(_TEMPLATE, indent=2) + "\n", encoding="utf-8")
            print(f"Created {args.manifest}")
            return 0

        data = load_manifest(args.manifest)
        errors = validate_manifest(
            data,
            root=args.manifest.parent,
            check_files=args.command == "validate" and args.check_files,
        )
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1

        if args.command == "validate":
            print(f"Valid manifest: {len(data['assets'])} asset(s)")
            return 0

        if args.output.exists() and not args.force:
            raise ManifestError(f"{args.output} already exists; pass --force to replace it.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(export_credits(data), encoding="utf-8")
        print(f"Created {args.output}")
        return 0
    except (ManifestError, OSError) as exc:
        print(f"media-credits: {exc}", file=sys.stderr)
        return 2
