#!/usr/bin/env python3
"""Repair common Pandoc DOCX package issues for the book build."""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

CONTENT_TYPES_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def add_png_default(xml_bytes: bytes) -> tuple[bytes, bool]:
    ET.register_namespace("", CONTENT_TYPES_NS)
    root = ET.fromstring(xml_bytes)
    default_tag = f"{{{CONTENT_TYPES_NS}}}Default"
    has_png = any(
        child.tag == default_tag and child.attrib.get("Extension") == "png"
        for child in root
    )
    if has_png:
        return xml_bytes, False
    png_default = ET.Element(
        default_tag,
        {"Extension": "png", "ContentType": "image/png"},
    )
    insert_at = next(
        (index + 1 for index, child in enumerate(root) if child.tag == default_tag),
        0,
    )
    root.insert(insert_at, png_default)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), True


def reorder_source_code_shading(xml_bytes: bytes) -> tuple[bytes, int]:
    ET.register_namespace("w", W_NS)
    root = ET.fromstring(xml_bytes)
    changed = 0
    for ppr in root.findall(f".//{{{W_NS}}}pPr"):
        children = list(ppr)
        word_wrap = next((child for child in children if child.tag == f"{{{W_NS}}}wordWrap"), None)
        shd = next((child for child in children if child.tag == f"{{{W_NS}}}shd"), None)
        if word_wrap is None or shd is None:
            continue
        children = list(ppr)
        if children.index(shd) < children.index(word_wrap):
            continue
        ppr.remove(shd)
        children = list(ppr)
        word_wrap_index = children.index(word_wrap)
        ppr.insert(word_wrap_index, shd)
        changed += 1
    if not changed:
        return xml_bytes, 0
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), changed


def rewrite_zip(docx_path: Path, replacements: dict[str, bytes]) -> None:
    with zipfile.ZipFile(docx_path, "r") as zin:
        infos = zin.infolist()
        payload = {info.filename: zin.read(info.filename) for info in infos}

    payload.update(replacements)

    with zipfile.ZipFile(docx_path, "w") as zout:
        for info in infos:
            data = payload[info.filename]
            new_info = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            new_info.compress_type = info.compress_type
            new_info.comment = info.comment
            new_info.extra = info.extra
            new_info.internal_attr = info.internal_attr
            new_info.external_attr = info.external_attr
            new_info.create_system = info.create_system
            new_info.flag_bits = info.flag_bits
            new_info.volume = info.volume
            zout.writestr(new_info, data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("docx", type=Path)
    args = parser.parse_args(argv)

    docx_path = args.docx.resolve()
    with zipfile.ZipFile(docx_path, "r") as zf:
        content_types = zf.read("[Content_Types].xml")
        styles = zf.read("word/styles.xml")

    fixed_content_types, added_png_default = add_png_default(content_types)
    fixed_styles, shading_moves = reorder_source_code_shading(styles)

    replacements = {}
    if added_png_default:
        replacements["[Content_Types].xml"] = fixed_content_types
    if shading_moves:
        replacements["word/styles.xml"] = fixed_styles

    if replacements:
        rewrite_zip(docx_path, replacements)

    print(
        f"png_default_added={str(added_png_default).lower()} "
        f"source_code_shading_reordered={shading_moves}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
