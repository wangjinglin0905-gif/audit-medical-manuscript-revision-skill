from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


CITATION = re.compile(r"[\[［]([0-9,，、;；\-–—~～\s]+)[\]］]")


def expand_group(group: str) -> set[int]:
    values: set[int] = set()
    for token in re.split(r"[,，、;；\s]+", group.strip()):
        if not token:
            continue
        match = re.fullmatch(r"(\d+)\s*[-–—~～]\s*(\d+)", token)
        if match:
            start, end = map(int, match.groups())
            values.update(range(min(start, end), max(start, end) + 1))
        elif token.isdigit():
            values.add(int(token))
    return values


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit citation-reference numbering from extract_docx JSON.")
    parser.add_argument("extracted_json", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    data = json.loads(args.extracted_json.read_text(encoding="utf-8"))
    references = data.get("references", [])
    ref_numbers = [int(item["number"]) for item in references]
    reference_ids = set(ref_numbers)
    citation_ids: set[int] = set()
    first_seen: list[int] = []

    for record in data.get("records", []):
        if record.get("id") == (references[0]["id"] if references else None):
            break
        text = record.get("text", "") if record.get("kind") == "paragraph" else " ".join(
            cell.get("text", "") for row in record.get("rows", []) for cell in row
        )
        for match in CITATION.finditer(text):
            for number in sorted(expand_group(match.group(1))):
                citation_ids.add(number)
                if number not in first_seen:
                    first_seen.append(number)

    expected = list(range(1, max(ref_numbers, default=0) + 1))
    result = {
        "reference_count": len(ref_numbers),
        "citation_count": len(citation_ids),
        "reference_sequence_ok": ref_numbers == expected,
        "missing_references_for_citations": sorted(citation_ids - reference_ids),
        "uncited_references": sorted(reference_ids - citation_ids),
        "first_appearance_order": first_seen,
        "first_appearance_is_monotonic": first_seen == sorted(first_seen),
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
