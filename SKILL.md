---
name: "premium-presentation-design"
description: Turns a rough presentation or a presentation script into a premium, pixel-precise slide deck - one colour, one font family, light or dark, with or without icons. Use this whenever someone asks to create, design, redesign, restyle or make variations of a presentation, PPTX or slide deck, or uploads a rough deck or speaking script, including "make it look professional", even if this skill is not named. It asks four style questions before building, then builds with bundled scripts.
---

# Premium presentation design

The target is a deck that looks like a top studio made it. That comes from restraint and precision: one colour, one font family, a strict grid, clear hierarchy and plenty of space. When in doubt, remove decoration.

**Read `references/house-style.md` and look at `references/house-style.jpg` first. It is the default look and wins over any rule below.** Names on a cover always go in a box.

## 0. Ask first
Before building, ask all four questions in one message, as tappable options if the tool exists. If the tool takes only three questions per call, ask them in a short numbered list instead, so none is dropped. Then wait.

1. **Colour theme:** Blue, Purple, Emerald or Teal
2. **Mode:** Light or Dark
3. **Font style:** Sans serif (Inter or Poppins) or Serif (Cambria)
4. **Icons:** Yes or No

- Skip a question already answered in the request. Never ask again for later edits to the same deck.
- "You choose" or "don't ask" means Blue, Light, Inter, Icons Yes. Say so in the reply.
- A colour outside the list is fine: build the same set of shades from it.
- Ask nothing else unless the content itself is missing.

## 1. Content
Read everything uploaded first. If there is no content, ask for it.

**Uploaded presentation: change the design only (strict).** Never add, delete, rewrite, shorten, merge, reorder or "fix" any text or content. Keep every word, number, name, punctuation mark, line of notes and the slide order. Keep images, charts and tables, restyled. Do not add section labels, subtitles or summaries. The only extra text is page numbers and the house-style section pills and footer. A section pill may only hold text already on that slide; otherwise leave it out. Report typos and conflicting facts in the reply and leave them as they are. Edit text only if the user asks for that edit.

**Script only (no deck):** one main idea per slide, in script order. Short headings and key points on the slide, full script text in speaker notes. Aim for about one slide per minute. Add no facts, names, numbers or claims.

**Deck and script:** the deck supplies the slide text, the script supplies the notes. Point out disagreements.

Before designing, write a slide map: slide number, title, number of items, chosen layout. After building, extract the text of the input and output slide by slide and compare them.

## 2. One font family everywhere (strict)
Inter (default, closest to the reference), Poppins or Cambria (serif). One family for every text, including bullets and notes.
Main headings SemiBold, sub-headings Medium if used, everything else Regular. **Serif means every title and heading is serif (strict):** cover title, slide titles, card headings, labels and theme heading and body fonts are all Cambria. Cambria ships with Microsoft Office and has no SemiBold, so use the family name `Cambria` and build hierarchy with size and colour. Use Lora only if the user names it, and then it must be installed on the presenting computer.
**Never Bold**: `b="0"`, and pick weights by family name (`Inter SemiBold`).
The computer presenting must have the font, so embed it, ship the files with their licence, or supply a PDF too.

## 3. Type and tracking
Sizes live in `scripts/tokens.py` (13.333 x 7.5): cover 96, slide title 46, card heading 26, metric 27, body 17 (floor 15), footer 13.
**Tight tracking is what makes type look designed.** Headings -3% Inter, -2.2% Poppins, -0.5% Cambria; body -1.2%, -0.8%, 0. Kerning on.
Letters must never touch: inspect the cover name and titles at full size. If they do, ease that family's value toward 0.
One scale for the whole deck (1.0, .96, .92, .88). Never shrink one card.

## 4. Colour: one hue per deck
Use only shades of the chosen hue plus neutrals. No second accent.

| Theme | Primary | Deep | Light tint | Light border | Dark accent | Dark tint |
|---|---|---|---|---|---|---|
| Blue | `2563EB` | `1D4ED8` | `DBEAFE` | `BFDBFE` | `60A5FA` | `172554` |
| Purple | `6D28D9` | `5B21B6` | `EDE9FE` | `DDD6FE` | `A78BFA` | `2E1065` |
| Emerald | `047857` | `065F46` | `D1FAE5` | `A7F3D0` | `34D399` | `022C22` |
| Teal | `0F766E` | `115E59` | `CCFBF1` | `99F6E4` | `2DD4BF` | `042F2E` |

| Neutral | Light | Dark |
|---|---|---|
| Background | `F8FAFD` | `0B1020` |
| Card | `FFFFFF` | `131A2E` |
| Card border | Light border | `27314D` |
| Headings | `0F172A` | `F8FAFC` |
| Body | `334155` | `CBD5E1` |
| Muted | `64748B` | `94A3B8` |

Light mode: icons and numbers in Primary on Light tint; soft shadow (blur 18 pt, offset 4 pt, 8% opacity); dark panels as set out in the house style.
Dark mode: icons and numbers in Dark accent on Dark tint; no shadows.
Pill: Primary fill, white text.

## 5. Build with the engine
Do not hand-place shapes. Write a JSON spec (see `examples/spec.json`) and run:

```
python scripts/setup_fonts.py inter|poppins|cambria   # first, every session
python scripts/analyze_reference.py ref.pptx        # only if a reference deck is given
python scripts/build.py spec.json out.pptx
python scripts/lint.py out.pptx [original.pptx]     # original = strict text comparison
sh scripts/render.sh out.pptx render/               # then look at render/grid.jpg
```
Needs python-pptx, lxml, Pillow, numpy, LibreOffice, poppler, ImageMagick and the chosen font.

## 6. Design rules
Read `references/design-dna.md` before writing the spec.

## 7. Icons
If Yes, one outline set (Lucide or Phosphor), passed as a card `logo`. Real logos the user supplied beat icons. If No, none.

## 8. Writing the spec
- `cover`: `kicker`, `title`, `subtitle`.
- `cards`: `title`, optional `logo` (top right), `rows`: a list of rows of cards.
- Card fields: `title`, `title_accent`, `body`, `bullets`, `metric`, `logo`, `image`, `aside`, all optional. Also `notes` on a slide.
- Image paths are relative to the spec. Extract pictures from an uploaded deck and reuse them.
- Card arrangement follows meaning: peers share a row, the current or most important item gets its own full-width row.
- 2 items: one row. 3: 2 + 1. 4: 2 x 2. 5: 3 + 2. 6: 3 x 2. More: split (script decks) or ask.
- Charts, tables and process flows are not in the engine yet. Add them with python-pptx using the same tokens, and keep them native.

## 9. Background and transitions
`scripts/art.py` draws soft waves and a top-right aurora ribbon in the theme hue. Transitions rotate Fade, Push, Wipe.

## 10. Check before delivering
1. `lint.py` prints LINT OK and the pptx passes validation.
2. Open the grid image and every slide: no clipping, broken words, lone words, stretched logos or decoration crossing text.
3. Compare side by side with the reference: title weight and size, card rhythm, amount of glow, empty space. Fix the biggest difference, rebuild, look again. Stop after three rounds.
4. Report typos and conflicting facts, unrun checks and any font substitution. A LibreOffice render is not PowerPoint.
