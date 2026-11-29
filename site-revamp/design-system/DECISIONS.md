# Design decisions — upb-moodle docs site

## Identity

The product is a course-register tool: an MCP server, a CLI and a plugin for the Moodle
instance of POLITEHNICA București. The site borrows the accent the product already used
(`#1f6feb`, the old site's `theme-color` and the left bar of its social image) and turns
it into a dark "course register" identity: a faint timetable grid in the header, monospace
course codes and labels, a boxed `#` marker on section headings, and numbered cards that
read like rows in a register.

Dark-first is deliberate: the product is used from a terminal and from coding agents, and
the old page had a dark variant with the same accent. The palette is shifted slightly
towards navy (`#070B16`) so it belongs to the POLITEHNICA blue rather than to a generic
console theme.

## Design intelligence tool

The `ui-ux-pro-max` design tool was not run for this build. The site is plain HTML and CSS
with no framework and no Tailwind, and the palette had a verified source in the old page
(`site/index.html`, `theme-color` `#1f6feb`) and in the product's own social image. The
system below is hand-built from that accent and labelled as a fallback.

## Adopted

- Background `#070B16`, surfaces `#0E1526` and `#141D33`, text `#E9EFFA`, muted `#A8B7CE`.
- Accent `#5E9CFF` for text and links (7.18:1 on the background); the old blue stays as the
  fill of primary buttons and the brand mark (`#1F5FE0`, white text at 5.57:1).
- A timetable grid in the header (`--color-grid`, 24 px) and numbered cards: the two motifs
  of the register identity.
- A boxed monospace `#` before every section heading: the row marker of a register.
- System fonts only: `system-ui` for prose, `ui-monospace` for commands and labels. No
  external font, CDN, analytics or embed.
- A 1120 px maximum width, a 68ch measure for prose, a sticky table of contents above 1024 px.
- Cards with a 3 px accent top border; facts as a grid of token cards; diagrams on a surface panel.
- Status colours: success `#3FB950`, warning `#D29922`, error `#F85149`.
- A print stylesheet: no header, footer or table of contents, readable measure, expanded
  external links, page breaks before headings.

## Rejected

- A light theme. The product has no light UI to derive one from, and a second theme doubles
  the contrast surface for no verified benefit.
- A centred hero with three identical cards and a gradient blob. The site is a documentation
  surface; the front door is the command block and the harness diagram.
- A search box. The site is static and has no search index; a box that does not search would
  be a dead control.
- A carousel. Nothing essential is hidden behind interaction.
- Screenshots of a product UI. There is no product UI; the diagrams and real command output
  carry the page.
- A faculty-code motif on the home page (`04-ETTI-…`). It would suggest a specific faculty
  as the default audience; the product serves every faculty on curs.upb.ro/2026.

## Contrast (WCAG 2.2 AA, computed from the final tokens)

| Foreground | Background | Ratio | Minimum | Result |
|---|---|---:|---:|---|
| text | bg | 17.03:1 | 4.5:1 | pass |
| text | surface | 15.77:1 | 4.5:1 | pass |
| text | surface-2 | 14.52:1 | 4.5:1 | pass |
| text-muted | bg | 9.67:1 | 4.5:1 | pass |
| text-muted | surface | 8.95:1 | 4.5:1 | pass |
| accent | bg | 7.18:1 | 4.5:1 | pass |
| accent | surface | 6.65:1 | 4.5:1 | pass |
| accent-contrast (white) | accent-strong | 5.57:1 | 4.5:1 | pass |
| success | bg | 7.74:1 | 4.5:1 | pass |
| warning | bg | 7.79:1 | 4.5:1 | pass |
| error | bg | 5.86:1 | 4.5:1 | pass |
| border | bg | 3.56:1 | 3:1 | pass |
| border | surface | 3.30:1 | 3:1 | pass |
| focus | bg | 9.58:1 | 3:1 | pass |
| text | code-bg | 16.33:1 | 4.5:1 | pass |

The numbers come from a standard-library script over `design-tokens.json`; the builder runs
the same pairs as `gate_contrast` on every build.

## Diagrams

Four original SVGs, rendered in both languages:

| Diagram | What it shows | Source |
|---|---|---|
| `harness-map` | five clients, the stdio server, the Moodle REST endpoint and the CLI | hand-written template with the real client names |
| `auth-flow` | UPB Login, `launch.php`, the token redirect, verification and storage | hand-written template; facts from `docs/AUTH.md` |
| `tool-surface` | every tool grouped by area, with read/write/local type | generated from the real `@mcp.tool` annotations |
| `download-layout` | the download folder tree | hand-written template; facts from `src/upb_moodle/materials.py` |

Every SVG carries `role="img"`, `<title>`, `<desc>` and a legend; every page that embeds one
also prints the text alternative under the figure.
