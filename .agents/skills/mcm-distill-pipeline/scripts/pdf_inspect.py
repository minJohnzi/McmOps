#!/usr/bin/env python3
"""McmOps Distillation PDF Inspection & Asset Extraction Helper.

Uses PyMuPDF (`pymupdf`) to support offline paper distillation:
  - scan:           Inventory raw problem folders & detect scanned vs text PDFs.
  - page-map:       Per-page char/image/vector-drawing density map to prevent
                    missing formula screenshots, vector plots, or dense tables.
  - extract-text:   Dump page-anchored plain text for fast TOC/page locating.
  - render-pages:   Render specific PDF pages to PNGs for multimodal visual review.
  - extract-images: Extract embedded raster images above a minimum pixel threshold.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError as exc:  # pragma: no cover
    sys.stderr.write(
        "ERROR: `pymupdf` is required. Install with `pip install pymupdf`.\n"
    )
    raise SystemExit(1) from exc


def parse_pages(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page specification like '1,3,5-8' into sorted 1-based list."""
    pages: set[int] = set()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start_s, end_s = chunk.split("-", 1)
            start, end = int(start_s), int(end_s)
            if start > end:
                start, end = end, start
            for p in range(max(1, start), min(total_pages, end) + 1):
                pages.add(p)
        else:
            p = int(chunk)
            if 1 <= p <= total_pages:
                pages.add(p)
    return sorted(pages)


def compress_page_ranges(pages: list[int]) -> str:
    """Compress sorted 1-based page numbers like [1,2,3,7,9,10] -> '1-3,7,9-10'."""
    if not pages:
        return ""
    ranges: list[str] = []
    start = prev = pages[0]
    for p in pages[1:]:
        if p == prev + 1:
            prev = p
        else:
            ranges.append(f"{start}-{prev}" if start != prev else str(start))
            start = prev = p
    ranges.append(f"{start}-{prev}" if start != prev else str(start))
    return ",".join(ranges)


def inspect_pdf(pdf_path: Path) -> dict:
    """Return page count, size, and whether text layer is present."""
    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        sample_pages = min(page_count, 5)
        chars = sum(len(doc[i].get_text("text").strip()) for i in range(sample_pages))
        avg_chars = chars / sample_pages if sample_pages else 0.0
        kind = "TEXT" if avg_chars >= 80 else "LIKELY_SCANNED"
        return {
            "path": pdf_path,
            "pages": page_count,
            "size_mb": pdf_path.stat().st_size / (1024 * 1024),
            "avg_chars_first5": round(avg_chars, 1),
            "kind": kind,
        }


def first_line_hint(text: str, max_len: int = 38) -> str:
    """Extract a clean single-line snippet from the top of a page."""
    for raw_line in text.splitlines():
        clean = re.sub(r"\s+", " ", raw_line).strip()
        if clean:
            return clean[:max_len] + ("..." if len(clean) > max_len else "")
    return "(no text)"


def cmd_scan(args: argparse.Namespace) -> int:
    root = Path(args.target)
    if not root.exists():
        sys.stderr.write(f"ERROR: Path not found: {root}\n")
        return 1

    pdfs = [root] if root.is_file() else sorted(root.rglob("*.pdf"))
    if not pdfs:
        print(f"No PDF files found under {root}")
        return 0

    print(f"Found {len(pdfs)} PDF(s) under {root}:\n")
    print(f"{'Relative Path':<48} {'Pages':>5} {'MB':>6} {'AvgChars':>9} {'Type':<14}")
    print("-" * 88)
    for pdf in pdfs:
        info = inspect_pdf(pdf)
        rel = str(pdf.relative_to(root)) if root.is_dir() else pdf.name
        print(
            f"{rel:<48} {info['pages']:>5} {info['size_mb']:>6.2f} "
            f"{info['avg_chars_first5']:>9.1f} {info['kind']:<14}"
        )
    return 0


def cmd_page_map(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        sys.stderr.write(f"ERROR: PDF not found: {pdf_path}\n")
        return 1

    flagged_pages: list[int] = []
    with pymupdf.open(pdf_path) as doc:
        total = len(doc)
        print(f"Page Map: {pdf_path.name} ({total} pages)\n")
        print(
            f"{'Page':>4} {'Chars':>6} {'Imgs':>5} {'VecDraw':>8} "
            f"{'Flags':<20} {'Top Line Hint'}"
        )
        print("-" * 96)
        for idx in range(total):
            p = idx + 1
            page = doc[idx]
            text = page.get_text("text").strip()
            chars = len(text)
            imgs = len(page.get_images(full=True))
            draw_objs = page.get_drawings()
            drawings = sum(len(d.get("items", [])) for d in draw_objs)

            flags: list[str] = []
            if chars < 80 and (imgs >= 1 or drawings >= 10):
                flags.append("SCANNED?")
            if imgs >= 1:
                flags.append("RASTER_IMG")
            if drawings >= args.draw_threshold:
                flags.append("VECTOR_FIG/TBL")
            elif drawings >= max(12, args.draw_threshold // 3):
                flags.append("TABLE/LINES")

            if flags:
                flagged_pages.append(p)

            flag_str = ",".join(flags) if flags else "-"
            hint = first_line_hint(text)
            print(
                f"{p:>4} {chars:>6} {imgs:>5} {drawings:>8} "
                f"{flag_str:<20} {hint}"
            )

    print("\nSuggested visual-inspection pages (contains images/vector figs/tables):")
    if flagged_pages:
        print(f"  --pages {compress_page_ranges(flagged_pages)}")
    else:
        print("  (none auto-flagged; inspect formula/summary pages manually)")
    return 0


def _ocr_page(page: pymupdf.Page, ocr_engine: object, dpi: int) -> str:
    """Render a rasterized PDF page and run RapidOCR while filtering watermark noise."""
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    res, _ = ocr_engine(pix.tobytes("png"))
    if not res:
        return ""
    clean_lines: list[str] = []
    for item in res:
        line = str(item[1]).strip() if len(item) >= 2 else ""
        if not line:
            continue
        if "数学建模老哥" in line or "微信公众号" in line:
            continue
        clean_lines.append(line)
    return "\n".join(clean_lines)


def cmd_extract_text(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    use_ocr = bool(getattr(args, "ocr", False))
    ocr_dpi = int(getattr(args, "ocr_dpi", 130))
    ocr_engine = None

    with pymupdf.open(pdf_path) as doc:
        total = len(doc)
        page_nums = (
            parse_pages(args.pages, total)
            if args.pages
            else list(range(1, total + 1))
        )
        chunks: list[str] = [
            f"# Extracted Text: {pdf_path.name} (total_pages={total})\n"
        ]
        for p in page_nums:
            page = doc[p - 1]
            text = page.get_text("text").strip()
            if use_ocr and len(text) < 40:
                if ocr_engine is None:
                    try:
                        from rapidocr_onnxruntime import RapidOCR
                    except ImportError as exc:
                        sys.stderr.write(
                            "ERROR: `--ocr` requires `rapidocr_onnxruntime` installed.\n"
                        )
                        raise SystemExit(1) from exc
                    ocr_engine = RapidOCR()
                text = _ocr_page(page, ocr_engine, ocr_dpi)
            chunks.append(f"\n===== PAGE {p} / {total} =====\n{text}\n")

    out_path.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Extracted {len(page_nums)} page(s) -> {out_path}")
    return 0


def cmd_render_pages(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.prefix or pdf_path.stem

    with pymupdf.open(pdf_path) as doc:
        total = len(doc)
        page_nums = (
            parse_pages(args.pages, total)
            if args.pages
            else list(range(1, total + 1))
        )
        zoom = args.dpi / 72.0
        matrix = pymupdf.Matrix(zoom, zoom)
        for p in page_nums:
            pix = doc[p - 1].get_pixmap(matrix=matrix, alpha=False)
            target = out_dir / f"{prefix}_p{p:02d}.png"
            pix.save(target)
            print(f"Rendered page {p}/{total} -> {target}")
    return 0


def cmd_extract_images(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.prefix or pdf_path.stem

    saved = 0
    seen_xrefs: set[int] = set()
    with pymupdf.open(pdf_path) as doc:
        total = len(doc)
        page_nums = (
            parse_pages(args.pages, total)
            if args.pages
            else list(range(1, total + 1))
        )
        for p in page_nums:
            page = doc[p - 1]
            for idx, img in enumerate(page.get_images(full=True), start=1):
                xref = img[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                base = doc.extract_image(xref)
                w, h = base.get("width", 0), base.get("height", 0)
                if min(w, h) < args.min_size:
                    continue
                ext = base.get("ext", "png")
                target = out_dir / f"{prefix}_p{p:02d}_img{idx:02d}_{w}x{h}.{ext}"
                target.write_bytes(base["image"])
                saved += 1
                print(f"Saved image -> {target}")

    print(f"Done. Extracted {saved} image(s) (min dimension >= {args.min_size}px).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="McmOps PDF inspection and visual asset extraction utility."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan PDF files and detect text vs scanned")
    p_scan.add_argument("target", help="PDF file or directory to scan recursively")
    p_scan.set_defaults(func=cmd_scan)

    p_map = sub.add_parser(
        "page-map",
        help="Inspect per-page chars, raster images, and vector drawings to flag visual pages",
    )
    p_map.add_argument("pdf", help="Input PDF path")
    p_map.add_argument(
        "--draw-threshold",
        type=int,
        default=40,
        help="Vector drawing count threshold to flag VECTOR_FIG/TBL (default 40)",
    )
    p_map.set_defaults(func=cmd_page_map)

    p_text = sub.add_parser("extract-text", help="Extract page-anchored text from PDF")
    p_text.add_argument("pdf", help="Input PDF path")
    p_text.add_argument("--out", required=True, help="Output text file path")
    p_text.add_argument("--pages", help="1-based page list/ranges, e.g. 1-5,10")
    p_text.add_argument("--ocr", action="store_true", help="Fallback to RapidOCR when page text < 40 chars")
    p_text.add_argument("--ocr-dpi", type=int, default=130, help="Render DPI for OCR fallback (default 130)")
    p_text.set_defaults(func=cmd_extract_text)

    p_render = sub.add_parser("render-pages", help="Render PDF pages to PNG images")
    p_render.add_argument("pdf", help="Input PDF path")
    p_render.add_argument("--out", required=True, help="Output directory")
    p_render.add_argument("--pages", required=True, help="1-based page list/ranges")
    p_render.add_argument("--dpi", type=int, default=200, help="Render DPI (default 200)")
    p_render.add_argument("--prefix", help="Output filename prefix")
    p_render.set_defaults(func=cmd_render_pages)

    p_imgs = sub.add_parser("extract-images", help="Extract embedded images from PDF")
    p_imgs.add_argument("pdf", help="Input PDF path")
    p_imgs.add_argument("--out", required=True, help="Output directory")
    p_imgs.add_argument("--pages", help="1-based page list/ranges")
    p_imgs.add_argument("--min-size", type=int, default=220, help="Min width/height px")
    p_imgs.add_argument("--prefix", help="Output filename prefix")
    p_imgs.set_defaults(func=cmd_extract_images)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
