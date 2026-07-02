---
name: HD Research Hub
system: Sunrise Hope
voice: warm, plain-spoken, honest, hopeful, non-clinical
colors:
  primary: "#f59e0b"
  secondary: "#92400e"
  accent: "#fb7185"
  background: "#fdf9e9"
  surface: "#ffffff"
  text: "#1c1c13"
  muted: "#a3a3a3"
  bg_cream: "#f8f4e4"
  amber_600: "#d97706"
  amber_700: "#b45309"
  success: "#dcfce7"
typography:
  body: Inter
  body_size: 18px
  mono: JetBrains Mono
  icons: Material Symbols Outlined
spacing:
  base: 4px
  section_y: 64px
  card_padding: 24px
rounded:
  card: 16px
  pill: 999px
  button: 8px
layout:
  approach: mobile-first
  content_container: max-w-5xl
  nav_container: max-w-7xl
principles:
  - no em dashes
  - no anxiety-driven dashboards or doom statistics
  - always disclaim AI-generated content
  - every data point links back to its source
  - accessible by default (skip link, focus rings, reduced-motion)
---

# HD Research Hub — Design System

> **Sunrise Hope** — a warm, calm, trustworthy design language for an open
> Huntington's Disease research and education platform. The tone is hopeful and
> human-centered: this is a research tool that serves patients, caregivers,
> researchers, and curious learners against the same knowledge base. Lead with
> progress, never with doom.

## Brand

- **Name:** HD Research Hub
- **Voice:** Warm, plain-spoken, honest. Explains without condescending. Names
  uncertainty out loud ("AI-generated, unvalidated"). Never clinical, never
  alarmist. The art of the possible.
- **Principle:** Every claim cites a real source. Every data point links back.
  Personal medical questions are refused and redirected to HDSA / HDBuzz / a
  clinician.

## Color

Warm gold and amber over a parchment base, with stone-toned text for long-form
readability. No teal, no cold grays, no anxiety-red dashboards.

| Token | Hex | Use |
|-------|-----|-----|
| `--bg-parchment` | `#fdf9e9` | Page background |
| `--bg-cream` | `#f8f4e4` | Section panels, quiet callouts |
| `--surface` | `#ffffff` | Cards |
| `--ink` | `#1c1c13` | Primary text |
| `--stone-muted` | `#a3a3a3` | Secondary text, hairlines |
| `--amber-500` | `#f59e0b` | Primary accent, CTAs |
| `--amber-600` | `#d97706` | Accent hover, arrows |
| `--amber-800` | `#92400e` | Deep amber, logo mark, headings on tint |
| `--amber-700` | `#b45309` | Focus ring, links on parchment |
| `--coral` | `#fb7185` | Sparingly, emotional emphasis |
| `--success` | `#dcfce7` | "In real trials" / positive states |

## Typography

- **Body:** Inter, 18px base, generous line-height for readability.
- **Headlines:** Inter 800, tight tracking (`tracking-tighter`).
- **Mono:** JetBrains Mono / ui-monospace — code, IDs (e.g. `EXP-010`), NCT numbers.
- **Icons:** Material Symbols Outlined. Always shielded from Google Translate
  (`translate="no"` + `.notranslate`) so icon ligatures aren't mistranslated.

## Layout

- **Mobile-first.** Hamburger nav under `md`, responsive grids, horizontal
  scroll for wide tables.
- **Container:** `max-w-5xl` for content pages, `max-w-7xl` for the nav bar.
- **Cards:** rounded-xl/2xl, soft editorial shadow
  (`box-shadow: 0 20px 40px rgba(30,41,59,0.04)`), subtle hover lift.
- **Universal chrome:** nav + footer injected by `shared.js` on every page, so
  navigation and the "not medical advice" footer stay consistent.

## Components

- **Nav:** sticky, translucent parchment, gold "Ask HD Research" CTA, persona
  switcher (Learner / Patient / Researcher), Google Translate control.
- **Experiment card:** ID, date, model, headline finding; links to a full
  writeup or the raw markdown on GitHub.
- **Hypothesis card:** 0–100 score with a color band (amber ≥85, yellow 70–84,
  stone <70), evidence chips, and a clinical-trial reality-check badge.
- **Cascade diagram:** stacked stage cards joined by amber down-arrows, used to
  show mechanistic order (e.g. gut → NAD+ → lipid → proteostasis).

## Accessibility

- Skip-to-content link on every page (keyboard users skip the nav).
- Visible `:focus-visible` ring in amber-700.
- `prefers-reduced-motion` neutralizes score-bar fills and transitions.
- 18px base text and high text/background contrast for readability, mindful of
  an audience that includes people with cognitive or visual impairment.

## Voice rules

- No em dashes.
- No anxiety-driven dashboards, no doom statistics.
- Always disclaim AI-generated content; we are data scientists, not doctors.
- Every external link opens in a new tab with an icon.
