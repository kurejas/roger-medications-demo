# Roger · Norvin McGee · Medications (demo)

One-page HTML demo of the Roger patient record Medications screen, built from Figma v2.2 · DS + UI (frames 2136:186484 expanded, 2136:174452 collapsed).

- `index.html` is self-contained: STK Bureau Sans/Serif (trial), Material Symbols Rounded subsets and a Noto Sans fallback are embedded as base64.
- Desktop only (1280+). Sidebar toggles 201 ↔ 60 from the top-bar button and starts collapsed below 1366 px.
- Rebuild: `python3 tools/build_fonts.py` (STK trial OTFs from the local, untracked `fonts - trials/` folder; Material Symbols Rounded from ~/Library/Fonts), then `python3 tools/build.py`.

All patient data is fictional.
