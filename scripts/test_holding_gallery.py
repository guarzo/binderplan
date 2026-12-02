"""The published Holding gallery must remain truthful in rendered HTML."""

from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


class PreviewElements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.buttons = []
        self.links = []
        self.sections = []
        self.trade_cards = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "img":
            self.images.append(attrs)
        if tag == "button" and "data-card-id" in attrs:
            self.buttons.append(attrs)
        if tag == "a":
            self.links.append(attrs)
        if tag == "section":
            self.sections.append(attrs)
        if "data-holding-trade-card" in attrs:
            self.trade_cards.append(attrs)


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


def test_public_gallery_displays_every_photographed_pocket_and_five_top_loaders(builds):
    page = builds["production"] / "gallery" / "holding" / "index.html"
    html = page.read_text()
    parsed = PreviewElements()
    parsed.feed(html)
    occupied = [button for button in parsed.buttons if "data-pocket-position" in button]
    assert len(occupied) == 100
    assert len({button["data-card-id"] for button in occupied}) == 100
    assert len(parsed.trade_cards) == 5
    assert len({card["data-holding-trade-card"] for card in parsed.trade_cards}) == 5
    assert len({section["data-binder-leaf"] for section in parsed.sections
                if "data-binder-leaf" in section}) == 15
    assert any(section.get("data-binder-leaf") == "trade" and section.get("data-kind") == "transition"
               for section in parsed.sections)
    assert sum('class="binder-pocket is-empty"' in part for part in html.splitlines()) == 26
    assert 'id="trade-cards"' in html


def test_only_five_top_loaders_are_marked_actively_available(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    parsed = PreviewElements()
    parsed.feed(html)
    assert all(button.get("data-available") != "true" for button in parsed.buttons)
    assert all(card.get("data-available") == "true" for card in parsed.trade_cards)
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


def test_holding_leads_with_people_facing_copy_and_compact_page_links(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    assert "The cards still in the box, photographed page by page. Five are up for trade." in html
    assert "<summary>About these photographs</summary>" in html
    assert "<h2>Page 1</h2>" in html
    assert "<h2>Page 14</h2>" in html
    assert ">Page 1</a>" in html
    assert ">Page 14</a>" in html
    assert ">Trade</a>" in html
    assert '<h2>Holding</h2>' not in html
    assert "Still owned · top loader ·" not in html
    assert "photographed in page 7133 pocket" not in html


def test_page_navigation_and_images_are_local(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    parsed = PreviewElements()
    parsed.feed(html)
    assert {f"#leaf-{n}" for n in range(7133, 7147)} <= {
        link.get("href") for link in parsed.links
    }
    assert "#leaf-trade" in {link.get("href") for link in parsed.links}
    assert len([img for img in parsed.images if img.get("src", "").startswith("/images/")]) == 105
    assert all(not re.match(r"https?://", img.get("src", "")) for img in parsed.images)
    assert len(re.findall(r'data-card-inspector-trigger[^>]+data-card-id="', html)) == 105
    assert html.count('data-inspector-width="') == 105
    assert html.count('data-inspector-height="') == 105
    assert len(re.findall(r'<a[^>]+data-card-inspector-trigger[^>]+data-trade-card="', html)) == 5
    assert len(re.findall(r'<a(?=[^>]+data-trade-card=)(?=[^>]+href="/images/)[^>]+>', html)) == 5
    widths = re.findall(r'data-inspector-width="([^"]*)"', html)
    heights = re.findall(r'data-inspector-height="([^"]*)"', html)
    assert len(widths) == 105 and all(value.isdigit() and int(value) > 0 for value in widths)
    assert len(heights) == 105 and all(value.isdigit() and int(value) > 0 for value in heights)
    assert html.count('data-classification="photo-crop"') + html.count('data-classification="exact"') == 105
    assert all(button.get("data-card-language") in {"EN", "JP", "CN"}
               for button in parsed.buttons if button.get("data-classification") == "exact")
    assert all(button.get("data-card-set") or button.get("data-card-number")
               for button in parsed.buttons if button.get("data-classification") == "exact")
    assert 'data-binder="holding"' in html
    assert 'data-card-inspector' in html
    assert 'data-card-inspector-field="sort-status"' in html
    assert 'data-card-inspector-field="identity-confidence"' in html
    assert 'data-card-name="Alolan Meowth — English 139/128"' in html
    assert re.search(r'data-card-name="Alolan Meowth — English 139/128"[^>]*data-card-language="EN"[^>]*data-card-number="139/128"', html)
    assert re.search(r'data-card-name="Dhelmise — Japanese"[^>]*data-card-language="JP"', html)


def test_scan_and_exact_image_matches_are_labeled_without_an_in_hand_claim(builds):
    html = (builds["production"] / "gallery" / "holding" / "index.html").read_text()
    dhelmise = re.search(
        r'<button class="binder-pocket"[^>]*data-card-id="holding-p01-02"[^>]*>', html
    )
    assert dhelmise is not None
    assert 'data-identity-confidence="scan and exact image match; not checked in hand"' in dhelmise.group()


def test_production_publishes_holding_and_links_to_the_digital_trade_page(builds):
    page = builds["production"] / "gallery" / "holding" / "index.html"
    html = page.read_text()
    assert '<meta name="robots" content="noindex' not in html
    assert 'data-publication-status="published"' in html
    assert "unpublished draft" not in html.lower()
    assert not (builds["production"] / "gallery" / "holding-preview" / "index.html").exists()
    for route in ("index.html", "gallery/index.html"):
        listing = (builds["production"] / route).read_text()
        assert 'href="/gallery/holding/"' in listing
        assert 'href="/gallery/holding/#leaf-trade"' in listing
        assert "/gallery/holding-preview/" not in listing
