# Portfolio restyle Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restyle the 3-page Flask portfolio with real content and the AI-native design system, without changing the routes.

**Architecture:** Content stays in `data/profile.py`; the Jinja templates render it; one CSS file holds the design tokens. There's no JS and no build step.

**Tech Stack:** Flask 3.1, Jinja2, plain CSS, Google Fonts (Space Grotesk, DM Sans), inline SVG icons.

**Spec:** `docs/superpowers/specs/2026-12-12-portfolio-restyle-design.md`

## Global Constraints
- Routes `/`, `/projects`, `/contact` and `/health` stay unchanged. There are no new dependencies.
- Colours: primary #7C3AED, accent #0891B2, background #FAF5FF, foreground #1E1B4B, muted #475569, border #DDD6FE. Body text contrast must be at least 4.5:1.
- Motion is limited to 150–250ms CSS transitions, and it's disabled under `prefers-reduced-motion`. No emoji anywhere.
- Owner content: name "Muhammad Ali Haider"; skills AI automation, workflow automation, agentic AI, n8n, Docker basics, Flutter basics; projects Inbound Lead Classifier, Coldly (cold outreach system, in development), Hybrid Factory, LinkedIn Autoposter.

## Review Focus
1. A project with no `link` shows no broken or empty link. *Test:* render `/projects`, assert no `href=""`.
2. Missing email or LinkedIn (not supplied yet) hides that contact row instead of showing a placeholder. *Test:* `/contact` contains no `example.com`.
3. The "In development" badge shows for Coldly. *Test:* the `/projects` HTML contains "In development".
4. Narrow phones (375px): no horizontal scroll from long chips or URLs. *Manual:* check at a 375px width.
5. Keyboard: the skip link and focus rings are visible. *Manual:* tab through each page.

---

### Task 1: Content model + tests
**Files:** Modify `data/profile.py`, `tests/test_app.py`
**Produces:** `PROFILE` keys: `name, role, tagline, bio, skill_groups: list[{title, items: list[str]}], projects: list[{name, status: "Live"|"In development", problem, built, tech: list[str], link: str, featured: bool}], email: str, github: str, linkedin: str` (an empty string means hidden).
- [ ] Add the tests from Review Focus 1–3 and `test_skills_listed` (every skill appears on `/`). Run them and confirm they fail.
- [ ] Rewrite `PROFILE` with the owner content above.

### Task 2: Templates + CSS
**Files:** Modify `templates/*.html`, `static/css/style.css`
- [ ] base: font links, skip link, nav with `aria-current`, footer.
- [ ] index: hero (role, h1 name, tagline, 2 buttons), About, skill groups, `featured` project cards.
- [ ] projects: a card grid with a status badge, Problem / What I built, tech chips, and the link only if one is set.
- [ ] contact: email / GitHub / LinkedIn rows with SVG icons, each only if set, at least 44px tall.
- [ ] CSS: tokens as custom properties, responsive grid, focus-visible ring, reduced-motion block.
- [ ] Run `pytest -q` (all pass), serve with gunicorn, and curl every route for a 200.

### Task 3: Audit + commit
- [ ] ui-ux-pro-max pre-delivery checklist, plus a Nielsen audit with severities. Fix every severity 3–4 issue.
- [ ] Update the `data/profile.py` excerpt in `docs/LAB_REPORT.md` to match.
- [ ] Commit to `feat/portfolio-app`, then `ledger-append`.
