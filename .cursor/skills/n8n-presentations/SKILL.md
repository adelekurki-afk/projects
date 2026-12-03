---
name: n8n-presentations
description: Build on-brand n8n presentations, slides, and decks using the official n8n brand system (n8ndesign.md). Use whenever the user asks for a presentation, deck, slides, keynote, pitch, event or webinar slides, or wants an existing deck checked or fixed against the n8n brand.
---

# n8n presentations

Make every slide follow the n8n brand system. The source of truth is `n8ndesign.md` in this folder, a verbatim copy of the file published at https://guidelines.n8n.design/build-with-ai. This skill adds the slide-specific decisions that file leaves open, plus a coded starter deck.

## Before you start

1. Read `n8ndesign.md` in full. Follow it exactly: colors, spacing, type, logo usage, and tone of voice. If something isn't covered there or here, ask the user instead of guessing.
2. Ask (or infer from the request) three things:
   - **Audience and use:** internal, customer or partner, conference stage, webinar.
   - **Graphic Mode:** Light by default, Dark for enterprise and customer-facing deliverables. Maker only for workshops and work-in-progress material, and confirm with the user first (see "Maker mode" below).
   - **Output:** a coded HTML deck (default, uses `template/deck.html`), or content for the brand team's official Figma Slides or Google Slides templates. If the user wants Figma or Google Slides, write the slide-by-slide content and layout choice for each slide and point them to the official template from the brand team. Do not rebuild those templates in another tool.
3. Check the copy of `n8ndesign.md` is current if you have network access: `bash scripts/sync-brand.sh --check`. If it reports a newer version, run `bash scripts/sync-brand.sh` and re-read the file.

## Building a coded deck

Copy `template/` to the user's working folder (for example `decks/<deck-name>/`), then edit `deck.html`. Keep the `assets/` folder next to it.

The template already implements the rules below: the 1920×1080 grid, mode tokens, type styles, connected and standalone capsules, deboss, dot grid, logo selection per background, keyboard navigation, and one-slide-per-page PDF printing. Reuse its classes. Do not add new colors, sizes, radii, or spacing.

- Open `deck.html` in a browser. Arrow keys, Page Up/Down, and Space move between slides. `M` toggles Light and Dark. `?mode=dark` in the URL sets the mode, and `#5` jumps to slide 5.
- To export a PDF, print from Chrome with "Background graphics" on. Each slide prints as one 1920×1080 page.
- Delete the layouts you don't use. Duplicate a `<section class="slide">` to add slides.

### Fonts

The n8n Baumer fonts are licensed and are not in this repo. The template looks for them in this order: installed on the machine (`n8n Baumer Uniwidth`, `n8n Baumer Mono`), then `assets/fonts/n8nBaumerUniwidth.woff2` and `assets/fonts/n8nBaumerMono.woff2`, then a system fallback. If the fonts are not available, say so in your hand-off: the deck will not be on-brand until they are installed. Never substitute another typeface and call it final.

### Logo

Use only the official SVGs in `template/assets/logo/` (downloaded unchanged from the brand portal by `scripts/sync-brand.sh`). Never draw, trace, or recolor the logo.

The template picks the logo variant per slide automatically from the slide background. Mark each logo with `data-logo="lockup"` or `data-logo="symbol"` and leave `src` to the script.

- **Full lockup** on the title slide and the end slide, so the deck is recognizable on its own.
- **Symbol only** in the corner of content slides, where the lockup is already close by.

## Slide grid

Every slide is 1920×1080, built on a cross grid from the rules in section 4 of `n8ndesign.md`:

- Outer margin: 120px (`Spacing/Space-120px`).
- Content area: 1680×840, divided into **10 columns × 5 rows of 168×168px square cells**, no gutters.
- Grid lines therefore fall at x = 120, 288, 456, 624, 792, 960, 1128, 1296, 1464, 1632, 1800 and y = 120, 288, 456, 624, 792, 960.
- Dot grid: dots every 56px (one third of a cell), aligned so dots land on every grid line.
- Every element starts and ends on a grid line. In the template, place elements with `grid-column` and `grid-row` on the slide's `.grid` container.
- The cross grid is never visible in the output. The dot grid is a visible graphic device and is fine.

If a slide needs a different aspect ratio (for example a stage screen), rebuild the grid with the same method: margin from the spacing scale, then equal cells that are multiples of 8. Tell the user the grid you chose.

## Slide type scale

The `n8ndesign.md` type scale is written for web and social. Slides are read from a distance, so this skill uses the larger end of the same scale and never goes below 24px.

| Use on slide | Style from n8ndesign.md | Size / line height |
| --- | --- | --- |
| Title slide headline | `display-sm` (or `display-md` for 1 to 3 words) | 120/108 (160/144) |
| Section divider headline | `display-sm` | 120/108 |
| Slide headline | `heading-x-x-x-lg` | 80/80 |
| Slide headline, long or dense slides | `heading-x-x-lg` | 56/56 |
| Subheadline, card titles | `heading-md` | 32/36 |
| Body copy | n8n Baumer Regular at `heading-md` metrics | 32/36 |
| Small print, sources, captions | n8n Baumer Regular at `heading-x-sm` metrics | 24/24 |
| Capsule labels | `mono-social-md` (or `mono-social-lg` on title slides) | 24/28 (32/36) |
| Big numbers on metric slides | `display-sm` | 120/108 |

Body copy at 32px Regular and captions at 24px Regular reuse headline sizes with the Body weight, because the 14 to 18px body styles are unreadable on a projected slide. This is a slide-specific decision, not yet part of n8ndesign.md. Mention it in your hand-off so the brand team can confirm it.

Headlines use `text-wrap: balance`. Body copy uses `text-wrap: pretty`. Standard ligatures are always on.

## Layouts in the template

Pick the layout that fits the content. Keep one idea per slide.

| Layout | Use for | Notes |
| --- | --- | --- |
| `title` | Opening slide | Connected capsules (category in pink, date in gray), Display headline over the dot grid, full lockup |
| `section` | Chapter dividers | `Background/Accent Pink`, black text and logo in Light mode |
| `statement` | One key message | Headline in a Deboss L container |
| `agenda` | Agenda, numbered lists | Up to 5 items, one per grid row |
| `text-media` | Explanation plus screenshot or photo | Text on the left 4 columns, media on the right 5 columns with `Radius/XL` |
| `metrics` | Up to 3 numbers | Each number in a Deboss M card with a short label and a source line |
| `workflow` | How something works, step by step | Connected node cards that echo the n8n canvas |
| `quote` | Customer or community quote | Attribution in a standalone capsule with crosshairs |
| `end` | Closing slide | Full lockup, one call to action, contact or link |

## Content rules for slides

These come from section 5 of `n8ndesign.md`, applied to decks:

- Sentence case for every slide title. Lowercase n8n. American English. No exclamation marks, ampersands, or emojis.
- Capsules hold short labels only: a date, a location, a category, an event name. Never a sentence.
- One capsule style per slide: connected capsules with dots for a row, standalone with crosshairs for single or stacked capsules.
- Never invent numbers, quotes, customer names, or logos. Leave a clearly labeled placeholder such as `[SOURCE NEEDED]` and list every placeholder in your hand-off.
- Prefer real product screenshots and workflows over abstract illustrations (product-led pillar).
- Pink is a fill, not a text color, in Light mode. One pink accent per slide is usually enough.

## Maker mode

Maker mode has a known contrast problem (`Type/Primary` on `Background/Primary` is 1.73:1, see section 7 of `n8ndesign.md`). The template supports `?mode=maker`, but before delivering a Maker deck, confirm with the user and keep text inside `Background/Tertiary` panels. Maker slides contain no photography or images.

## Hand-off checklist

Run the checklist in section 6 of `n8ndesign.md`, plus:

- [ ] Every slide is 1920×1080 and every element sits on the 10×5 grid
- [ ] No text smaller than 24px
- [ ] Full lockup on the title and end slides, symbol on content slides, variant matches the background
- [ ] Fonts installed, or the missing fonts are called out
- [ ] All placeholders (`[SOURCE NEEDED]`, image placeholders) listed for the user
- [ ] Slide-specific decisions you made that n8ndesign.md doesn't cover are listed for the user
- [ ] You looked at a rendered screenshot of every slide in both the chosen mode and at the printed PDF size

To screenshot every slide headlessly: `node scripts/screenshot.mjs <path-to-deck.html> <output-dir> [light|dark|maker]`. It needs the `playwright` package resolvable from where it runs; if it isn't, copy the script into a scratch folder, run `npm i playwright && npx playwright install chromium` there, and run it from that folder.
