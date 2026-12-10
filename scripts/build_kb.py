#!/usr/bin/env python3
"""Check knowledge-base files and write upload-ready documents to kb/dist/.

Usage: python3 scripts/build_kb.py [--include-drafts]
Only files with status: verified are published unless --include-drafts is given.
"""
import datetime as dt
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "kb"
SRC = ROOT / "content"
OUT = ROOT / "dist"

REQUIRED = {
    "story": ["id", "title", "business_id", "foods", "language", "source", "consent", "status"],
    "place": ["id", "name", "category", "foods", "address", "walk_from_terminal_a",
              "opening_hours", "source", "consent", "last_verified", "status"],
    "topic": ["id", "title", "foods", "language", "source", "status"],
}
WORDS = {"story": (120, 320), "place": (20, 120), "topic": (80, 280)}
STALE_DAYS = 30


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None, None
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2).strip()


def check(path, meta, body, place_ids):
    problems, warnings = [], []
    if meta is None:
        return ["missing the --- header block"], []
    kind = meta.get("type")
    if kind not in REQUIRED:
        return [f"type must be one of {sorted(REQUIRED)}"], []
    for field in REQUIRED[kind]:
        if not meta.get(field):
            problems.append(f"missing field: {field}")
    if "REPLACE" in path.read_text(encoding="utf-8"):
        problems.append("still contains REPLACE placeholders")
    if meta.get("id") and path.stem != meta["id"]:
        problems.append(f"file name should be {meta['id']}.md")
    n = len(body.split())
    lo, hi = WORDS[kind]
    if not lo <= n <= hi:
        warnings.append(f"body is {n} words (aim for {lo}-{hi})")
    if re.search(r"https?://|^\s*[-*|]", body, re.M):
        warnings.append("body has URLs, bullets or tables; these read badly aloud")
    if kind == "story" and meta.get("business_id") not in place_ids and meta.get("business_id") != "none":
        warnings.append(f"business_id {meta.get('business_id')} has no place file")
    if kind == "place":
        try:
            age = (dt.date.today() - dt.date.fromisoformat(meta["last_verified"])).days
            if age > STALE_DAYS:
                warnings.append(f"facts last verified {age} days ago")
        except (KeyError, ValueError):
            problems.append("last_verified must be a date like 2026-12-10")
    return problems, warnings


def render(meta, body, places):
    """Turn a file into a self-contained document. Facts go into plain sentences
    so the retrieved chunk carries them even without the header."""
    kind = meta["type"]
    if kind == "place":
        lines = [f"# {meta['name']} ({meta.get('category', '')}, {meta.get('neighbourhood', 'Piraeus')})", "",
                 body, "",
                 f"Address: {meta['address']}.",
                 f"Walking time from cruise terminal A: {meta.get('walk_from_terminal_a')}; "
                 f"terminal B: {meta.get('walk_from_terminal_b', 'unknown')}; "
                 f"terminal C: {meta.get('walk_from_terminal_c', 'unknown')}.",
                 f"Opening hours: {meta['opening_hours']}. (Last verified {meta['last_verified']}.)",
                 f"Known for: {meta['foods']}. Dietary: {meta.get('dietary', 'ask staff')}.",
                 f"Payment: {meta.get('payment', 'ask staff')}. Accessibility: {meta.get('accessibility', 'unknown')}."]
        if meta.get("offer") and meta["offer"].lower() != "none":
            lines.append(f"Visitor offer: {meta['offer']}.")
        if meta.get("supplies_ship", "no").lower() == "yes":
            lines.append("Their products are also sold in the ship's shop.")
        return "\n".join(lines) + "\n"
    head = f"# {meta['title']}"
    tail = [f"Foods: {meta['foods']}."]
    place = places.get(meta.get("business_id"))
    if place:
        tail.append(f"Where to find it: {place['name']}, {place['address']} "
                    f"({place.get('walk_from_terminal_a')} walk from cruise terminal A).")
    return f"{head}\n\n{body}\n\n" + "\n".join(tail) + "\n"


def main():
    include_drafts = "--include-drafts" in sys.argv
    files = sorted(p for p in SRC.rglob("*.md"))
    parsed = {p: parse(p) for p in files}
    places = {m["id"]: m for m, _ in parsed.values() if m and m.get("type") == "place" and m.get("id")}

    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.md"):
        old.unlink()

    published, skipped = 0, 0
    for path, (meta, body) in parsed.items():
        rel = path.relative_to(ROOT)
        problems, warnings = check(path, meta, body, places)
        if meta and meta.get("status") != "verified" and not include_drafts:
            problems.append(f"status is '{meta.get('status')}', not verified")
        for w in warnings:
            print(f"  warn  {rel}: {w}")
        if problems:
            skipped += 1
            for pr in problems:
                print(f"  SKIP  {rel}: {pr}")
            continue
        (OUT / f"{meta['id']}.md").write_text(render(meta, body, places), encoding="utf-8")
        published += 1

    print(f"\n{published} published to {OUT.relative_to(ROOT.parent)}, {skipped} skipped.")


if __name__ == "__main__":
    main()
