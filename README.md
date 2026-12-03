# Roger · Norvin McGee · Medications (demo)

**▶ Live demo: https://kurejas.github.io/roger-medications-demo/** (start page)

| Build | Link |
|---|---|
| A · dark section panel | https://kurejas.github.io/roger-medications-demo/a/ |
| B · white section panel | https://kurejas.github.io/roger-medications-demo/b/ |
| B · Forms · OASIS-E2 + Live Scrubber | https://kurejas.github.io/roger-medications-demo/b-forms/ |

Desktop Chrome, Safari or Firefox at 1280 px or wider. This repo is private and has no Pages site, so the live copy is served from the public mirror [kurejas/roger-medications-demo](https://github.com/kurejas/roger-medications-demo). The files here are identical.

HTML demo of the Roger patient record Medications screen, built from Figma v2.2 · DS + UI, in two builds that differ only in the patient-section panel, plus the OASIS-E2 form:

- `a/`: **A, dark section panel**, frames 2136:186484 (expanded) / 2136:174452 (collapsed). Active section = violet pill.
- `b/`: **B, white section panel**, frames 2136:191538 (expanded) / 2136:187729 (collapsed). Active section = `bg/subtle` pill with `text/accent` label and count.
- `b-forms/`: **B · Forms**, the OASIS-E2 Start of Care form (frame 2136:195159) in the B shell: 240 px OASIS section panel, rail starts collapsed, Live Scrubber panel on the right. The Live Scrubber switch is on by default; off slides the panel away and drops the "3 to review" tag and the SSN highlight. Its main column and scrubber panel are converted from the Figma REST JSON by `tools/convert.py` into `tools/forms-frags.json`.
- `index.html` is the start page linking all three, with thumbnails from `thumbs/`.

- `a/index.html` and `b/index.html` are self-contained: STK Bureau Sans/Serif (trial), Material Symbols Rounded subsets and a Noto Sans fallback are embedded as base64.
- Desktop only (1280+). Sidebar toggles 201 ↔ 60 from the top-bar button and starts collapsed below 1366 px.
- The top bar is pinned and the content scrolls under it through a progressive backdrop blur (10 masked layers, 24 px at the top down to ~0), which fades in over the first 24 px of scroll so the resting screen matches Figma. The blur stack is `display:none` at rest and swaps for a flat frosted gradient while the sidebar animates: Chrome keeps backdrop-filter layers in its GPU pipeline even at opacity 0, which froze the toggle (Firefox was fine).
- Rebuild: `python3 tools/build_fonts.py` (STK trial OTFs from the local, untracked `fonts - trials/` folder; Material Symbols Rounded from ~/Library/Fonts), then `python3 tools/build.py` (writes `a/`, `b/`, `b-forms/` and the start page; the panel CSS for each build lives in `PANEL_CSS` in build.py).

Live preview: https://kurejas.github.io/roger-medications-demo/ (A: `/a/`, B: `/b/`, B · Forms: `/b-forms/`)

All patient data is fictional.
