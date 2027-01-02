# Curatorial ledger

An append-only record of **contested** placement decisions and **every** release.

This is not an inventory. It does not track routine, uncontested placement, and it says nothing about cards whose placement was never in doubt. The binder manifests answer intended current pocket placement and whether that placement has been physically confirmed. `first_seen` remains immutable provenance, and this ledger remains the history and reasoning for contested moves, corrections, and releases. It exists to answer one question: *why does this card sit where it sits?* — so that periodic audits under `CURATORIAL_AUDIT_PROMPT.md` do not re-litigate calls that were already argued out.

## How to use this file

**Append only.** Entries are never edited or deleted. When a later audit overturns an earlier call, write a **new** entry that cites the old one — `Elemental Solitude → Legendary Bearing (reverses 2026-08-01)`. The reversal history is the most useful thing in this file; editing in place destroys it.

**What earns an entry**

- A contested call — two or more themes genuinely competed for the card
- A correction — an earlier read was wrong and the card moved
- Every release, contested or not. Letting a card go is the one action that cannot be undone.
- Theme proposals, accepted or rejected, with the §8 test that decided it

A card that obviously belonged where it went gets no entry; routine uncontested placement remains absent from this ledger.

**Vocabulary.** Destinations use names that already exist — Volume 1 and Volume 2 sub-themes; the historical holding-box sections from `content/guides/holding-box.md`; and the Review, Keeper, Trade, and Release architecture adopted in [`Review, Keeper, and Trade Binder Design`](superpowers/specs/2026-09-22-review-keeper-trade-binders-design.md). No parallel naming scheme.

**Card IDs.** Entries cite cards by registry ID from [`card-registry.md`](card-registry.md), written as `Umbreon (umbreon-02)` — species alongside the ID for readability, neither alone. Species names by themselves are ambiguous: Umbreon appears five times across the binder, Mewtwo four, Pikachu seven. A card with no ID gets one at the moment it is first cited here — **except** a card that left the collection before the registry began on 2026-08-01. Those are named in prose without an ID and never receive one; registering a card nobody can produce would be the backfill this file forbids.

**Citations.** `§` references are to `CURATORIAL_AUDIT_PROMPT.md`.

**No backfill.** This ledger restarts 2026-08-01 with the adoption of card IDs. An earlier ledger covering the holding-box sort was superseded and removed; it survives in git at commit `a254855` if the reasoning is ever needed. Moves are not reconstructed from memory — doing so would put fiction into an audit trail.

---

## 2026-08-01 — Swaps executed from the superseded ledger

Not contested placements. These record **movement**, so that a card no longer in the binder is
discoverable by grepping its ID here rather than by being hunted for in a pocket it has left.

The four swaps below were planned in the superseded ledger (git `a254855`) and are recorded now
because they have been **verified as executed**: each page was photographed before the swap
(2026-07-31 shoot) and again after (2026-08-01 reshoot), and the before/after card sets differ by
exactly the one card named. The reasoning for each was argued in the superseded entry and is not
restated.

| Out | In | Verified by |
|---|---|---|
| Ursaring (`ursaring-01`) | Pikachu (`pikachu-06`) | `at_rest_1.webp` → `IMG_6842` |
| Typhlosion (`typhlosion-02`) | Zapdos (`zapdos-01`) | `legendary_bearing_1.webp` → `IMG_6847` |
| Umbreon (`umbreon-03`) | Jasmine's Ampharos (`ampharos-01`) | `elemental_solitude_1.webp` → `IMG_6853` |
| Electrode (`electrode-01`) | Kangaskhan (`kangaskhan-01`) | `companions_2.webp` → `IMG_6858` |

**Destination of the four departed cards is not recorded here**, because it was not observed. They
are out of the binder; whether they went to REDUNDANT, HERITAGE or RELEASE is a separate decision
and earns its own entry when made. `ursaring-01`, `typhlosion-02`, `umbreon-03` and `electrode-01`
keep their IDs and their registry rows regardless — the registry records identity, not location.

### Cinccino (`cinccino-01`) → Quiet Familiarity

The one empty pocket in either volume, on Quiet Familiarity page 2, is now filled. No eviction. The
superseded ledger planned exactly this. Both volumes are now full: 19 pages, 171 cards, no empty
pockets — recorded in `CURATORIAL_AUDIT_PROMPT.md` §2.

### Hoopa EX (`hoopa-02`) — present in Threshold, swap not verifiable

The superseded ledger planned "Hoopa EX → Threshold (out: Kecleon)". Hoopa EX is on the Threshold
page and no Kecleon exists anywhere in the registry, both consistent with that swap having been
carried out.

**It is recorded as unverified** because the Threshold page was never photographed before the
2026-08-01 reshoot, so there is no before state to compare. The displaced Kecleon is named here in
prose only: it left before the registry began, so it falls under the exception in **Card IDs**
above and carries no identifier. It is a historical card, not a registry entry.

### Note on the seven remaining swaps

The superseded ledger accepted eleven swaps. Four are recorded above as executed. The remaining
seven are not recorded here at all: planning is not movement, and an entry claiming a swap that has
not happened would be worse than no entry. Each earns one when it is carried out.

---

## 2026-08-02 — Enduring Presence redefined: power held whole, not time witnessed

A contested definition, not a contested card. Recorded here because every future Enduring
Presence call depends on it and because it **reverses** the test written in
`content/guides/volume-2-refinement.md` on 2026-07-10.

### The conflict

`CURATORIAL_AUDIT_PROMPT.md` §4 defined Enduring Presence as "complete, self-contained forces —
power contained (not expressed), pose suggests continuity." `content/philosophy/themes.md` and the
July refinement guide defined the same theme as *time witnessed*: ruins, weathering, artifacts, a
world shaped around the Pokemon. §5A compounded it by assigning "power contained… complete,
enduring force" to **Legendary Bearing** as well, so the audit prompt contradicted itself as well
as the canonical file.

### What the pages showed

Both Enduring Presence pages were read card by card on 2026-08-02, the first time the artwork was
examined rather than the captions.

`enduring_presence_2.webp` — Machop (`machop-01`), Mew (`mew-05`), Zygarde (`zygarde-01`), Reshiram
(`reshiram-02`), Hoopa (`hoopa-01`), Master Ball (`master-ball-01`), Sandshrew (`sandshrew-02`),
Houndoom (`houndoom-04`), Shaymin (`shaymin-04`). No ruins, architecture, artifacts, weathering or
generations anywhere on the page. Under the time test the entire page failed.

`enduring_presence_1.webp` — Muk (`muk-01`), Vulpix (`vulpix-01`), Groudon (`groudon-03`), Steelix
(`steelix-01`), Blastoise (`blastoise-01`), Jirachi (`jirachi-03`), Joltik (`joltik-02`), Dark
Gengar (`gengar-05`), Bulbasaur (`bulbasaur-03`). Genuinely old *cards* — Neo, e-Card and
Pokédex-number prints — but the *artwork* carries no historical signal either. The refinement
guide anticipated exactly this: "the age of the physical card is not enough by itself."

So the time definition was not describing one drifted page. It had never described the theme as
physically built, in either page.

### The ruling

**§4 is canonical. The time definition is retired.** Enduring Presence is completeness and
containment: finished rather than becoming, power held rather than spent, continuity in the pose.

The Legendary Bearing boundary is redrawn as **encounter versus containment**. `themes.md` already
defined Legendary Bearing as "the power is already complete; the scene is about encountering it,"
so that file needed no change on the Legendary Bearing side — it was the audit prompt's §3 and §5A
that had borrowed Enduring Presence's language, and those were corrected.

Both photographed pages are ratified where they stand. **No card moves.**

### What was rejected

"Contained Power" as a new theme, per §8: it fails test 1 (not a distinct axis — it is the axis
Enduring Presence now owns) and test 4 (solves no classification problem that the redefinition does
not already solve). The page keeps the caption as a page name, not as a theme.

### Reversed by this entry

- `volume-2-refinement.md` "The Power Distinction" and "Enduring Presence Audit", both marked
  superseded in place rather than deleted
- Review-order step 3, "test every Enduring Presence card for evidence of time" — dropped

The Quiet Familiarity and Threshold audits in that guide are untouched and still stand.

---

## 2026-09-20 — World of People boundary clarified; placement changes deferred

The owner selected **environmental emphasis** on the [completed audit checklist](evidence/2026-09-20/validation/completed-checklist.pdf): human-made places are central to World of People; relationships primarily belong in Companions. This resolves the conflict between §3's environmental/non-relational rule and the broader partnership wording previously in `content/philosophy/themes.md`. The philosophy now follows the selected boundary.

This is a definition ruling, not a move of Ralts (`ralts-01`) or any other card. The owner wrote **“no moves”** and **“Review Holding First”** across the proposed swaps and replacement review. No Threshold extractions, cross-theme swaps, or releases are recorded as executed. Squirtle (`squirtle-03`) and Dawn's Stadium (`dawns-stadium-01`) remain in Threshold; the 2026-08-02 Enduring Presence ruling is unchanged.

The holding-box overlaps identified during this audit are additional copies, not evidence that the corresponding binder cards moved. They must not inherit the binder copies' IDs. A separate duplicate-removal review is not a release record. See the [preserved evidence and owner clarifications](evidence/2026-09-20/README.md).

---

## 2026-09-21 — Seven holding-box challenges executed

Governing evidence: the owner-marked [movement checklist](evidence/2026-09-21/validation/completed-movement-checklist.pdf) and five dated [after photographs](evidence/2026-09-21/README.md). Each movement below is verified executed: the checklist marks it moved, and the named incoming card appears on the corresponding after page in a one-for-one exchange.

| In | Destination | Out | Observed holding destination |
|---|---|---|---|
| Litleo (`litleo-01`) | Threshold | Hoopa EX (`hoopa-02`) | EDGE |
| Mudkip (`mudkip-02`) | Threshold | Kasumi's Tears (`kasumis-tears-01`) | HERITAGE |
| Dragonite (`dragonite-03`) | Quiet Familiarity | Dratini (`dratini-02`) | HERITAGE |
| Ursaring (`ursaring-01`) | Companions | Rocket's Trap (`rockets-trap-01`) | HERITAGE |
| Charizard (`charizard-03`) | On the Attack | Snorlax (`snorlax-02`) | EDGE |
| Lucario (`lucario-02`) | On the Attack | Ursaring (`ursaring-02`) | EDGE |
| Blastoise (`blastoise-02`) | Legendary Bearing | N's Plan (`ns-plan-01`) | HERITAGE |

### Identity continuity: Ursaring (`ursaring-01`)

The incoming Radiant Collection RC16/RC25 Ursaring is the same physical identity previously photographed in At Rest and recorded leaving that page on 2026-08-01. At the owner's direction it keeps `ursaring-01`; re-entering in Companions does not create a new registry row.

### Threshold correction

Hoopa EX (`hoopa-02`) is no longer treated as a Threshold anchor. Its rings frame an expressed attack rather than a visible boundary being crossed. Litleo (`litleo-01`) replaces it with an explicit doorway and emergence; Mudkip (`mudkip-02`) replaces Kasumi's Tears with a readable sheltered opening. This reverses the earlier unverified Hoopa/Kecleon placement rationale without claiming that historical Kecleon movement can now be reconstructed.

### Reviewed and declined

Three additional comparisons on the checklist were not executed:

- McDonald's Pikachu 020/M-P did not replace Charmander (`charmander-03`); the owner's note points toward World of People instead.
- Alolan Meowth did not replace Shaymin (`shaymin-03`); the owner's note likewise points toward World of People.
- Mewtwo EX did not replace Groudon (`groudon-01`) because it would add another Mewtwo to Awakened Power.

Those incumbents remain where they were. A comparison is not movement, so none of the three reserve cards receives a registry ID from this decision alone.

No release is recorded. EDGE and HERITAGE are observed holding-box destinations, not disposal states.

---

## 2026-09-22 — Holding reshoot reconciled; Yveltal released

Governing evidence: the complete [holding-sort photograph sequence](evidence/2026-09-22/README.md), its [100-card inventory](2026-09-22-holding-binder-inventory.md), and the owner's follow-up clarifications.

The photographed nine-pocket binder is **interim staging**, not execution of the final Review/Keeper/Trade binder architecture. The 100 photographed cards supersede the earlier 97-entry inventory proposal. No photographed card is currently confirmed available for Trade.

### Mewtwo EX (`mewtwo-05`) and Torterra Lv.X (`torterra-02`) → Keeper, subsection undecided

The superseded proposal placed both cards in Review/REDUNDANT under Awakened Power. The owner instead confirmed permanent Keeper status but deliberately left the Keeper subsection undecided. This is a classification decision, not evidence of final four-pocket Keeper placement.

### Kirlia (`kirlia-01`) remains Beautiful Misfits

The photographed Kirlia sits among Heritage cards because it was found later. The owner explicitly declined a Heritage reassignment; its Beautiful Misfits classification remains unchanged. Its exact set and number remain unresolved, but the photographed physical identity now has a permanent registry ID.

### Yveltal (`yveltal-03`) → RELEASE

The English Steam Siege 65/114 holding copy was physically removed. This is the only Release action confirmed from the sort. It is distinct from Yveltal EX (`yveltal-01`) and Chinese Yveltal (`yveltal-02`) in the thematic binders.

The earlier proposed releases of Yveltal Celebrations, Pokémon Communication, and Piplup from Manaphy & Lucario were **not** executed; all three remain visible in the authoritative holding photographs.

---

## 2026-09-24 — Holding sort executed; five Release proposals redirected to active Trade

Governing evidence: the [six scanned checklist pages and fifteen photographs](evidence/2026-09-24/README.md), the [row-level reconciliation](evidence/2026-09-24/holding-sort-reconciliation.md), and explicit follow-up owner confirmation. The scan's final authorization/count page is absent; the photographs and later owner decisions establish physical placement and classification, not reconstructed checkmarks or a signed scan. The current owned inventory is [105 cards](2026-09-24-holding-sort-current-inventory.md): 36 Review, 64 Keeper, and five actively available in the Trade binder. **No new disposal or exchange is recorded.** The Steam Siege Yveltal (`yveltal-03`) removed on 2026-09-22 remains outside these 105 cards.

### Resolved placements of already-registered identities

The earlier holding-box destinations were provisional. The photographed post-sort state and owner-approved plan now establish:

| Card | Earlier state | Current state / evidence |
|---|---|---|
| Typhlosion (`typhlosion-02`) | outside thematic binder; no destination | Keeper · Heritage, `IMG_7137.HEIC` |
| Umbreon (`umbreon-03`) | outside thematic binder; no destination | Review · REDUNDANT, `IMG_7135.HEIC` |
| Electrode (`electrode-01`) | outside thematic binder; no destination | Review · REDUNDANT, `IMG_7135.HEIC` |
| Hoopa EX (`hoopa-02`) | EDGE after the Threshold swap | Review · REDUNDANT, `IMG_7137.HEIC` |
| Snorlax (`snorlax-02`) | EDGE after the On the Attack swap | Review · REDUNDANT, `IMG_7137.HEIC` |
| Ursaring (`ursaring-02`) | EDGE after the On the Attack swap | Review · REDUNDANT, `IMG_7137.HEIC` |
| Kasumi's Tears (`kasumis-tears-01`) | HERITAGE after the Threshold swap | Keeper · Heritage, `IMG_7141.HEIC` |
| Dratini (`dratini-02`) | HERITAGE after the Quiet Familiarity swap | Keeper · Heritage, `IMG_7141.HEIC` |
| Rocket's Trap (`rockets-trap-01`) | HERITAGE after the Companions swap | Keeper · Heritage, `IMG_7141.HEIC` |
| N's Plan (`ns-plan-01`) | HERITAGE after the Legendary Bearing swap | Keeper · Heritage, `IMG_7141.HEIC` |
| Kirlia (`kirlia-01`) | Keeper · Beautiful Misfits, subsection reaffirmed | Keeper · Beautiful Misfits, `IMG_7138.HEIC` |
| Mewtwo EX (`mewtwo-05`) | Keeper, subsection undecided | Keeper · Beautiful Misfits, `IMG_7138.HEIC` |
| Torterra Lv.X (`torterra-02`) | Keeper, subsection undecided | Keeper · Heritage, `IMG_7140.HEIC` |

The remaining contested subsection decisions and the five unregistered cards newly visible in Review are itemized by dated photographic observation in the reconciliation; this ledger does not invent registry identities from a group photograph. The five cards initially recommended for Release remain owned, and the owner's explicit confirmation makes each **available for Trade now**. Their physical presence in `IMG_7147.HEIC` is not an executed Release. Misdreavus and Emolga EX duplicate comparisons were confirmed in hand by the owner; that does not supply otherwise unread printing metadata.

**Piplup label correction:** the earlier 2026-09-22 entry and the printed checklist called the held Piplup “from Manaphy & Lucario.” `IMG_7147.HEIC` shows **93/130 with a Diamond & Pearl set symbol**. The old product label is retained in its historical entries, not adopted as verified printing or provenance.

## 2026-12-31 — Volume I replacement printings and releases

The owner confirmed that all three swaps below were physically completed on 2026-12-31. The incoming placements are supported by that statement, not by the older published binder-page photographs.

| Out, given away | In | Volume I pocket |
|---|---|---|
| Jirachi V (`jirachi-02`) | English Jirachi V (`jirachi-05`) | `v1-09` pocket 8 |
| Gengar VMAX (`gengar-01`) | English Gengar VMAX (`gengar-06`) | `v1-10` pocket 1 |
| Espeon GX (`espeon-02`) | Japanese Espeon GX (`espeon-03`) | `v1-12` pocket 9 |

Jirachi's SWSH299 number was confirmed by the owner on 2026-12-01. The Gengar 157/264 and Espeon 220/150 SSR numbers were read from the owner's private photographs by the coordinator; neither is an in-hand identity check. The three Chinese cards were given away and are no longer tracked as collection locations, while their permanent registry IDs remain as historical identifiers.

## 2027-01-02 — Owner swaps and binder scans

The owner physically completed these four swaps. Destinations do not add cards to published Holding or Trade pages.

| Out | In | Pocket | Destination |
|---|---|---|---|
| Chinese Blastoise VMAX (`blastoise-02`) | English Blastoise VMAX SWSH103 (`blastoise-03`) | Volume I 12/2 | Owner’s trade binder |
| Groudon 049/131 (`groudon-02`) | Japanese Groudon 084/076 (`groudon-04`) | Volume I 11/2 | Holding |
| Professor’s Research, Willow (`professors-research-01`) | Lillie’s Ribombee 164/159 (`ribombee-01`) | Volume II 4/6 | Holding |
| Houndoom 23/75 (`houndoom-04`) | Holo Houndoom 4/75 (`houndoom-06`) | Volume II 9/8 | Holding |

The owner removed unstamped Solgaleo and a duplicate Crystal Guardians Squirtle (“page 5 stayed”). Shiftry, Smeargle and Snivy go “at the end”. Their page-eight order below is for display, not a verified pocket order.

The 31 Trainer scans are the whole binder, scanned in page and pocket order. The previous entries were PDF slots, not observed physical locations. Tate & Liza, Lance and Hilda leave the sequence. The three Elesa pieces are custom art, not official printings.

The owner confirmed Emolga pages 6–10. The patterned reverse foil in scan 12 matches emolga-40, not emolga-22. Page 11 keeps three Chinese cards; their order below is for display only. Other duplicates leave the sequence. The owner’s research identifies 025/BW-P as never released. The stand-in for 081/BW-P does not establish ownership. Removed IDs remain historical. Private scans are not in-hand printing checks.

### Previous and current slots

- stamped-cards page 3 pocket 3: solgaleo-01 → empty
- stamped-cards page 7 pocket 2: squirtle-05 → empty
- stamped-cards page 8 pocket 1: empty → shiftry-01
- stamped-cards page 8 pocket 2: empty → smeargle-01
- stamped-cards page 8 pocket 3: empty → snivy-04
- waifu page 1 pocket 1: tate-lizas-training-01 → erikas-invitation-01
- waifu page 1 pocket 2: zinnias-trust-01 → raifort-01
- waifu page 1 pocket 3: mistys-spirit-01 → professors-research-02
- waifu page 1 pocket 4: mela-01 → jacinthe-01
- waifu page 1 pocket 5: worker-01 → olivia-01
- waifu page 1 pocket 6: peonia-01 → furisode-girl-01
- waifu page 1 pocket 7: cynthias-ambition-01 → tulip-01
- waifu page 1 pocket 8: karens-conviction-01 → iris-fighting-spirit-01
- waifu page 1 pocket 9: aroma-lady-01 → nemona-01
- waifu page 2 pocket 1: bea-01 → iris-fighting-spirit-02
- waifu page 2 pocket 2: nemona-02 → rosas-encouragement-01
- waifu page 2 pocket 3: jacinthe-02 → candice-01
- waifu page 2 pocket 4: tate-liza-01 → arven-01
- waifu page 2 pocket 5: lance-01 → cynthias-ambition-02
- waifu page 2 pocket 6: arven-01 → honey-s-p-01
- waifu page 2 pocket 7: honey-s-p-01 → elesa-01
- waifu page 2 pocket 8: candice-01 → elesa-02
- waifu page 2 pocket 9: rosas-encouragement-01 → elesa-03
- waifu page 3 pocket 1: iris-fighting-spirit-02 → jacinthe-02
- waifu page 3 pocket 2: nemona-01 → nemona-02
- waifu page 3 pocket 3: iris-fighting-spirit-01 → bea-01
- waifu page 3 pocket 4: tulip-01 → cynthias-ambition-01
- waifu page 3 pocket 5: jacinthe-01 → karens-conviction-01
- waifu page 3 pocket 6: olivia-01 → aroma-lady-01
- waifu page 3 pocket 7: hilda-01 → peonia-01
- waifu page 3 pocket 8: furisode-girl-01 → worker-01
- waifu page 3 pocket 9: professors-research-02 → mela-01
- waifu page 4 pocket 1: raifort-01 → mistys-spirit-01
- waifu page 4 pocket 2: erikas-invitation-01 → zinnias-trust-01
- waifu page 4 pocket 3: empty → tate-lizas-training-01
- waifu page 4 pocket 4: empty → zinnias-trust-02
- emolga-masterset page 6 pocket 3: emolga-22 -> emolga-40
- emolga-masterset page 7 pocket 1: emolga-24 -> emolga-45
- emolga-masterset page 7 pocket 2: emolga-25 -> emolga-46
- emolga-masterset page 7 pocket 3: emolga-26 -> emolga-47
- emolga-masterset page 7 pocket 4: emolga-27 -> emolga-48
- emolga-masterset page 8 pocket 1: emolga-28 -> emolga-24
- emolga-masterset page 8 pocket 2: emolga-29 -> emolga-25
- emolga-masterset page 8 pocket 3: emolga-30 -> emolga-26
- emolga-masterset page 8 pocket 4: emolga-31 -> emolga-27
- emolga-masterset page 9 pocket 1: emolga-32 -> emolga-28
- emolga-masterset page 9 pocket 2: emolga-33 -> emolga-29
- emolga-masterset page 9 pocket 3: emolga-34 -> emolga-30
- emolga-masterset page 9 pocket 4: emolga-35 -> emolga-31
- emolga-masterset page 10 pocket 1: emolga-36 -> emolga-32
- emolga-masterset page 10 pocket 2: emolga-37 -> emolga-33
- emolga-masterset page 10 pocket 3: emolga-38 -> emolga-34
- emolga-masterset page 10 pocket 4: emolga-39 -> emolga-35
- emolga-masterset page 11 pocket 1: emolga-40 → emolga-36
- emolga-masterset page 11 pocket 2: emolga-41 → emolga-42
- emolga-masterset page 11 pocket 3: emolga-42 → emolga-38
- emolga-masterset page 11 pocket 4: emolga-43 → empty

### Card key for the January slot records

- Aroma Lady 086/069 (`aroma-lady-01`)
- Arven 353/190 (`arven-01`)
- Bea 261/184 (`bea-01`)
- Candice 113/098 (`candice-01`)
- Cynthia's Ambition 114/100 (`cynthias-ambition-01`)
- Cynthia's Ambition 239/172 (`cynthias-ambition-02`)
- Elesa (`elesa-01`)
- Elesa (`elesa-02`)
- Elesa (`elesa-03`)
- Emolga 002/024 (`emolga-46`)
- Emolga 006/021 (`emolga-41`)
- Emolga 023/060 (`emolga-33`)
- Emolga 029/086 (`emolga-28`)
- Emolga 032/086 (`emolga-29`)
- Emolga 038/100 (`emolga-25`)
- Emolga 041/SM-P (`emolga-38`)
- Emolga 041/SM-P (`emolga-43`)
- Emolga 042/101 (`emolga-27`)
- Emolga 047/159 (`emolga-47`)
- Emolga 054/195 (`emolga-24`)
- Emolga 057/203 (`emolga-22`)
- Emolga 057/203 (`emolga-40`)
- Emolga 062/060 (`emolga-35`)
- Emolga 066/131 (`emolga-42`)
- Emolga 069/167 (`emolga-26`)
- Emolga 112/086 (`emolga-30`)
- Emolga 116/086 (`emolga-31`)
- Emolga 143/146 (`emolga-34`)
- Emolga 144/414 (`emolga-45`)
- Emolga 145/414 (`emolga-48`)
- Emolga 32/98 (`emolga-39`)
- Emolga 46/146 (`emolga-32`)
- Emolga 46/181 (`emolga-37`)
- Emolga KDJLW-105 (`emolga-36`)
- Erika's Invitation 196/165 (`erikas-invitation-01`)
- Furisode Girl 082/068 (`furisode-girl-01`)
- Hilda (`hilda-01`)
- Honey 157/S-P (`honey-s-p-01`)
- Iris's Fighting Spirit 121/100 (`iris-fighting-spirit-01`)
- Iris's Fighting Spirit 247/193 (`iris-fighting-spirit-02`)
- Jacinthe 108/080 (`jacinthe-02`)
- Jacinthe 116/080 (`jacinthe-01`)
- Karen's Conviction 081/070 (`karens-conviction-01`)
- Lance (`lance-01`)
- Mela 087/066 (`mela-01`)
- Misty's Spirit 108/081 (`mistys-spirit-01`)
- Nemona 1704/04 (`nemona-01`)
- Nemona 343/190 (`nemona-02`)
- Olivia 053/SM-P (`olivia-01`)
- Peonia 082/070 (`peonia-01`)
- Professor's Research 266/184 (`professors-research-02`)
- Raifort 199/187 (`raifort-01`)
- Rosa's Encouragement 115/080 (`rosas-encouragement-01`)
- Shiftry 12/92 (`shiftry-01`)
- Smeargle 39/101 (`smeargle-01`)
- Snivy 034/BW-P (`snivy-04`)
- Solgaleo 89/149 (`solgaleo-01`)
- Squirtle 63/100 (`squirtle-05`)
- Tate & Liza (`tate-liza-01`)
- Tate & Liza's Training 103/076 (`tate-lizas-training-01`)
- Tulip 092/066 (`tulip-01`)
- Worker 111/098 (`worker-01`)
- Zinnia's Trust 102/076 (`zinnias-trust-01`)
- Zinnia's Trust 112/076 (`zinnias-trust-02`)
