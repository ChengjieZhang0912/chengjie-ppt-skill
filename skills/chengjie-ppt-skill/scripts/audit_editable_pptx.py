#!/usr/bin/env python3
"""Audit object-level editability signals in a PPTX file."""
import argparse
import html
import json
import re
import zipfile
from pathlib import Path


EMU_PER_INCH = 914400


def read_text(block):
    return "".join(html.unescape(t) for t in re.findall(r"<a:t>(.*?)</a:t>", block, re.S)).strip()


def parse_slide_size(zip_file):
    try:
        presentation = zip_file.read("ppt/presentation.xml").decode("utf-8", errors="replace")
    except KeyError:
        return 13.333 * EMU_PER_INCH, 7.5 * EMU_PER_INCH
    match = re.search(r"<p:sldSz[^>]*cx=\"(\d+)\"[^>]*cy=\"(\d+)\"", presentation)
    if not match:
        return 13.333 * EMU_PER_INCH, 7.5 * EMU_PER_INCH
    return int(match.group(1)), int(match.group(2))


def parse_pic_box(block):
    name = re.search(r"<p:cNvPr id=\"(\d+)\" name=\"([^\"]*)\"", block)
    off = re.search(r"<a:off x=\"(-?\d+)\" y=\"(-?\d+)\"/>", block)
    ext = re.search(r"<a:ext cx=\"(\d+)\" cy=\"(\d+)\"/>", block)
    if not off or not ext:
        return None
    return {
        "id": name.group(1) if name else None,
        "name": html.unescape(name.group(2)) if name else "",
        "x": int(off.group(1)),
        "y": int(off.group(2)),
        "cx": int(ext.group(1)),
        "cy": int(ext.group(2)),
    }


def audit_pptx(path):
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        slide_w, slide_h = parse_slide_size(z)
        slide_names = sorted(
            (name for name in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
            key=lambda name: int(re.search(r"slide(\d+)\.xml", name).group(1)),
        )
        media = [name for name in z.namelist() if name.startswith("ppt/media/")]
        slides = []
        for idx, slide_name in enumerate(slide_names, start=1):
            xml = z.read(slide_name).decode("utf-8", errors="replace")
            sp_blocks = re.findall(r"<p:sp>(.*?)</p:sp>", xml, re.S)
            pic_blocks = re.findall(r"<p:pic>(.*?)</p:pic>", xml, re.S)
            text_boxes = 0
            native_shapes = 0
            text_chars = 0
            for block in sp_blocks:
                text = read_text(block)
                if text:
                    text_boxes += 1
                    text_chars += len(text)
                else:
                    native_shapes += 1
            near_full_slide_images = []
            for block in pic_blocks:
                box = parse_pic_box(block)
                if not box:
                    continue
                if box["cx"] >= slide_w * 0.9 and box["cy"] >= slide_h * 0.9:
                    near_full_slide_images.append(box)
            slides.append(
                {
                    "slide": idx,
                    "text_boxes": text_boxes,
                    "native_shapes": native_shapes,
                    "image_objects": len(pic_blocks),
                    "text_chars": text_chars,
                    "near_full_slide_images": near_full_slide_images,
                }
            )
    totals = {
        "text_boxes": sum(slide["text_boxes"] for slide in slides),
        "native_shapes": sum(slide["native_shapes"] for slide in slides),
        "image_objects": sum(slide["image_objects"] for slide in slides),
        "near_full_slide_images": sum(len(slide["near_full_slide_images"]) for slide in slides),
    }
    return {
        "pptx": str(path),
        "slides": len(slides),
        "media_count": len(media),
        "totals": totals,
        "slide_details": slides,
        "passed_no_full_slide_image_check": totals["near_full_slide_images"] == 0,
    }


def main():
    parser = argparse.ArgumentParser(description="Audit editable PPTX object counts and full-slide image risk.")
    parser.add_argument("pptx")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()
    result = audit_pptx(args.pptx)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.json_path:
        out = Path(args.json_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
