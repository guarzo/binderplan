"""The Pikachu 30th binder and retired Holding spares stay separate facts."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess

import yaml

from validation_checklist import collect_review_items

ROOT = Path(__file__).resolve().parents[1]
RETIRED = {
    "holding-p12-07",
    "holding-p12-09",
    "holding-p13-01",
    "holding-p13-02",
    "holding-p13-03",
}


def holding_cards(data):
    rows = []
    for page in data["pages"]:
        for pocket in page["pockets"]:
            if "card" in pocket:
                rows.append(pocket["card"])
    rows.extend(item["card"] for item in data["top_loaders"])
    return rows


class CardIDs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "data-card-id" in attributes and "data-card-inspector-trigger" in attributes:
            self.ids.append(attributes["data-card-id"])


def parse_card_ids(path):
    parser = CardIDs()
    parser.feed(path.read_text())
    return parser.ids


def test_pikachu_manifest_preserves_owner_page_order_and_private_evidence():
    manifest = yaml.safe_load((ROOT / "data/binders/pikachu-30th.yaml").read_text())
    assert manifest["volume_id"] == "pikachu-30th"
    assert manifest["publication_status"] == "published"
    assert manifest["pocket_layout"] == {"rows": 2, "columns": 2}
    assert [leaf["physical_leaf"] for leaf in manifest["leaves"]] == list(range(1, 9))
    assert [
        pocket["card_id"]
        for leaf in manifest["leaves"]
        for pocket in leaf["pockets"]
    ] == [f"pikachu-{number:02d}" for number in range(11, 43)]
    assert all(
        pocket["placement"] == {
            "status": "confirmed",
            "evidence": {
                "type": "private-owner-photo",
                "source": f"owner's binder page {leaf['physical_leaf']} photo, 2027-01-01, held privately",
                "observed_on": "2027-01-01",
            },
        }
        for leaf in manifest["leaves"]
        for pocket in leaf["pockets"]
    )


def test_private_photo_source_date_must_match_observed_date():
    from digital_binder import load_registry, _validate_volume_manifest

    manifest = yaml.safe_load((ROOT / "data/binders/pikachu-30th.yaml").read_text())
    manifest["leaves"][0]["pockets"][0]["placement"]["evidence"]["observed_on"] = "2027-01-02"
    errors = []
    _validate_volume_manifest(
        ROOT,
        "pikachu-30th",
        manifest,
        load_registry(ROOT / "docs/card-registry.md"),
        errors,
    )
    assert any("private-owner-photo source date" in error for error in errors)


def test_pikachu_registry_and_images_match_the_30th_catalogue_run():
    from digital_binder import load_registry, load_yaml

    registry = load_registry(ROOT / "docs/card-registry.md")
    images = load_yaml(ROOT / "data/card-images.yaml")["cards"]
    rows = [registry[f"pikachu-{number:02d}"] for number in range(11, 43)]
    assert [row["number"] for row in rows] == [
        f"{number:03d}/128" for number in range(23, 55)
    ]
    assert {row["set"] for row in rows} == {"30th Celebration"}
    assert {row["language"] for row in rows} == {"EN"}
    assert {row["confidence"] for row in rows} == {"photo"}
    assert [row["card_name"] for row in rows] == ["Pikachu"] * 30 + ["Pikachu ex"] * 2
    assert all(images[row["id"]]["classification"] == "exact" for row in rows)
    assert all(images[row["id"]]["provider"] == "tcgdex" for row in rows)
    assert all(images[row["id"]]["reviewed"] is True for row in rows)
    for card_id in ("pikachu-27", "pikachu-28", "pikachu-29", "pikachu-30"):
        note = images[card_id]["note"].lower()
        assert "artwork and attack" in note
        assert "number" in note
        assert "catalogue" in note
        assert "number and attacks visually matched" not in note


def test_holding_records_all_photographed_cards_but_retires_only_named_spares():
    data = yaml.safe_load((ROOT / "data/holding-binder.yaml").read_text())
    rows = holding_cards(data)
    assert len(rows) == 105
    assert {card["id"] for card in rows if card.get("retired")} == RETIRED
    assert all(card["retired"] == {
        "on": "2027-01-01",
        "reason": "Owner confirmed this loose copy is a duplicate of a card in the Pikachu 30th Anniversary binder.",
    } for card in rows if card["id"] in RETIRED)

    current = [card for card in rows if not card.get("retired")]
    assert len(current) == 100
    assert sum(card["status"] == "Keeper" for card in current) == 63
    assert sum(card["status"] == "Review" for card in current) == 32
    assert sum(card["status"] == "Trade" for card in current) == 5
    assert sum(card["status"] == "Keeper" and card["subsection"] == "Species Studies" for card in current) == 26


def test_retired_spares_are_absent_from_owner_validation_queue():
    ids = {item["id"] for item in collect_review_items(ROOT)}
    assert ids.isdisjoint(RETIRED)


def test_published_galleries_show_new_binder_and_current_inventory(tmp_path):
    destination = tmp_path / "public"
    subprocess.run(["hugo", "--quiet", "--destination", str(destination)], cwd=ROOT, check=True)

    pikachu_ids = parse_card_ids(destination / "gallery/pikachu-30th/index.html")
    keepers_ids = parse_card_ids(destination / "gallery/keepers/index.html")
    holding_ids = parse_card_ids(destination / "gallery/holding/index.html")
    assert len(pikachu_ids) == 32
    assert pikachu_ids == [f"pikachu-{number:02d}" for number in range(11, 43)]
    assert len(keepers_ids) == 63
    assert len(holding_ids) == 37
    assert set(keepers_ids + holding_ids).isdisjoint(RETIRED)

    holding_html = (destination / "gallery/holding/index.html").read_text()
    assert holding_html.count('class="binder-pocket is-empty"') == 11
    assert "Four spare Pikachu photographed there are no longer shown, so their pockets appear empty." in holding_html
    keepers_html = (destination / "gallery/keepers/index.html").read_text()
    assert "Digital page 8 of 8 · Species Studies · 26 cards · part 3 of 3" in keepers_html
    assert keepers_html.count('class="binder-pocket is-empty"') == 9

    home = (destination / "index.html").read_text()
    gallery = (destination / "gallery/index.html").read_text()
    assert '<span class="room-binder-foot">63</span>' in home
    assert '<span class="room-binder-foot">37</span>' in home
    assert 'href="/gallery/pikachu-30th/"' in home + gallery
