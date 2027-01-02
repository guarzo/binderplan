#!/usr/bin/env python3
"""Build the owner's review checklist from published card and placement records."""

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image
import yaml

import digital_binder

BINDERS = (
    ("volume-1", "Volume I"),
    ("volume-2", "Volume II"),
    ("waifu", "Trainer Full Arts"),
    ("stamped-cards", "Stamped Cards"),
    ("emolga-masterset", "Emolga Masterset"),
    ("pikachu-30th", "Pikachu 30th Anniversary"),
    ("empoleon", "Empoleon"),
)
OUTPUT = Path("docs/card-validation-checklist.md")
PDF_OUTPUT = OUTPUT.with_suffix(".pdf")
PDF_SOURCE = Path("docs/card-validation-checklist.pdf.sha256")
COLLECTOR_NUMBER = re.compile(r"\b\d{1,3}/\d{1,3}\b")
CJK_RUN = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\u3040-\u30ff\u31f0-\u31ff\uff00-\uffef\uac00-\ud7af]+")
CARD_IMAGE_LINK = re.compile(r"(!\[[^\]]*\]\()\.\./(assets/[^)]+)(\)\{ width=16mm \})")
# A photo-confirmed owner card with provisional inclusion but no pocket in a leaf.
UNPLACED_OWNED = {"snivy-04": ("Stamped Cards", "Provisional page 8 · pocket unverified")}


def _published_route(root: Path, binder_id: str) -> bool:
    route = root / "content/gallery" / binder_id / "_index.md"
    if not route.is_file():
        return False
    content = route.read_text(encoding="utf-8")
    if content.startswith("---\n"):
        frontmatter = yaml.safe_load(content.split("---", 2)[1]) or {}
        return frontmatter.get("draft") is not True
    return True


def collect_review_items(root: Path) -> list[dict]:
    registry = digital_binder.load_registry(root / "docs/card-registry.md")
    images = digital_binder.load_yaml(root / "data/card-images.yaml")["cards"]
    items = []
    occupied_ids = set()
    published_titles = set()
    for binder_id, title in BINDERS:
        path = root / "data/binders" / f"{binder_id}.yaml"
        if binder_id in {"emolga-masterset", "pikachu-30th", "empoleon"} and not path.is_file() and not _published_route(root, binder_id):
            continue
        binder = digital_binder.load_yaml(path)
        if binder["publication_status"] != "published":
            continue
        published_titles.add(title)
        for leaf in binder["leaves"]:
            for pocket in leaf.get("pockets", []):
                card_id = pocket.get("card_id")
                if not card_id:  # Empty or unowned wanted-reference pocket.
                    continue
                occupied_ids.add(card_id)
                card, image = registry[card_id], images[card_id]
                reasons = []
                custom_piece = card_id == "empoleon-08"
                if not custom_piece and image["classification"] != "exact":
                    reasons.append(f"{image['classification']} image")
                if not custom_piece and card["confidence"] == "uncertain":
                    reasons.append("printing uncertain")
                if pocket["placement"]["status"] == "pending":
                    reasons.append("physical placement")
                if not reasons:
                    continue
                if pocket["placement"]["status"] == "pending":
                    page = f"Digital page {leaf['physical_leaf']}"
                    location = f"{page}, slot {pocket['position']} (not a physical pocket claim)"
                else:
                    page = f"Leaf {leaf['physical_leaf']}"
                    location = f"{page}, pocket {pocket['position']}"
                items.append({
                    "id": card_id, "name": card["card_name"] or card["species"],
                    "english_name": card["species"], "number": card["number"] or "", "number_basis": "",
                    "collection": title, "page": page, "location": location,
                    "image_path": image["asset_path"],
                    "reasons": reasons,
                    "tier": "priority",
                })

    for card_id, (title, location) in UNPLACED_OWNED.items():
        if title not in published_titles or card_id in occupied_ids:
            continue
        card, image = registry[card_id], images[card_id]
        items.append({
            "id": card_id, "name": card["card_name"] or card["species"],
            "english_name": card["species"], "number": card["number"] or "", "number_basis": "",
            "collection": title, "page": "Provisional page 8", "location": location,
            "image_path": image["asset_path"],
            "reasons": [f"{image['classification']} image", "stamp/edition verification", "physical placement"],
            "tier": "priority",
        })

    holding = digital_binder.load_yaml(root / "data/holding-binder.yaml")
    holding_cards = (
        (f"Photographed page {page['id']}, pocket {pocket['position']}", pocket["card"])
        for page in holding["pages"] for pocket in page["pockets"] if pocket.get("card")
    )
    top_loaders = (
        (f"Trade top loader ({entry['photo_position']}; no physical pocket)", entry["card"])
        for entry in holding["top_loaders"]
    )
    for location, card in (*holding_cards, *top_loaders):
        if card.get("retired"):
            continue
        reasons = []
        classification = card["image"]["classification"]
        if classification != "exact":
            reasons.append(f"{classification} image")
        if classification != "exact" and card["identity_confidence"] in {"medium", "limited"}:
            reasons.append("identity needs in-hand review")
        if not reasons:
            continue  # Holding 'high' is photo confidence, not a missing in-hand-review state.
        recorded_number = COLLECTOR_NUMBER.search(card["name"]) if not card.get("number") else None
        page = location.split(",", 1)[0]
        if page.startswith("Trade top loader"):
            page = "Trade top loaders"
        items.append({
            "id": card["id"], "name": card["name"],
            "english_name": card["name"].split(" — ", 1)[0],
            "number": card.get("number") or (recorded_number.group() if recorded_number else ""),
            "number_basis": "recorded label; verify" if recorded_number else "",
            "collection": "Holding binder", "page": page, "location": location,
            "image_path": card["image"]["asset_path"],
            "reasons": reasons,
            "tier": "priority",
        })
    return items


def collect_duplicate_candidates(root: Path) -> list[dict]:
    registry = digital_binder.load_registry(root / "docs/card-registry.md")
    images = digital_binder.load_yaml(root / "data/card-images.yaml")["cards"]
    pairs = digital_binder.load_registry_module().duplicate_printings(registry.values())
    return sorted(({
        "ids": (left["id"], right["id"]),
        "english_name": left["species"],
        "number": left["number"],
        "image_paths": (images[left["id"]]["asset_path"], images[right["id"]]["asset_path"]),
    } for left, right in pairs), key=lambda pair: pair["ids"])


def render_checklist(items: list[dict], pairs: list[dict]) -> str:
    lines = [
        "# Card validation checklist",
        "",
        "Printable owner review of **published, owned cards** whose image, printing, or placement still needs checking. "
        "Each card is pictured where possible and grouped by its binder page. Unchecked entries are questions, not evidence of a mistake; writing an answer does not itself change the public collection.",
        "",
        "Use the picture to find the card, answer only the listed unknowns, and write the answer in the space provided. "
        "A number taken only from a Holding display name is flagged for verification; vintage No.xxx can be a printed Pokédex number rather than a collector number. 'Not recorded' is not a new identification. "
        "Where relevant, record the printed language, set and number, edition/stamp/foil or finish, and actual pocket. "
        "Do not mark an item resolved from a catalogue image alone. Keep the completed sheet and any follow-up photos together for registry, image, and manifest updates.",
        "",
        "A card identified from the owner's scan or photograph and matched to a reviewed exact catalogue image "
        "is settled for this queue, but remains distinct from an in-hand check. Its registry confidence stays "
        "`photo`; Holding retains the scan/image evidence while removing the unresolved queue label. "
        "This checklist covers non-exact images, uncertain identities, medium/limited Holding readings without "
        "an exact match, and unverified physical placement. "
        "The two Emolga wanted reference prints are unowned and are not entries here. "
        "The provisional Stamped Snivy is queued without an invented page-eight pocket. "
        "The five Trade cards remain owned; only their separately recorded availability is authoritative. "
        "Do not edit this generated source file to record checks.",
        "",
    ]
    for tier, heading in (("priority", "Priority review"),):
        subset = [item for item in items if item["tier"] == tier]
        lines.extend((f"## {heading} ({len(subset)})", ""))
        for _, title in (*BINDERS, ("holding", "Holding binder")):
            entries = [item for item in subset if item["collection"] == title]
            if not entries:
                continue
            lines.extend((f"### {title} ({len(entries)})", ""))
            page_groups = {}
            for item in entries:
                page_groups.setdefault(item["page"], []).append(item)
            lines.extend((
                "| Card | Unknown / answer | Card | Unknown / answer |",
                "|:--:|:--|:--:|:--|",
            ))
            for page, page_entries in page_groups.items():
                cells = []
                for item in page_entries:
                    label = "Recorded" if title == "Holding binder" else "Printed"
                    printed = f" · {label}: {item['name']}" if item["name"] != item["english_name"] else ""
                    number = item["number"] or "not recorded"
                    if item["number_basis"]:
                        number += f" ({item['number_basis']})"
                    position = item["location"].split(", ", 1)[-1]
                    details = (
                        f"{item['english_name']}{printed} \\newline "
                        f"Number: {number} · {position} · `{item['id']}` \\newline "
                        f"Unknown: {', '.join(item['reasons'])}. \\newline "
                        f"Answer: __________________________"
                    )
                    image = (
                        f"![{item['english_name']}](../{item['image_path']}){{ width=16mm }}"
                        if item["image_path"]
                        else "Image unavailable"
                    )
                    cells.append((image, details))
                if cells:
                    image, details = cells[0]
                    cells[0] = (image, f"PAGE: {page} \\newline {details}")
                for index in range(0, len(cells), 2):
                    row = list(cells[index:index + 2])
                    row.extend([("", "")] * (2 - len(row)))
                    lines.append("| " + " | ".join(part for cell in row for part in cell) + " |")
            lines.append("")
    lines.extend((
        f"## Possible duplicate-printing pairs ({len(pairs)})",
        "",
        "These share recorded species, set, number and language, but can be distinct owned copies "
        "or bad catalogue matches. Check the physical cards and current placement before merging IDs or claiming a violation.",
        "",
    ))
    lines.extend((
        "| Card 1 | Card 2 | What to check |",
        "|:--:|:--:|:--|",
    ))
    for pair in pairs:
        left, right = pair["ids"]
        left_image, right_image = pair["image_paths"]
        left_label = f"![{left}](../{left_image}){{ width=16mm }}" if left_image else "Image unavailable"
        right_label = f"![{right}](../{right_image}){{ width=16mm }}" if right_image else "Image unavailable"
        lines.append(
            f"| {left_label} "
            f"| {right_label} "
            f"| English: **{pair['english_name']}** · Number: {pair['number']} \\newline "
            f"`{left}` / `{right}` \\newline "
            f"- [ ] Compare both physical copies, printing, ownership, and placement. \\newline "
            f"Answer: ________________________________________________ |"
        )
    return "\n".join(lines).rstrip() + "\n"


def pdf_source_is_current(root: Path) -> bool:
    markdown = root / OUTPUT
    pdf = root / PDF_OUTPUT
    receipt = root / PDF_SOURCE
    if not markdown.is_file() or not pdf.is_file() or not receipt.is_file():
        return False
    digest = hashlib.sha256(markdown.read_bytes()).hexdigest()
    return receipt.read_text(encoding="ascii") == digest + "\n" and pdf.read_bytes().startswith(b"%PDF-")


def build_pdf(root: Path) -> None:
    for command in ("pandoc", "xelatex"):
        if not shutil.which(command):
            raise RuntimeError(f"{command} is required to regenerate {PDF_OUTPUT}")
    markdown = (root / OUTPUT).read_text(encoding="utf-8")
    # XeLaTeX does not automatically fall back to CJK fonts. Scope each printed-script run
    # so the English labels and card numbers retain the main font and remain legible.
    with TemporaryDirectory(prefix="binder-checklist-") as scratch:
        scratch_path = Path(scratch)
        source = scratch_path / "checklist.md"
        header = scratch_path / "fonts.tex"
        image_directory = scratch_path / "images"
        image_directory.mkdir()

        def pdf_image(match: re.Match) -> str:
            original = root / match.group(2)
            destination = image_directory / f"card-{match.start()}.jpg"
            with Image.open(original) as image:
                converted = image.convert("RGB")
                converted.thumbnail((300, 420))
                converted.save(destination, format="JPEG", quality=86)
            return f"{match.group(1)}{destination}{match.group(3)}"

        pdf_markdown = CARD_IMAGE_LINK.sub(pdf_image, markdown)
        source.write_text(
            CJK_RUN.sub(lambda match: r"\begingroup\cjkfont " + match.group() + r"\endgroup{}", pdf_markdown),
            encoding="utf-8",
        )
        header.write_text("\\usepackage{fontspec}\n\\newfontfamily\\cjkfont{Droid Sans Fallback}\n", encoding="utf-8")
        result = subprocess.run(
            ["pandoc", str(source), "--from=markdown+raw_html+raw_tex", "--pdf-engine=xelatex",
             f"--resource-path={root / 'docs'}:{root}",
             "-V", "mainfont=DejaVu Sans", "-V", "monofont=DejaVu Sans Mono",
             "-V", "papersize=a4", "-V", "geometry:margin=14mm", "-V", "fontsize=8pt",
             f"--include-in-header={header}", "-o", str(root / PDF_OUTPUT)],
            capture_output=True, text=True,
        )
        if result.returncode or "Missing character:" in result.stderr:
            raise RuntimeError(f"PDF rendering failed or omitted glyphs: {result.stderr[-2000:]}")
    digest = hashlib.sha256((root / OUTPUT).read_bytes()).hexdigest()
    (root / PDF_SOURCE).write_text(digest + "\n", encoding="ascii")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="reject a stale checklist")
    mode.add_argument("--write", action="store_true", help="regenerate the Markdown checklist")
    mode.add_argument("--pdf", action="store_true", help="build the printable PDF from current Markdown (requires pandoc and XeLaTeX)")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    path = root / OUTPUT
    expected = render_checklist(collect_review_items(root), collect_duplicate_candidates(root))
    if args.check:
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            parser.exit(1, f"{OUTPUT} is stale; run python scripts/validation_checklist.py --write\n")
        if not pdf_source_is_current(root):
            parser.exit(1, f"{PDF_OUTPUT} is absent or stale; run python scripts/validation_checklist.py --pdf\n")
    elif args.pdf:
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            parser.exit(1, f"{OUTPUT} is stale; run python scripts/validation_checklist.py --write first\n")
        build_pdf(root)
        print(f"wrote {PDF_OUTPUT}")
    else:
        path.write_text(expected, encoding="utf-8")
        print(f"wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
