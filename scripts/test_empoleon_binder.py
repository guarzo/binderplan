"""The Empoleon binder preserves owner order and honest custom-art labeling."""

from html.parser import HTMLParser
from pathlib import Path
import importlib.util
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("check_registry", ROOT / "scripts/check-registry.py")
check_registry = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_registry)
from validation_checklist import collect_review_items


class CardButtons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "button" and "data-card-inspector-trigger" in attributes:
            self.buttons.append(attributes)


def parse_card_buttons(path):
    parser = CardButtons()
    parser.feed(path.read_text())
    return parser.buttons


def registry_row(card_id, language="EN"):
    return {
        "id": card_id,
        "species": "Empoleon",
        "card_name": "Empoleon",
        "language": language,
        "set": "",
        "number": "",
        "confidence": "uncertain",
        "first_seen": "owner photo 2027-01-01",
        "notes": "",
    }


def test_registry_allows_na_only_for_the_approved_custom_empoleon():
    rows = [registry_row(f"empoleon-{number:02d}") for number in range(1, 9)]
    rows[-1]["card_name"] = "Empoleon (custom art)"
    rows[-1]["language"] = "N/A"

    assert check_registry.validate(rows) == []

    for language in ("N/A", ""):
        other = registry_row("prinplup-01", language)
        errors = check_registry.validate([other])
        assert any("bad language" in error for error in errors)


def test_empoleon_manifest_preserves_owner_page_order_and_private_evidence():
    manifest = yaml.safe_load((ROOT / "data/binders/empoleon.yaml").read_text())
    assert manifest["volume_id"] == "empoleon"
    assert manifest["publication_status"] == "published"
    assert manifest["pocket_layout"] == {"rows": 2, "columns": 2}
    assert [leaf["physical_leaf"] for leaf in manifest["leaves"]] == list(range(1, 9))
    expected = [
        "empoleon-01", "empoleon-02", "empoleon-03", "empoleon-04",
        "prinplup-01", "prinplup-02", "empoleon-05", "empoleon-06",
        "empoleon-07", "empoleon-08", "empoleon-09", "empoleon-10",
        "empoleon-11", "empoleon-12", "empoleon-13", "piplup-03",
        "empoleon-14", "prinplup-03", "piplup-04", "piplup-05",
        "empoleon-15", "empoleon-16", "empoleon-17", "piplup-06",
        "piplup-07", "empoleon-18", "empoleon-19", "empoleon-20",
        "empoleon-21", "empoleon-22", "empoleon-23", None,
    ]
    actual = [
        pocket.get("card_id")
        for leaf in manifest["leaves"]
        for pocket in leaf["pockets"]
    ]
    assert actual == expected
    assert manifest["leaves"][-1]["pockets"][-1]["empty"] is True
    occupied = [
        (leaf, pocket)
        for leaf in manifest["leaves"]
        for pocket in leaf["pockets"]
        if pocket.get("card_id")
    ]
    assert len(occupied) == 31
    assert all(
        pocket["placement"] == {
            "status": "confirmed",
            "evidence": {
                "type": "private-owner-photo",
                "source": f"owner's binder page {leaf['physical_leaf']} photo, 2027-01-01, held privately",
                "observed_on": "2027-01-01",
            },
        }
        for leaf, pocket in occupied
    )


def test_owner_approved_dp1_picture_is_proxy_for_both_copies():
    import digital_binder

    images = digital_binder.load_yaml(ROOT / "data/card-images.yaml")["cards"]
    for card_id in ("empoleon-07", "empoleon-15"):
        record = images[card_id]
        assert record["classification"] == "proxy"
        assert record["source_url"].endswith("/81358/primary.webp")
        assert (ROOT / record["asset_path"]).is_file()
    assert "1st Edition" in images["empoleon-07"]["note"]
    assert "rarity star" in images["empoleon-07"]["note"]
    assert "no 1st Edition mark" in images["empoleon-15"]["note"]


def test_custom_card_is_non_official_and_not_a_number_review_item():
    registry = check_registry.parse_registry((ROOT / "docs/card-registry.md").read_text())
    custom = next(row for row in registry if row["id"] == "empoleon-08")
    assert custom["species"] == "Empoleon"
    assert custom["card_name"] == "Empoleon (custom art)"
    assert custom["language"] == "N/A"
    assert custom["set"] == ""
    assert custom["number"] == ""
    assert custom["confidence"] == "uncertain"
    assert "not an official" in custom["notes"].lower()
    assert "artist unknown" in custom["notes"].lower()
    assert "signature" not in custom["notes"].lower()
    assert custom["id"] not in {item["id"] for item in collect_review_items(ROOT)}


def test_empoleon_repeat_copies_keep_distinct_registry_ids():
    registry = {row["id"]: row for row in check_registry.parse_registry((ROOT / "docs/card-registry.md").read_text())}
    assert [registry[card_id]["number"] for card_id in ("empoleon-11", "empoleon-12", "empoleon-20")] == ["38/162"] * 3
    assert all("another copy" in registry[card_id]["notes"].lower() for card_id in ("empoleon-12", "empoleon-20"))
    assert [registry[card_id]["number"] for card_id in ("empoleon-13", "empoleon-21", "empoleon-23")] == ["070/094"] * 3
    assert all("another copy" in registry[card_id]["notes"].lower() for card_id in ("empoleon-21", "empoleon-23"))
    assert [registry[card_id]["number"] for card_id in ("empoleon-14", "empoleon-22")] == ["058/080"] * 2
    assert "another copy" in registry["empoleon-22"]["notes"].lower()
    assert registry["piplup-04"]["number"] == "71/100"
    assert registry["piplup-05"]["number"] == "93/130"
    assert registry["piplup-04"]["id"] != "piplup-02"


def test_published_route_renders_all_cards_and_custom_piece_without_a_language(tmp_path):
    destination = tmp_path / "public"
    subprocess.run(["hugo", "--quiet", "--destination", str(destination)], cwd=ROOT, check=True)
    buttons = parse_card_buttons(destination / "gallery/empoleon/index.html")
    assert len(buttons) == 31
    assert [button["data-card-id"] for button in buttons] == [
        "empoleon-01", "empoleon-02", "empoleon-03", "empoleon-04",
        "prinplup-01", "prinplup-02", "empoleon-05", "empoleon-06",
        "empoleon-07", "empoleon-08", "empoleon-09", "empoleon-10",
        "empoleon-11", "empoleon-12", "empoleon-13", "piplup-03",
        "empoleon-14", "prinplup-03", "piplup-04", "piplup-05",
        "empoleon-15", "empoleon-16", "empoleon-17", "piplup-06",
        "piplup-07", "empoleon-18", "empoleon-19", "empoleon-20",
        "empoleon-21", "empoleon-22", "empoleon-23",
    ]
    custom = next(button for button in buttons if button["data-card-id"] == "empoleon-08")
    assert custom["data-card-name"] == "Empoleon (custom art)"
    assert custom["data-classification"] == "photo-crop"
    assert custom["data-card-language"] == "N/A"
    assert custom["data-image-note"].lower().startswith("custom piece")
    assert "official" not in custom["data-image-note"].lower().replace("not an official", "")
    assert "printing not yet confirmed in hand" not in custom["aria-label"].lower()
    binder_html = (destination / "gallery/empoleon/index.html").read_text()
    custom_button = binder_html.split('data-card-id="empoleon-08"', 1)[1].split("</button>", 1)[0]
    assert "pocket-uncertainty-mark" not in custom_button
    assert 'data-binder-legend' not in binder_html

    home = (destination / "index.html").read_text()
    gallery = (destination / "gallery/index.html").read_text()
    assert 'href="/gallery/empoleon/"' in home + gallery
    assert '<span class="room-binder-foot">31</span>' in home
