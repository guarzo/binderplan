"""Trainer Full Arts follows the owner's 31-card scan-order binder."""

import importlib.util
from pathlib import Path
import subprocess

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("digital_binder", ROOT / "scripts/digital_binder.py")
digital_binder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(digital_binder)

SCAN_ORDER = [
    "erikas-invitation-01", "raifort-01", "professors-research-02",
    "jacinthe-01", "olivia-01", "furisode-girl-01", "tulip-01",
    "iris-fighting-spirit-01", "nemona-01", "iris-fighting-spirit-02",
    "rosas-encouragement-01", "candice-01", "arven-01",
    "cynthias-ambition-02", "honey-s-p-01", "elesa-01", "elesa-02",
    "elesa-03", "jacinthe-02", "nemona-02", "bea-01",
    "cynthias-ambition-01", "karens-conviction-01", "aroma-lady-01",
    "peonia-01", "worker-01", "mela-01", "mistys-spirit-01",
    "zinnias-trust-01", "tate-lizas-training-01", "zinnias-trust-02",
]


def test_trainer_cards_follow_owner_scan_order_on_four_pages():
    manifest = yaml.safe_load((ROOT / "data/binders/waifu.yaml").read_text())
    assert manifest["publication_status"] == "published"
    assert len(manifest["leaves"]) == 4
    assert [leaf["physical_leaf"] for leaf in manifest["leaves"]] == [1, 2, 3, 4]
    assert all("caption" not in leaf for leaf in manifest["leaves"])
    assert [[p["position"] for p in leaf["pockets"]] for leaf in manifest["leaves"]] == [
        list(range(1, 10)) for _ in range(4)
    ]
    pockets = [p for leaf in manifest["leaves"] for p in leaf["pockets"]]
    assert [p["card_id"] for p in pockets if not p.get("empty")] == SCAN_ORDER
    assert len(set(SCAN_ORDER)) == 31
    assert [sum(p.get("empty") is True for p in leaf["pockets"]) for leaf in manifest["leaves"]] == [0, 0, 0, 5]
    assert not {"tate-liza-01", "lance-01", "hilda-01"} & set(SCAN_ORDER)
    for pocket in pockets:
        if pocket.get("empty"):
            continue
        placement = pocket["placement"]
        assert placement["status"] == "confirmed"
        assert not placement.get("physical_state_unknown")
        assert placement["evidence"] == {
            "type": "owner-scan-order", "source": "docs/ledger.md",
            "observed_on": "2027-01-02",
        }


def test_all_trainers_have_honest_local_images_and_scan_languages():
    images = yaml.safe_load((ROOT / "data/card-images.yaml").read_text())["cards"]
    registry = digital_binder.load_registry(ROOT / "docs/card-registry.md")
    for card_id in SCAN_ORDER:
        assert registry[card_id]["language"] == ("ZH" if card_id == "nemona-01" else "JP")
        record = images[card_id]
        assert record["reviewed"] is True
        assert (ROOT / record["asset_path"]).is_file()
        crop = card_id.startswith("elesa-") or card_id == "olivia-01"
        assert record["classification"] == ("photo-crop" if crop else "exact")
        if card_id.startswith("elesa-"):
            assert registry[card_id]["confidence"] == "uncertain"
            assert not registry[card_id]["set"]
            assert not registry[card_id]["number"]
            assert registry[card_id]["card_name"] == "Elesa (custom art)"
            assert "custom" in record["note"].lower()
            assert record["classification"] == "photo-crop"
            assert record["provider"] == "evidence-crop"
            assert record["source_path"].startswith("docs/evidence/")


def test_public_manifest_validates_against_main():
    assert digital_binder.validate_project(ROOT, previous_ref="8cd8919") == []


def test_strict_public_validation_requires_trainer_route(tmp_path):
    errors = digital_binder._validate_public_cutover_routes(tmp_path, {})
    assert "gallery/waifu/index.html: missing public waifu binder route" in errors


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    scratch = tmp_path_factory.mktemp("trainer-public")
    override = scratch / "override.toml"
    override.write_text(f'resourceDir = "{scratch / "resources"}"\n')
    destination = scratch / "public"
    subprocess.run(
        ["hugo", "--config", f"hugo.toml,{override}", "--destination", str(destination), "--quiet"],
        cwd=ROOT, check=True,
    )
    return destination


def test_public_route_is_digital_and_old_photos_are_not_published(site):
    html = (site / "gallery/waifu/index.html").read_text()
    assert 'data-binder="waifu"' in html
    assert html.count('data-card-id="') == 31
    assert html.count('class="binder-pocket is-empty"') == 5
    assert 'class="pocket-state"' not in html
    assert 'class="pocket-states"' not in html
    assert "PDF order" not in html and "PDF-order" not in html
    assert html.count('data-card-name="Elesa (custom art)"') == 3
    assert html.count('data-inspector-placement="Owner’s page-by-page scan order"') == 31
    assert "images/binder/waifu/" not in html
    assert not (site / "images/binder/waifu").exists()
    assert not (site / "gallery/trainer-full-arts-preview/index.html").exists()
    assert digital_binder.validate_public_output(site, require_public_volumes=True) == []
