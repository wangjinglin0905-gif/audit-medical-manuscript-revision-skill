from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

from lxml import etree


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def paragraph_text(element: etree._Element) -> str:
    parts: list[str] = []
    for node in element.xpath(".//w:t | .//w:delText | .//w:tab | .//w:br", namespaces=NS):
        local = etree.QName(node).localname
        if local == "tab":
            parts.append("\t")
        elif local == "br":
            parts.append("\n")
        else:
            parts.append(node.text or "")
    return "".join(parts).strip()


def paragraph_style(element: etree._Element) -> str:
    values = element.xpath("./w:pPr/w:pStyle/@w:val", namespaces=NS)
    return values[0] if values else ""


def relationship_map(archive: zipfile.ZipFile) -> dict[str, str]:
    rel_path = "word/_rels/document.xml.rels"
    if rel_path not in archive.namelist():
        return {}
    root = etree.fromstring(archive.read(rel_path))
    return {
        node.get("Id", ""): node.get("Target", "")
        for node in root.xpath("./pr:Relationship", namespaces=NS)
    }


def extract_comments(archive: zipfile.ZipFile) -> list[dict[str, str]]:
    if "word/comments.xml" not in archive.namelist():
        return []
    root = etree.fromstring(archive.read("word/comments.xml"))
    comments = []
    for node in root.xpath("./w:comment", namespaces=NS):
        comments.append(
            {
                "id": node.get(f"{{{NS['w']}}}id", ""),
                "author": node.get(f"{{{NS['w']}}}author", ""),
                "date": node.get(f"{{{NS['w']}}}date", ""),
                "text": paragraph_text(node),
            }
        )
    return comments


def extract_docx(path: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        document = etree.fromstring(archive.read("word/document.xml"))
        rels = relationship_map(archive)
        body = document.find("w:body", namespaces=NS)
        records: list[dict] = []
        table_index = 0
        paragraph_index = 0

        for child in body:
            local = etree.QName(child).localname
            if local == "p":
                paragraph_index += 1
                records.append(
                    {
                        "kind": "paragraph",
                        "id": f"P{paragraph_index:04d}",
                        "style": paragraph_style(child),
                        "text": paragraph_text(child),
                        "inserted_runs": len(child.xpath(".//w:ins", namespaces=NS)),
                        "deleted_runs": len(child.xpath(".//w:del", namespaces=NS)),
                        "image_rel_ids": child.xpath(".//@r:embed", namespaces=NS),
                    }
                )
            elif local == "tbl":
                table_index += 1
                rows = []
                for row_index, row in enumerate(child.xpath("./w:tr", namespaces=NS), start=1):
                    cells = []
                    for cell_index, cell in enumerate(row.xpath("./w:tc", namespaces=NS), start=1):
                        cells.append(
                            {
                                "cell": f"T{table_index}R{row_index}C{cell_index}",
                                "text": "\n".join(
                                    filter(None, (paragraph_text(p) for p in cell.xpath("./w:p", namespaces=NS)))
                                ),
                            }
                        )
                    rows.append(cells)
                records.append({"kind": "table", "id": f"T{table_index}", "rows": rows})

        media = []
        for name in sorted(n for n in archive.namelist() if n.startswith("word/media/")):
            data = archive.read(name)
            media.append({"name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})

        used_rel_ids = [rid for r in records if r["kind"] == "paragraph" for rid in r["image_rel_ids"]]
        used_targets = [rels.get(rid, "") for rid in used_rel_ids]
        comments = extract_comments(archive)
        tracked = {
            "insertions": len(document.xpath(".//w:ins", namespaces=NS)),
            "deletions": len(document.xpath(".//w:del", namespaces=NS)),
            "moves_to": len(document.xpath(".//w:moveTo", namespaces=NS)),
            "moves_from": len(document.xpath(".//w:moveFrom", namespaces=NS)),
        }

    markdown_lines = [f"# {path.name}", ""]
    for record in records:
        if record["kind"] == "paragraph":
            flags = []
            if record["style"]:
                flags.append(f"style={record['style']}")
            if record["inserted_runs"] or record["deleted_runs"]:
                flags.append(f"ins={record['inserted_runs']},del={record['deleted_runs']}")
            suffix = f" ({'; '.join(flags)})" if flags else ""
            markdown_lines.append(f"[{record['id']}]{suffix} {record['text']}")
        else:
            markdown_lines.extend(["", f"## [{record['id']}] Table", ""])
            for row in record["rows"]:
                markdown_lines.append(" | ".join(f"[{cell['cell']}] {cell['text']}" for cell in row))
            markdown_lines.append("")

    refs_started = False
    refs_seen = False
    references = []
    for record in records:
        if record["kind"] != "paragraph":
            continue
        text = record["text"].strip()
        if re.fullmatch(r"参考文献[：:]?", text):
            refs_started = True
            continue
        if refs_started and text:
            match = re.match(r"^\[(\d+)\]\s*", text)
            if match:
                refs_seen = True
                references.append({"id": record["id"], "number": int(match.group(1)), "text": text})
            elif refs_seen:
                break

    stem = path.stem
    (out_dir / f"{stem}.extracted.md").write_text("\n".join(markdown_lines), encoding="utf-8")
    result = {
        "path": str(path),
        "size": path.stat().st_size,
        "sha256": sha256(path),
        "records": records,
        "references": references,
        "comments": comments,
        "tracked_changes": tracked,
        "media": media,
        "used_image_relationships": [{"id": rid, "target": rels.get(rid, "")} for rid in used_rel_ids],
        "unreferenced_media": [m for m in media if m["name"].split("word/")[-1] not in used_targets],
    }
    (out_dir / f"{stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = []
    for input_path in args.inputs:
        result = extract_docx(input_path, args.out_dir)
        summary.append(
            {
                "file": input_path.name,
                "sha256": result["sha256"],
                "paragraphs": sum(r["kind"] == "paragraph" for r in result["records"]),
                "tables": sum(r["kind"] == "table" for r in result["records"]),
                "references": len(result["references"]),
                "comments": len(result["comments"]),
                "tracked_changes": result["tracked_changes"],
                "media": len(result["media"]),
                "unreferenced_media": len(result["unreferenced_media"]),
            }
        )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
