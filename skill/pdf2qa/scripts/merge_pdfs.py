#!/usr/bin/env python3
"""Merge all PDF files in a folder into a single PDF. Standalone, requires pypdf only.

Examples:
    python merge_pdfs.py --input-dir pdf -o dataset.pdf
    python merge_pdfs.py --input-dir pdf --sort mtime --overwrite
"""

import argparse
import sys
import time
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
    from pypdf.errors import PdfReadError
except ImportError as exc:
    sys.exit(f"[ERROR] Missing dependency: {exc.name}. Install with: pip install pypdf==6.13.1")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge PDF files from a folder into one PDF.")
    parser.add_argument("--input-dir", type=Path, default=Path("pdf"),
                        help="Folder to scan for PDF files (default: ./pdf)")
    parser.add_argument("-o", "--output", type=Path, default=Path("dataset.pdf"),
                        help="Output PDF file (default: dataset.pdf)")
    parser.add_argument("--sort", choices=["name", "mtime"], default="name",
                        help="Merge order: by file name or modification time (default: name)")
    parser.add_argument("--overwrite", action="store_true",
                        help="Overwrite the output file if it already exists.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    folder = args.input_dir.resolve()
    output = args.output.resolve()

    if not folder.is_dir():
        print(f"[ERROR] Input folder not found: {folder}")
        return 1
    if output.exists() and not args.overwrite:
        print(f"[ERROR] Output file already exists: {output}. Use --overwrite to replace it.")
        return 1

    pdf_files = sorted(
        (p for p in folder.glob("*.pdf") if p.resolve() != output),
        key=(lambda p: p.name.lower()) if args.sort == "name" else (lambda p: p.stat().st_mtime),
    )
    if not pdf_files:
        print(f"[ERROR] No PDF files found in: {folder}")
        return 1

    print(f"[INFO] Found {len(pdf_files)} PDF files in {folder} (sort: {args.sort})")
    writer = PdfWriter()
    merged: list[tuple[str, int]] = []
    errors: list[tuple[str, str]] = []
    total_pages = 0

    for pdf_path in pdf_files:
        try:
            reader = PdfReader(str(pdf_path), strict=False)
            pages = len(reader.pages)
            writer.append(reader)
            total_pages += pages
            merged.append((pdf_path.name, pages))
            print(f"[INFO] Added '{pdf_path.name}' ({pages} pages)")
        except PdfReadError as exc:
            errors.append((pdf_path.name, f"Corrupted PDF: {exc}"))
            print(f"[WARN] Skipped '{pdf_path.name}': corrupted PDF ({exc})")
        except Exception as exc:  # keep going if one file fails
            errors.append((pdf_path.name, str(exc)))
            print(f"[WARN] Skipped '{pdf_path.name}': {exc}")

    if not merged:
        print("[ERROR] No files could be merged. No output written.")
        return 1

    start = time.time()
    with open(output, "wb") as f:
        writer.write(f)
    elapsed = time.time() - start

    size_mb = output.stat().st_size / (1024 * 1024)
    print("-" * 55)
    print(f"Files merged : {len(merged)}")
    print(f"Total pages  : {total_pages}")
    print(f"Write time   : {elapsed:.1f}s")
    print(f"Output       : {output} ({size_mb:.1f} MB)")
    if errors:
        print(f"Files with errors ({len(errors)}):")
        for name, reason in errors:
            print(f"  - {name}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
