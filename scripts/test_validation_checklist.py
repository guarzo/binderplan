"""Owner review worklist stays synchronized with published digital collections."""

from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validation_checklist


def test_priority_items_include_unresolved_images_and_display_order():
    items = {item["id"]: item for item in validation_checklist.collect_review_items(ROOT)}
    assert items["olivia-01"]["reasons"] == ["photo-crop image"]
    assert items["olivia-01"]["number"] == "053/SM-P"
    assert {"tate-lizas-training-01", "elesa-01", "elesa-02", "elesa-03"}.isdisjoint(items)
    assert items["bulbasaur-02"]["english_name"] == "Bulbasaur"
    assert items["bulbasaur-02"]["number"] == "No.001"
    assert items["holding-p09-09"]["number"] == "93/130"
    assert items["holding-p09-09"]["number_basis"] == ""
    assert items["shiftry-01"]["reasons"] == ["physical placement"]
    assert items["smeargle-01"]["reasons"] == ["physical placement"]
    assert items["holding-p01-01"]["tier"] == "priority"
    assert "photo-crop image" in items["holding-p01-01"]["reasons"]
    assert "holding-p01-02" not in items  # Exact image matched to the owned scan settles D7.
    assert "holding-p01-05" not in items  # Holding high is not an in-hand-status field.
    assert items["holding-p09-09"]["location"].startswith("Trade top loader")
    assert "dragonite-01" not in items  # Scan plus exact image settles the D7 identity question.
    assert "025/BW-P" not in items  # Wanted references are not owned review cards.
    assert items["snivy-04"]["tier"] == "priority"
    assert "physical placement" in items["snivy-04"]["reasons"]
    assert "not a physical pocket claim" in items["snivy-04"]["location"]


def test_scan_and_exact_image_matches_leave_the_review_queue():
    registry = validation_checklist.digital_binder.load_registry(ROOT / "docs/card-registry.md")
    images = validation_checklist.digital_binder.load_yaml(ROOT / "data/card-images.yaml")["cards"]
    holding = validation_checklist.digital_binder.load_yaml(ROOT / "data/holding-binder.yaml")
    items = {item["id"]: item for item in validation_checklist.collect_review_items(ROOT)}

    published_photo_exact = {
        card_id
        for binder_id, _ in validation_checklist.BINDERS
        if binder_id != "emolga-masterset"
        for leaf in validation_checklist.digital_binder.load_yaml(
            ROOT / "data/binders" / f"{binder_id}.yaml"
        )["leaves"]
        for pocket in leaf.get("pockets", [])
        if (card_id := pocket.get("card_id"))
        and pocket["placement"]["status"] == "confirmed"
        and registry[card_id]["confidence"] == "photo"
        and images[card_id]["classification"] == "exact"
    }
    holding_cards = [
        pocket["card"]
        for page in holding["pages"]
        for pocket in page["pockets"]
        if pocket.get("card")
    ] + [entry["card"] for entry in holding["top_loaders"]]
    holding_exact = {
        card["id"] for card in holding_cards
        if card["image"]["classification"] == "exact"
    }

    assert len(published_photo_exact) == 177
    assert published_photo_exact.isdisjoint(items)
    assert len(holding_exact) == 62
    assert holding_exact.isdisjoint(items)


def test_rendered_checklist_groups_pictured_cards_by_binder_page():
    items = validation_checklist.collect_review_items(ROOT)
    markdown = validation_checklist.render_checklist(items, validation_checklist.collect_duplicate_candidates(ROOT))
    assert all(not item["image_path"] or Path(item["image_path"]).is_file() for item in items)
    assert "Image unavailable" in markdown
    assert "PAGE: Leaf 1 \\newline" in markdown
    assert "PAGE: Photographed page 7133 \\newline" in markdown
    assert "![Porygon-Z Lv.X](../assets/images/holding/holding-p01-01.webp){ width=16mm }" in markdown
    assert "Unknown:" in markdown
    assert "Answer:" in markdown
    rows = [line for line in markdown.splitlines() if line.startswith("| ![")]
    for row in rows:
        page_labels = [label for label in ("PAGE: Leaf 1", "PAGE: Leaf 2", "PAGE: Leaf 3", "PAGE: Leaf 4") if label in row]
        assert len(page_labels) <= 1
    duplicate_section = markdown.split("## Possible duplicate-printing pairs", 1)[1]
    assert "<br>" not in duplicate_section
    assert "\\newline" in duplicate_section


def test_duplicate_pair_renders_missing_images_without_broken_paths():
    markdown = validation_checklist.render_checklist([], [{
        "ids": ("empoleon-07", "empoleon-15"),
        "english_name": "Empoleon",
        "number": "DPBP#456",
        "image_paths": ("", ""),
    }])
    assert markdown.count("Image unavailable") == 2
    assert "../)" not in markdown


def test_ci_rejects_stale_owner_checklist():
    workflow = (ROOT / ".github/workflows/hugo.yml").read_text()
    assert "python scripts/validation_checklist.py --check" in workflow


def test_checklist_is_complete_deduplicated_and_generated_from_live_records():
    items = validation_checklist.collect_review_items(ROOT)
    ids = [item["id"] for item in items]
    assert len(ids) == len(set(ids))
    assert all(item["collection"] and item["location"] and item["reasons"] for item in items)
    pairs = validation_checklist.collect_duplicate_candidates(ROOT)
    assert len(pairs) == 17
    assert ("emolga-01", "emolga-31") in [pair["ids"] for pair in pairs]
    assert all(len(pair["image_paths"]) == 2 for pair in pairs)
    assert all(not path or Path(path).is_file() for pair in pairs for path in pair["image_paths"])
    expected = validation_checklist.render_checklist(items, pairs)
    assert expected.count("![") == sum(bool(item["image_path"]) for item in items) + sum(
        bool(path) for pair in pairs for path in pair["image_paths"]
    )
    assert expected.count("- [ ] ") == len(pairs)
    assert all(f"`{item['id']}`" in expected for item in items)
    assert "Bulbasaur · Printed:" in expected
    assert "Printed: フシギダネ" in expected
    assert "Number: No.001" in expected
    assert "Number: 93/130" in expected
    assert "Number: not recorded" in expected
    assert "English: **Emolga** · Number: 116/086" in expected
    assert expected == (ROOT / "docs/card-validation-checklist.md").read_text(encoding="utf-8")


def test_optional_emolga_requires_a_public_manifest_only_when_route_is_published(tmp_path):
    for name in ("card-registry.md",):
        destination = tmp_path / "docs" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "docs" / name, destination)
    for name in ("card-images.yaml", "holding-binder.yaml"):
        destination = tmp_path / "data" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "data" / name, destination)
    for binder_id in ("volume-1", "volume-2", "waifu", "stamped-cards"):
        destination = tmp_path / "data/binders" / f"{binder_id}.yaml"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "data/binders" / f"{binder_id}.yaml", destination)

    assert all(item["collection"] != "Emolga Masterset"
               for item in validation_checklist.collect_review_items(tmp_path))
    route = tmp_path / "content/gallery/emolga-masterset/_index.md"
    route.parent.mkdir(parents=True)
    route.write_text('---\ntitle: Emolga Masterset\nbinder: emolga-masterset\n---\n')
    with pytest.raises(FileNotFoundError, match="emolga-masterset.yaml"):
        validation_checklist.collect_review_items(tmp_path)
    route.write_text('---\ntitle: Emolga Masterset\ndraft: true\n---\n')
    assert all(item["collection"] != "Emolga Masterset"
               for item in validation_checklist.collect_review_items(tmp_path))


def test_custom_empoleon_skips_print_review_but_keeps_pending_placement(monkeypatch):
    original = validation_checklist.digital_binder.load_yaml

    def load_yaml(path):
        manifest = original(path)
        if path.name == "empoleon.yaml":
            for leaf in manifest["leaves"]:
                for pocket in leaf["pockets"]:
                    if pocket.get("card_id") == "empoleon-08":
                        pocket["placement"] = {
                            "status": "pending",
                            "physical_state_unknown": True,
                            "note": "Check the current pocket",
                        }
        return manifest

    monkeypatch.setattr(validation_checklist.digital_binder, "load_yaml", load_yaml)
    items = {item["id"]: item for item in validation_checklist.collect_review_items(ROOT)}
    assert items["empoleon-08"]["reasons"] == ["physical placement"]


def test_pending_snivy_requires_published_stamped_manifest(monkeypatch):
    original = validation_checklist.digital_binder.load_yaml

    def load_yaml(path):
        manifest = original(path)
        if path.name == "stamped-cards.yaml":
            manifest["publication_status"] = "draft"
        return manifest

    monkeypatch.setattr(validation_checklist.digital_binder, "load_yaml", load_yaml)
    assert "snivy-04" not in {item["id"] for item in validation_checklist.collect_review_items(ROOT)}


def test_pdf_source_receipt_detects_a_stale_markdown_edit(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    for name in ("card-validation-checklist.md", "card-validation-checklist.pdf", "card-validation-checklist.pdf.sha256"):
        shutil.copy2(ROOT / "docs" / name, docs / name)
    assert validation_checklist.pdf_source_is_current(tmp_path)
    with (docs / "card-validation-checklist.md").open("a", encoding="utf-8") as out:
        out.write("\nChanged after PDF generation.\n")
    assert not validation_checklist.pdf_source_is_current(tmp_path)


def test_pdf_is_present_and_tracks_the_generated_markdown():
    pdf = ROOT / "docs/card-validation-checklist.pdf"
    assert pdf.read_bytes().startswith(b"%PDF-")
    assert validation_checklist.pdf_source_is_current(ROOT)
