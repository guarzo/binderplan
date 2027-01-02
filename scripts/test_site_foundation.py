"""Rendered-contract checks for the exhibition entry points."""

import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.link_text = []
        self._link = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._link = dict(attrs).get("href")
            self.hrefs.append(self._link)

    def handle_data(self, data):
        if self._link is not None:
            self.link_text.append(data.strip())

    def handle_endtag(self, tag):
        if tag == "a":
            self._link = None


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    scratch = tmp_path_factory.mktemp("stage2-site")
    override = scratch / "override.toml"
    override.write_text(f'resourceDir = "{scratch / "resources"}"\n')
    output = scratch / "public"
    subprocess.run(
        ["hugo", "--config", f"hugo.toml,{override}", "--destination", str(output), "--quiet"],
        cwd=ROOT, check=True,
    )
    return output


def test_navigation_marks_only_the_exact_page_current(site):
    def menu_link(page, route):
        html = (site / page / "index.html").read_text() if page else (site / "index.html").read_text()
        match = re.search(r'<a href="' + re.escape(route) + r'"[^>]*>', html)
        assert match, route
        return match.group(0)

    assert 'class="active" aria-current="page"' in menu_link("", "/")
    assert 'class="active" aria-current="page"' in menu_link("gallery", "/gallery/")
    volume_gallery = menu_link("gallery/volume-1", "/gallery/")
    assert 'class="active"' in volume_gallery
    assert "aria-current" not in volume_gallery
    shopping_guides = menu_link("guides/shopping", "/guides/")
    assert 'class="active"' in shopping_guides
    assert "aria-current" not in shopping_guides


def test_home_shelf_links_holding_and_digital_trade_page(site):
    html = (site / "index.html").read_text()
    links = Links()
    links.feed(html)
    for route in ("volume-1", "volume-2", "stamped-cards", "holding", "waifu", "emolga-masterset", "pikachu-30th", "empoleon", "masaki", "chinese-exclusives", "definitive-pokemon", "personal-significance", "touchstones"):
        assert any(urlparse(urljoin("https://collection.dpao.la/", href)).path == f"/gallery/{route}/" for href in links.hrefs if href), route
    assert "Holding binder" in links.link_text
    assert "Trade · actively available" in links.link_text
    assert "/gallery/holding/#leaf-trade" in links.hrefs
    assert any("/guides/shopping/" in href for href in links.hrefs if href)
    assert any("/philosophy/" in href for href in links.hrefs if href)


def test_home_uses_two_bookshop_shelves_with_approved_faceouts(site):
    html = (site / "index.html").read_text()

    assert len(re.findall(r'data-home-shelf="', html)) == 2
    assert 'data-home-shelf="binders" aria-label="Binders shelf"' in html
    assert 'data-home-shelf="slabs" aria-label="Slabs shelf"' in html
    assert html.count('data-home-faceout="true"') == 2
    faceout_links = re.findall(r'<(?:a|span) class="[^"]*room-shelf-faceout[^"]*"[^>]*data-home-faceout="true"[^>]*>', html)
    assert len(faceout_links) == 2
    assert all("room-shelf-entry--binder" not in link for link in faceout_links)
    for href, image_id in (
        ("/gallery/volume-1/", "audino-01"),
        ("/gallery/touchstones/", "touchstone_celebi_gold_star"),
    ):
        faceout = re.search(
            rf'<a class="[^"]*room-shelf-faceout[^"]*" data-home-faceout="true" href="{href}"[^>]*>(.*?)</a>',
            html,
            re.DOTALL,
        )
        assert faceout and image_id in faceout.group(1), (href, image_id)
    stack_markup = re.findall(r'<a class="[^"]*room-slab-stack[^"]*"[^>]*data-shelf-count="(\d+)"[^>]*>(.*?)</a>', html, re.DOTALL)
    assert stack_markup
    for true_count, stack in stack_markup:
        assert stack.count('class="room-slab-case"') == min(int(true_count), 10)
    assert 'data-shelf-count="17"' in html
    assert 'data-shelf-target="5"' in html
    assert 'Swipe the shelf' in html


def test_home_and_approach_present_the_small_polish_contracts(site):
    home = (site / "index.html").read_text()
    assert "Why these pages belong together: each is built around a shared mood, story, or visual connection." in home

    approach = (site / "philosophy" / "index.html").read_text()
    for route in ("themes", "narrative-flow", "grading"):
        assert approach.count(f'/philosophy/{route}/"') == 1
    assert 'class="approach-card-pair"' in approach
    assert re.findall(r'class="approach-card-pair"[^>]*>.*?<img', approach, re.DOTALL)
    assert approach.count('data-approach-card-pair-image') == 2
    assert 'class="list-items approach-links"' in approach


def test_live_public_copy_uses_consistent_spelling_and_no_em_dashes(site):
    excluded = {"gallery/holding/index.html", "gallery/keepers/index.html", "guides/volume-2-refinement/index.html"}
    for page in site.rglob("index.html"):
        relative = page.relative_to(site).as_posix()
        if relative in excluded:
            continue
        html = page.read_text()
        assert "Pokemon" not in html, relative
        assert "—" not in html, relative


def test_non_holding_binders_hide_repeated_leaf_eyebrows(site):
    for route in ("volume-1", "volume-2", "waifu", "stamped-cards", "emolga-masterset", "pikachu-30th", "empoleon"):
        html = (site / "gallery" / route / "index.html").read_text()
        assert 'data-binder-stage-title="true"' in html, route


def test_home_shelf_keeps_trade_as_a_sibling_ribbon_and_labels_links_horizontally(site):
    html = (site / "index.html").read_text()

    assert re.search(
        r'<span class="room-shelf-holding">\s*<a [^>]*href="/gallery/holding/"[^>]*>.*?</a>\s*'
        r'<a [^>]*href="/gallery/holding/#leaf-trade"[^>]*>.*?room-shelf-trade-ribbon-shape.*?</a>\s*</span>',
        html,
        re.DOTALL,
    )
    shelf_links = re.findall(r'<a class="[^"]*room-shelf-entry[^"]*"[^>]*>', html)
    assert shelf_links
    assert all("aria-label=" in link for link in shelf_links)
    assert all("writing-mode" not in link for link in shelf_links)


def test_home_slab_counts_reconcile_with_owned_gallery_images():
    exhibition = yaml.safe_load((ROOT / "data" / "exhibition.yaml").read_text())
    slab_items = {
        item["slug"]: item
        for group in exhibition["groups"]
        if group["shelf"] == "slabs"
        for item in group["collections"]
        if not item.get("shelf_hidden")
    }

    for slug, item in slab_items.items():
        markdown = (ROOT / "content" / "gallery" / slug / "_index.md").read_text()
        owned = markdown.split('data-slab-wanted', 1)[0]
        owned_images = re.findall(r'<img src="\.\./\.\./images/slabs/', owned)
        assert item["shelf_count"] == len(owned_images), slug

    masaki = slab_items["masaki"]
    assert masaki["shelf_target"] == 5


def test_gallery_directory_links_holding_and_digital_trade_page(site):
    html = (site / "gallery" / "index.html").read_text()
    links = Links()
    links.feed(html)
    for route in ("volume-1", "volume-2", "stamped-cards", "holding", "waifu", "emolga-masterset", "pikachu-30th", "empoleon", "masaki", "chinese-exclusives", "definitive-pokemon", "personal-significance", "touchstones"):
        assert any(urlparse(urljoin("https://collection.dpao.la/gallery/", href)).path == f"/gallery/{route}/" for href in links.hrefs if href), route
    assert "Holding binder" in links.link_text
    assert "Trade · actively available" in links.link_text
    assert "/gallery/holding/#leaf-trade" in links.hrefs
    assert "Each spread is photographed" not in html


def render_with_volume(tmp_path, volume_id, change):
    data_dir = tmp_path / "data"
    shutil.copytree(ROOT / "data", data_dir)
    manifest_path = data_dir / "binders" / f"{volume_id}.yaml"
    manifest = yaml.safe_load(manifest_path.read_text())
    change(manifest)
    manifest_path.write_text(yaml.safe_dump(manifest, allow_unicode=True))
    override = tmp_path / "override.toml"
    override.write_text(f'dataDir = "{data_dir}"\nresourceDir = "{tmp_path / "resources"}"\n')
    output = tmp_path / "public"
    result = subprocess.run(
        ["hugo", "--config", f"hugo.toml,{override}", "--destination", str(output)],
        cwd=ROOT, text=True, capture_output=True, check=False,
    )
    return result, output


def test_home_refuses_to_show_a_card_from_an_unpublished_volume(tmp_path):
    result, _ = render_with_volume(tmp_path, "volume-1", lambda manifest: manifest.update(publication_status="draft"))
    assert result.returncode != 0
    assert "published volume leaf" in result.stderr


def test_home_frame_discloses_pending_placement_without_inspector(tmp_path):
    def mark_pending(manifest):
        for leaf in manifest["leaves"]:
            for pocket in leaf.get("pockets", []):
                if pocket.get("card_id") == "sandshrew-01":
                    pocket["placement"] = {"status": "pending", "physical_state_unknown": True}

    result, output = render_with_volume(tmp_path, "volume-1", mark_pending)
    assert result.returncode == 0, result.stderr
    html = (output / "index.html").read_text()
    assert '<span class="exhibit-frame-state">Placement pending</span>' in html
    assert 'Inspect Sandshrew, placement pending' in html


def test_draft_volume_is_not_a_link_on_home_or_directory(tmp_path):
    result, output = render_with_volume(tmp_path, "volume-2", lambda manifest: manifest.update(publication_status="draft"))
    assert result.returncode == 0, result.stderr
    for path in (output / "index.html", output / "gallery" / "index.html"):
        html = path.read_text()
        links = Links()
        links.feed(html)
        assert not any("/gallery/volume-2/" in href for href in links.hrefs if href)
        assert "Volume II" in html and "In progress" in html
        assert "exhibition-entry--pending" in html
    home_html = (output / "index.html").read_text()
    assert 'data-home-shelf="binders"' in home_html
    assert re.search(r'<span class="[^"]*room-shelf-entry--pending[^"]*"[^>]*aria-label="Volume II, in progress"', home_html)


def test_trainer_gallery_is_the_public_digital_binder(site):
    html = (site / "gallery" / "waifu" / "index.html").read_text()
    assert 'data-binder="waifu"' in html
    assert 'data-card-inspector' in html
    assert '<figure class="gallery-item"' not in html


def test_volume_inspector_names_are_english_first_with_printed_script(site):
    html = (site / "gallery" / "volume-1" / "index.html").read_text()
    assert 'data-card-name="Audino · タブンネ"' in html
    assert 'data-card-english-name="Audino" data-card-printed-name="タブンネ"' in html
    assert 'data-card-english-name="Cubone" data-card-printed-name="卡拉卡拉"' in html


def test_home_framed_cards_open_inspector_without_becoming_collection_links(site):
    html = (site / "index.html").read_text()
    assert 'data-card-inspector' in html
    assert html.count('class="exhibit-frame" type="button" disabled') >= 3
    assert 'data-image-provenance=' in html
    assert 'data-placement-status=' in html
