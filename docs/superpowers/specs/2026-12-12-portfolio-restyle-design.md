# Portfolio restyle: design (short)

## Intent
A university lab (Azure App Service + GitHub Actions) needs a deployed web app. This portfolio is that app, and also the prototype for Muhammad Ali Haider's real portfolio, to be built later. The aim is to score well now and set a design and content model that carries over.

## Goals / non-goals / anti-goals
- **Goals:** real content (name, skills, 4 projects); a modern AI-native look; accessible (WCAG AA contrast, keyboard, reduced motion); works on phones; stays a simple Flask app.
- **Non-goals:** a contact form backend, a CMS, per-project detail pages (approach C, for later), dark mode.
- **Anti-goals:** anything that breaks the lab: route changes, a build step, JS frameworks, heavy assets that slow the F1 cold start. Invented metrics in project write-ups.

## Approaches
- **A. Restyle the existing 3 pages (picked).** Keeps the routes, tests and report valid. The design and content model transfer to the real site.
- B. A one-page scroll layout. It drops the /projects and /contact pages that the report and tests use.
- C. A plus a case-study page per project. That's double the content. Deferred to the real portfolio.

## Personas (HCI)
- **Primary: the lecturer or grader.** On a laptop, checks many submissions quickly. Needs the site to load, look intentional and be clearly the student's own work.
- **Secondary: a future client or recruiter** (the real site later). Skims on a phone. Wants to know what Ali builds, and proof of it.
- *Assumptions, not interviewed.*

Interaction style: WIMP/menu selection (3-item top nav). The plain web is the right fit; there's nothing to type or manipulate.

## Design (from ui-ux-pro-max `--design-system`, "AI-Native UI")
- **Colours:** primary #7C3AED, accent #0891B2, background #FAF5FF, foreground #1E1B4B, muted text #475569, border #DDD6FE. The cyan is used only on large or non-text elements unless contrast passes.
- **Type:** Space Grotesk for headings, DM Sans for body text (Google Fonts, `display=swap`), base 16px, line-height 1.6.
- **Motion:** only subtle CSS hover/focus transitions of 150–250ms. No GSAP. Everything is off under `prefers-reduced-motion`.
- **Icons:** inline SVG only (GitHub, LinkedIn, mail, arrow). No emoji.

## Pages
- **Home:** a hero with the name, the role line "AI Automation Developer" and a tagline. Two buttons: "See my projects" (primary) and "Contact" (secondary). Then a short About, skill chips grouped into *Automation & AI* (AI automation, workflow automation, agentic AI, n8n) and *Tools* (Docker basics, Flutter basics), and the 2 featured projects.
- **Projects:** a card grid. Each card has the name, a status badge (Live / In development), problem → what I built, tech chips, and a link if one exists.
- **Contact:** email, GitHub and LinkedIn as large tap targets with SVG icons.
- Shared: a skip link, `aria-current` on the nav, visible focus rings, and touch targets of at least 44px.

## Content model change
In `data/profile.py`, each project gets `status`, `problem` and `built`, and skills become a list of groups. The tests still check every route and the name.

## Left to the builder
Exact spacing values, the card layout details, and the wording of the problem/built lines (drafted from what's known; the owner confirms them).
