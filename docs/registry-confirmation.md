# Registry confirmation worklist

Generated from `docs/card-registry.md` by `python3 scripts/check-registry.py docs/card-registry.md --worklist --write`. Every section below is recomputed from the registry except "4. Gaps and known issues", which is hand-written; regeneration reads the previous version of this document and carries that section forward automatically.

**Honest numbers, recomputed from the current file.** 400 rows total. 242 `photo` (60.5%), 14 `uncertain` (3.5%). 379 rows have both `set` and `number` read (94.8%) — 4 have `number` only, 8 have `set` only, 9 have neither field. The confirmation queue (section 3) holds 14 rows across 11 species: 2 clusters (5 rows) and 9 singletons.

## 1. Blocked — species unreadable

None. The registry has no state for a card that was seen but never identified to species -- every row that exists already carries one -- so this section is always empty.

## 2. Duplicate printing candidates

**17 found:**

- emolga-01 / emolga-31: Emolga sv11B 116/086 JP
- emolga-02 / emolga-04: Emolga McDonald's Collection 2012 6/12 EN
- emolga-06 / emolga-41: Emolga Victini Formation Deck 006/021 JP
- emolga-20 / emolga-37: Emolga Team Up 46/181 EN
- emolga-22 / emolga-40: Emolga Evolving Skies 057/203 EN
- emolga-38 / emolga-43: Emolga SM-P 041/SM-P ZH
- emolga-39 / emolga-44: Emolga Emerging Powers 32/98 EN
- empoleon-07 / empoleon-15: Empoleon DP1 DPBP#456 JP
- empoleon-11 / empoleon-12: Empoleon BREAKthrough 38/162 EN
- empoleon-11 / empoleon-20: Empoleon BREAKthrough 38/162 EN
- empoleon-12 / empoleon-20: Empoleon BREAKthrough 38/162 EN
- empoleon-13 / empoleon-21: Empoleon Phantasmal Flames 070/094 EN
- empoleon-13 / empoleon-23: Empoleon Phantasmal Flames 070/094 EN
- empoleon-21 / empoleon-23: Empoleon Phantasmal Flames 070/094 EN
- empoleon-14 / empoleon-22: Empoleon Inferno X 058/080 JP
- piplup-02 / piplup-04: Piplup Majestic Dawn 71/100 EN
- squirtle-04 / squirtle-05: Squirtle Crystal Guardians 63/100 EN

Take that as a weak result, not a clean bill of health. The check requires all four fields — `species`, `set`, `number`, `language` — to match on two rows, and only **379 of 400 rows (94.8%)** have both `set` and `number` read. The remaining 21 rows (5.2%) are missing one or both fields and are structurally invisible to this check: two physical duplicates sitting in the registry right now would not be flagged unless both happened to land among those 379 fully identified rows.

## 3. Confirmation queue — clusters first

14 rows, 11 species. **2 species (5 rows) hold two or more unresolved rows** and lead the list, because that is where an undetected duplicate printing could hide. The remaining 9 species have a single unresolved row each.

The "Unreadable" column is the row's own `notes` field: what specifically blocked the read.

### Clusters (species with 2+ unresolved rows)

**elesa** (3)

| ID | Card name | Source image | Unreadable |
|---|---|---|---|
| elesa-01 | Elesa (custom art) (JP) | owner | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |
| elesa-02 | Elesa (custom art) (JP) | owner | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |
| elesa-03 | Elesa (custom art) (JP) | owner | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |

**emolga** (2)

| ID | Card name | Source image | Unreadable |
|---|---|---|---|
| emolga-36 | 电飞鼠 (ZH) | emolga_10.webp | Identified from owner scan received 2027-01-02; printed number KDJLW-105 visible. Chinese stat-style object; not established as standard Pokémon TCG printing. Not checked in hand. |
| emolga-42 | 电飞鼠 (ZH) | emolga_11.webp | Chinese-language flower-lined water artwork; set code not confidently legible. |

### Singletons (9 species, one unresolved row each)

| ID | Card name | Source image | Unreadable |
|---|---|---|---|
| blastoise-02 | 水箭龟VMAX (ZH) | IMG_7080.jpeg | holding photo R1C5; Chinese-language VMAX using SWSH103 artwork; exact Chinese set and number unresolved; entered Legendary Bearing p2 in verified 2026-09-21 swap |
| empoleon-08 | Empoleon (custom art) (N/A) | owner's | This custom piece is not an official card; artist unknown. It has no printed language, set or number; approved owner crop used. No in-hand check. |
| hilda-01 |  (JP) | trainers.pdf | PDF candidate White Flare 173 |
| jirachi-04 | 七夜のジラーチ (JP) | IMG_6865.HEIC | Private scan 2027-01-02 shows the 10th movie logo, not the previously attributed Temple of Anger printing. Earlier observation: みらいよち/はめつのねがい attacks, distinct from jirachi-01..03, no number printed, checked in hand 2026-09-19 |
| kirlia-01 | キルリア (JP) | IMG_7119.HEIC | holding copy; exact set and number unresolved; owner confirmed Beautiful Misfits classification |
| lance-01 |  (JP) | trainers.pdf | PDF candidate Paradigm Trigger 114 |
| tate-liza-01 |  (JP) | trainers.pdf | PDF candidate Sky-Splitting Charisma 103; not Tate & Liza's Training |
| typhlosion-02 | バクフーン (JP) | legendary_bearing_1.webp | Lv.46 print, distinct from typhlosion-01, vintage Pokedex-number print, era not identifiable |
| umbreon-03 | Umbreon (EN) | elemental_solitude_1.webp | Confuse Ray/Shadow Shutdown, distinct from umbreon-01/02, set code not textual |

## 4. Gaps and known issues

**The volume-2 page naming is resolved — do not "fix" it again.** Some registry `first_seen`
values name a photo file that depicts a *different* binder page than the filename suggests. This
was once a live defect. It is not one now, and the correction is already in place.

What happened: the earlier "quiet_familiarity_2 does not exist" claim was wrong. Quiet Familiarity
page 2 does exist — it is on the binder shelf and was photographed in the original 18-image pass —
but it was stored under the filename `enduring_presence_1.webp`, and everything downstream
inherited the error. The gallery refresh fixed the downstream side: filenames and captions under
`content/` and `static/images/binder/` now describe what they actually show.

The registry's `first_seen` values were deliberately *not* changed. `first_seen` is immutable
provenance — it records which file a row was first read from, and that is a historical fact that
stays true no matter what the file is later understood to depict or renamed to. Rewriting it to
match the corrected filenames would destroy the audit trail and make the registry unverifiable
against the original pass. **If you are tempted to "helpfully" align `first_seen` with the current
filenames: don't. That is the bug, not the fix.**

The correction instead lives in `PAGE_ORDER` in `scripts/check-registry.py`, which maps each
`first_seen` filename to the page it truly depicts. Across volume 2 the mapping is off by one:

| Registry `first_seen` | Page it actually depicts |
|---|---|
| `enduring_presence_1.webp` | V2 · Quiet Familiarity p2 |
| `enduring_presence_2.webp` | V2 · Enduring Presence p1 |
| `threshold_1.webp` | V2 · Enduring Presence p2 |
| `IMG_6865.HEIC` | V2 · Threshold |

Two independent lines of evidence fix that offset, and both still hold. First, contents: eight
rows whose `first_seen` is `enduring_presence_1.webp` are Umbreon, Ditto, Snorlax, Arcanine,
Dragonair, Celebi, Togepi and Mudkip. Cinccino is a later `IMG_6860.HEIC` swap-in on the same
Quiet Familiarity p2 page, not an original `enduring_presence_1.webp` row. This is not
Enduring Presence. Second, divider order: in Volume 1 section dividers consistently precede the
pages they name (confirmed across the reshoot). `IMG_6864` is the "THRESHOLD" divider, immediately
followed by `IMG_6865`; the registry's `threshold_1.webp` matches `IMG_6863`, the frame *before*
that divider. Same offset, reached two different ways.

**The single empty pocket was where the earlier ledger said it was.** It was on Quiet Familiarity
p2 (`first_seen` `enduring_presence_1.webp`), exactly as `docs/ledger.md` recorded before a
previous analysis second-guessed it based on a filename. That pocket is no longer empty — the
planned Cinccino AR placement (recorded in the holding-box placement analysis, since retired; it
survives in git at commit `a254855`) has been executed; it is now `cinccino-01`. The binder holds
19 card pages × 9 pockets = 171 cards, no empty pockets anywhere.

**No registry row was ever affected by any of this.** `first_seen` names a source *file*, not a
theme or a shelf location, so every row stayed literally true throughout — the file
`enduring_presence_1.webp` really was the row's source image, regardless of which page that file
turned out to be a photo of. This is the clearest evidence the no-location design decision was
correct: a naming error in the photo pipeline could not corrupt the registry, only the captions
downstream of it. Those captions have since been corrected, and the residue is confined to
`first_seen`, where it is intentional and `PAGE_ORDER` accounts for it.

The original Volume I/II reconciliation counted 171 occupied thematic pockets and 14 other
registered identities at that point. This historical split no longer describes the entire registry:
Stamped Cards, Emolga, and Trainer Full Arts have since added rows, and the generated sections
above now report the current totals. The [2026-09-24 sort](2026-09-24-holding-sort-current-inventory.md)
photographs confirmed 13 of those *original* 14 identities still owned outside the thematic
volumes; one had a previously confirmed removal. The registry records identity, not current
location; do not infer today's ownership or page from row counts.

Radiant Collection Ursaring (`ursaring-01`) is no longer a departed card. The owner identified the
RC16/RC25 card entering Companions on 2026-09-21 as that same physical identity, so it keeps its ID
and re-enters without a new row.

**Historical reconciliation of 14 identities outside Volume I/II at the September sort.**
The recorded states below combine the append-only ledger with the dated
[post-sort evidence](evidence/2026-09-24/README.md).
Absence from the thematic binders does not establish release; only Steam Siege
Yveltal (`yveltal-03`) has an executed removal record. The five newly available Trade cards
are distinct physical copies, not aliases of existing registry rows.

| ID | Card | Former page | Replaced by | Latest recorded state |
|---|---|---|---|---|
| typhlosion-02 | バクフーン (JP) | Legendary Bearing p1 | Zapdos (`zapdos-01`) | Keeper · Heritage; IMG_7137 |
| umbreon-03 | Umbreon (EN) | Elemental Solitude | Ampharos (`ampharos-01`) | Review · REDUNDANT; IMG_7135 |
| electrode-01 | マルマイン (JP) | Companions p2 | Kangaskhan (`kangaskhan-01`) | Review · REDUNDANT; IMG_7135 |
| hoopa-02 | Hoopa EX (EN) | Threshold | Litleo (`litleo-01`) | Review · REDUNDANT; IMG_7137 |
| kasumis-tears-01 | カスミのなみだ (JP) | Threshold | Mudkip (`mudkip-02`) | Keeper · Heritage; IMG_7141 |
| dratini-02 | Dratini (EN) | Quiet Familiarity p1 | Dragonite (`dragonite-03`) | Keeper · Heritage; IMG_7141 |
| rockets-trap-01 | ロケット団のワナ (JP) | Companions p2 | Ursaring (`ursaring-01`) | Keeper · Heritage; IMG_7141 |
| snorlax-02 | カビゴンVMAX (JP) | On the Attack | Charizard (`charizard-03`) | Review · REDUNDANT; IMG_7137 |
| ursaring-02 | リングマ (JP) | On the Attack | Lucario (`lucario-02`) | Review · REDUNDANT; IMG_7137 |
| ns-plan-01 | N's Plan (EN) | Legendary Bearing p2 | Blastoise (`blastoise-02`) | Keeper · Heritage; IMG_7141 |
| kirlia-01 | キルリア (JP) | — | — | Beautiful Misfits |
| mewtwo-05 | Mewtwo EX (EN) | — | — | Keeper · Beautiful Misfits; IMG_7138 |
| torterra-02 | ドダイトス LV.X (JP) | — | — | Keeper · Heritage; IMG_7140 |
| yveltal-03 | Yveltal (EN) | — | — | RELEASE — physically removed 2026-09-22 |

Kirlia's Beautiful Misfits classification is physically corroborated by `IMG_7138.HEIC`;
its exact set and number remain unresolved.

**One binder page had never been photographed at all**, and was entirely absent from pass 1 —
9 cards, seeded from the reshoot as `dawns-stadium-01` through the rest of the `IMG_6865.HEIC`
group (see the cluster and singleton tables above for the individual rows). It is now fully in the
registry.

## 5. Cards no longer in the binder

Not derivable here. The registry records what a card **is**, never where it sits, so a row gives no sign that its card has left the binder. Movement lives in `ledger.md`: grep it for an ID to see whether that card was swapped out. Any list of departed cards in this document is hand-written; put it in section 4, which is carried forward automatically when this document is regenerated.

## 6. Confirmation queue by page

The same rows as section 3, grouped by historical `first_seen` source-image mapping for the original Volume I/II walk. Known pages are in original binder order; a page with nothing unresolved is omitted. Newer Stamped, Emolga, and Trainer sources may appear as 'Unmapped source image', not their published page. For current published placement and owner review use `docs/card-validation-checklist.md` instead.

Photographs record what was on a page when the shoot happened, so a card since swapped out can still appear under its old page. Multiple movements are now recorded; check `ledger.md` before hunting for a card that is no longer there.

### V1 · Legendary Bearing p1

| ID | Card name | Unreadable |
|---|---|---|
| typhlosion-02 | バクフーン (JP) | Lv.46 print, distinct from typhlosion-01, vintage Pokedex-number print, era not identifiable |

### V1 · Elemental Solitude

| ID | Card name | Unreadable |
|---|---|---|
| umbreon-03 | Umbreon (EN) | Confuse Ray/Shadow Shutdown, distinct from umbreon-01/02, set code not textual |

### V2 · Threshold

| ID | Card name | Unreadable |
|---|---|---|
| jirachi-04 | 七夜のジラーチ (JP) | Private scan 2027-01-02 shows the 10th movie logo, not the previously attributed Temple of Anger printing. Earlier observation: みらいよち/はめつのねがい attacks, distinct from jirachi-01..03, no number printed, checked in hand 2026-09-19 |

### Unmapped source image · IMG_7080.jpeg

| ID | Card name | Unreadable |
|---|---|---|
| blastoise-02 | 水箭龟VMAX (ZH) | holding photo R1C5; Chinese-language VMAX using SWSH103 artwork; exact Chinese set and number unresolved; entered Legendary Bearing p2 in verified 2026-09-21 swap |

### Unmapped source image · IMG_7119.HEIC

| ID | Card name | Unreadable |
|---|---|---|
| kirlia-01 | キルリア (JP) | holding copy; exact set and number unresolved; owner confirmed Beautiful Misfits classification |

### Unmapped source image · emolga_10.webp

| ID | Card name | Unreadable |
|---|---|---|
| emolga-36 | 电飞鼠 (ZH) | Identified from owner scan received 2027-01-02; printed number KDJLW-105 visible. Chinese stat-style object; not established as standard Pokémon TCG printing. Not checked in hand. |

### Unmapped source image · emolga_11.webp

| ID | Card name | Unreadable |
|---|---|---|
| emolga-42 | 电飞鼠 (ZH) | Chinese-language flower-lined water artwork; set code not confidently legible. |

### Unmapped source image · owner

| ID | Card name | Unreadable |
|---|---|---|
| elesa-01 | Elesa (custom art) (JP) | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |
| elesa-02 | Elesa (custom art) (JP) | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |
| elesa-03 | Elesa (custom art) (JP) | Custom piece, not an official Pokémon card. Japanese text visible; no official set or number assigned. Approved metadata-stripped owner card-only crop; artist not verified. No in-hand check. |

### Unmapped source image · owner's

| ID | Card name | Unreadable |
|---|---|---|
| empoleon-08 | Empoleon (custom art) (N/A) | This custom piece is not an official card; artist unknown. It has no printed language, set or number; approved owner crop used. No in-hand check. |

### Unmapped source image · trainers.pdf

| ID | Card name | Unreadable |
|---|---|---|
| hilda-01 |  (JP) | PDF candidate White Flare 173 |
| lance-01 |  (JP) | PDF candidate Paradigm Trigger 114 |
| tate-liza-01 |  (JP) | PDF candidate Sky-Splitting Charisma 103; not Tate & Liza's Training |

