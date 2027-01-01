"""Published Keepers and Holding galleries must keep the 100-card current split truthful."""

from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


class GalleryElements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.links = []
        self.sections = []
        self.card_triggers = []
        self.trade_cards = []
        self.legacy_targets = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "img":
            self.images.append(attrs)
        if tag == "a":
            self.links.append(attrs)
        if tag == "section":
            self.sections.append(attrs)
        if "data-card-id" in attrs:
            self.card_triggers.append(attrs)
        if "data-holding-trade-card" in attrs:
            self.trade_cards.append(attrs)
        if attrs.get("id", "").startswith("leaf-") and not attrs.get("data-binder-leaf"):
            self.legacy_targets.append(attrs)


@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    scratch = tmp_path_factory.mktemp("holding-gallery")
    config = scratch / "hugo.toml"
    config.write_text(f'resourceDir = "{scratch / "resources"}"\n')
    results = {}
    for mode, options in (("draft", ["--buildDrafts"]), ("production", [])):
        destination = scratch / mode
        subprocess.run(
            ["hugo", "--config", f"hugo.toml,{config}", *options,
             "--destination", str(destination), "--quiet"],
            cwd=ROOT, check=True,
        )
        results[mode] = destination
    return results


def parse(path):
    parsed = GalleryElements()
    parsed.feed(path.read_text())
    return parsed


def test_all_100_current_cards_appear_once_across_keepers_and_holding(builds):
    keepers_path = builds["production"] / "gallery" / "keepers" / "index.html"
    holding_path = builds["production"] / "gallery" / "holding" / "index.html"
    keepers = parse(keepers_path)
    holding = parse(holding_path)

    keeper_ids = [card["data-card-id"] for card in keepers.card_triggers]
    holding_ids = [card["data-card-id"] for card in holding.card_triggers]
    assert len(keeper_ids) == 63
    assert len(holding_ids) == 37
    assert len(set(keeper_ids + holding_ids)) == 100
    assert all(card.get("data-sort-status") == "Keeper" for card in keepers.card_triggers)
    assert sum(card.get("data-sort-status") == "Review" for card in holding.card_triggers) == 32
    assert sum(card.get("data-sort-status") == "Trade" for card in holding.card_triggers) == 5
    assert len({section["data-binder-leaf"] for section in keepers.sections
                if "data-binder-leaf" in section}) == 8
    assert len({section["data-binder-leaf"] for section in holding.sections
                if "data-binder-leaf" in section}) == 6
    assert (keepers_path.read_text().count('class="binder-pocket is-empty"') == 9)
    assert (holding_path.read_text().count('class="binder-pocket is-empty"') == 11)


def test_keepers_use_eight_digital_pages_with_labelled_parts(builds):
    html = (builds["production"] / "gallery" / "keepers" / "index.html").read_text()
    assert "Beautiful Misfits" in html
    assert "Heritage" in html
    assert "Species Studies" in html
    assert "Personal" in html
    assert "Beautiful Misfits · 8 cards" in html
    assert "Heritage · 28 cards" in html
    assert "Species Studies · 26 cards" in html
    assert "Personal · 1 card" in html
    assert "digital arrangement" in html.lower()
    assert "not physical pockets" in html.lower()
    assert 'data-binder="keepers"' in html
    assert re.search(r'<button[^>]+data-card-id="holding-p[^"]+"[^>]+data-inspector-placement="Digital arrangement[^>]+photographed Page', html)
    assert "24 September 2026" in html


def test_holding_keeps_photographed_review_pages_and_quiet_keeper_redirects(builds):
    path = builds["production"] / "gallery" / "holding" / "index.html"
    html = path.read_text()
    css = (ROOT / "assets" / "css" / "holding.css").read_text()
    parsed = parse(path)
    assert all(f'<h2>Page {number}</h2>' in html for number in range(1, 6))
    assert all(f'<h2>Page {number}</h2>' not in html for number in range(6, 15))
    moved = [link for link in parsed.links if "holding-card-moved" in link.get("class", "").split()]
    assert len(moved) == 2
    assert all(link.get("href") == "/gallery/keepers/" for link in moved)
    assert ".holding-gallery .binder-spread:last-child { grid-template-columns" not in css
    assert re.search(r'@media \(min-width: 721px\).*?\.holding-gallery \.binder-spread \{[^}]*height: auto;', css, re.S)
    assert len(parsed.trade_cards) == 5
    assert any(section.get("data-binder-leaf") == "trade" and section.get("data-kind") == "transition"
               for section in parsed.sections)
    keepers_html = (builds["production"] / "gallery" / "keepers" / "index.html").read_text()
    assert re.search(r'data-binder-spread="4">.*?data-binder-leaf="keepers-7".*?data-binder-leaf="keepers-8"', keepers_html, re.S)
    assert re.search(r'data-binder-spread="3">.*?data-binder-leaf="7137".*?data-binder-leaf="trade"', html, re.S)


def test_legacy_keeper_page_fragments_resolve_without_javascript(builds):
    path = builds["production"] / "gallery" / "holding" / "index.html"
    html = path.read_text()
    parsed = parse(path)
    expected = {f"leaf-{number}" for number in range(7138, 7147)}
    assert expected == {target["id"] for target in parsed.legacy_targets}
    for target in expected:
        block = re.search(rf'<p id="{target}"[^>]*>.*?</p>', html, re.S)
        assert block is not None
        assert 'href="/gallery/keepers/"' in block.group()
    assert "Pages 6–14 are now arranged in Keepers" in html
    assert "without JavaScript" not in html
    assert "from IMG_7133 to IMG_7137" not in html
    for page_number in range(6, 15):
        assert f"Photographed Page {page_number}" in html
    for number in range(7138, 7147):
        assert f">Photographed page {number}<" not in html


def test_only_five_top_loaders_are_marked_actively_available(builds):
    holding = parse(builds["production"] / "gallery" / "holding" / "index.html")
    keepers = parse(builds["production"] / "gallery" / "keepers" / "index.html")
    assert all(card.get("data-available") != "true" for card in keepers.card_triggers)
    assert all(card.get("data-available") != "true" for card in holding.card_triggers
               if card.get("data-sort-status") != "Trade")
    assert all(card.get("data-available") == "true" for card in holding.trade_cards)
    assert len(holding.trade_cards) == 5
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    assert html.count("<span>Available for trade</span>") == 5
    assert "Five cards, still owned" in html
    assert "for sale" not in html.lower()
    assert "price" not in html.lower()


def test_trade_cards_expose_their_existing_image_evidence_in_the_inspector(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    piplup = re.search(r'<figure[^>]*data-holding-trade-card="holding-p09-09"[^>]*>.*?</figure>', html, re.S)
    yveltal = re.search(r'<figure[^>]*data-holding-trade-card="holding-p10-07"[^>]*>.*?</figure>', html, re.S)
    assert piplup is not None and yveltal is not None
    assert "data-card-inspector-trigger" in piplup.group()
    assert "Red sparkle in the owned illustration" in piplup.group()
    assert "IMG_7147.HEIC" in piplup.group()
    assert "doubleholo 28073" in yveltal.group()
    assert "holding-trade-evidence" not in piplup.group()
    assert "holding-trade-evidence" not in yveltal.group()


def test_pages_are_people_facing_and_keep_photograph_context(builds):
    holding = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    keepers = (builds["production"] / "gallery" / "keepers" / "index.html").read_text()
    assert "The undecided cards, photographed as they were arranged" in holding
    assert "Five are still available for trade" in holding
    assert "Pages 1–5 reproduce the photographs" in holding
    assert "About these photographs" in holding
    assert "not a physical binder" in keepers.lower()
    assert "photographed page and pocket" in keepers.lower()
    assert "24 September 2026" in keepers


def test_page_navigation_and_images_are_local(builds):
    keepers_path = builds["production"] / "gallery" / "keepers" / "index.html"
    holding_path = builds["production"] / "gallery" / "holding" / "index.html"
    keepers = parse(keepers_path)
    holding = parse(holding_path)
    keepers_html = keepers_path.read_text()
    holding_html = holding_path.read_text()

    assert {f"#leaf-{number}" for number in range(7133, 7138)} <= {
        link.get("href") for link in holding.links
    }
    assert "#leaf-trade" in {link.get("href") for link in holding.links}
    assert len([img for img in keepers.images + holding.images if img.get("src", "").startswith("/images/")]) == 100
    assert all(not re.match(r"https?://", img.get("src", "")) for img in keepers.images + holding.images)
    combined = keepers_html + holding_html
    assert len(re.findall(r'data-card-inspector-trigger[^>]+data-card-id="', combined)) == 100
    assert combined.count('data-inspector-width="') == 100
    assert combined.count('data-inspector-height="') == 100
    widths = re.findall(r'data-inspector-width="([^"]*)"', combined)
    heights = re.findall(r'data-inspector-height="([^"]*)"', combined)
    assert len(widths) == 100 and all(value.isdigit() and int(value) > 0 for value in widths)
    assert len(heights) == 100 and all(value.isdigit() and int(value) > 0 for value in heights)
    assert len(re.findall(r'<a[^>]+data-card-inspector-trigger[^>]+data-trade-card="', holding_html)) == 5
    assert len(re.findall(r'<a(?=[^>]+data-trade-card=)(?=[^>]+href="/images/)[^>]+>', holding_html)) == 5
    assert combined.count('data-classification="photo-crop"') + combined.count('data-classification="exact"') == 100
    assert all(card.get("data-card-language") in {"EN", "JP", "CN"}
               for card in keepers.card_triggers + holding.card_triggers
               if card.get("data-classification") == "exact")
    assert all(card.get("data-card-set") or card.get("data-card-number")
               for card in keepers.card_triggers + holding.card_triggers
               if card.get("data-classification") == "exact")
    assert 'data-binder="keepers"' in keepers_html
    assert 'data-binder="holding"' in holding_html
    assert keepers_html.count('data-card-inspector-field="sort-status"') == 1
    assert holding_html.count('data-card-inspector-field="sort-status"') == 1
    assert holding_html.count('data-card-inspector-field="identity-confidence"') == 1
    assert 'data-card-name="Alolan Meowth — English 139/128"' in holding_html
    assert re.search(r'data-card-name="Alolan Meowth — English 139/128"[^>]*data-card-language="EN"[^>]*data-card-number="139/128"', holding_html)
    assert re.search(r'data-card-name="Dhelmise — Japanese"[^>]*data-card-language="JP"', holding_html)


def test_scan_and_exact_image_matches_are_labeled_without_an_in_hand_claim(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    dhelmise = re.search(
        r'<button class="binder-pocket"[^>]*data-card-id="holding-p01-02"[^>]*>', html
    )
    assert dhelmise is not None
    assert 'data-identity-confidence="scan and exact image match; not checked in hand"' in dhelmise.group()


def test_shelf_and_directory_publish_both_collections_and_trade_link(builds):
    keepers = (builds["production"] / "gallery" / "keepers" / "index.html").read_text()
    assert '<meta name="robots" content="noindex' not in keepers
    assert 'data-publication-status="published"' in keepers
    assert "unpublished draft" not in keepers.lower()
    assert not (builds["production"] / "gallery" / "holding-preview" / "index.html").exists()
    assert not (builds["production"] / "gallery" / "keepers-preview" / "index.html").exists()
    for route in ("index.html", "gallery/index.html"):
        listing = (builds["production"] / route).read_text()
        assert 'href="/gallery/keepers/"' in listing
        assert 'href="/gallery/holding/"' in listing
        assert 'href="/gallery/holding/#leaf-trade"' in listing
        assert "Keepers" in listing
    home = (builds["production"] / "index.html").read_text()
    gallery = (builds["production"] / "gallery" / "index.html").read_text()
    assert '<span class="room-binder-foot">63</span>' in home
    assert '<span class="room-binder-foot">37</span>' in home
    assert "Thirty-two undecided cards" in gallery
