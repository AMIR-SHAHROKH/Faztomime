# Fonts

Both faces are self-hosted so the game works with no internet access
(local network parties) and makes zero third-party requests.

| File | Family | Used for | Source |
|------|--------|----------|--------|
| `lalezar-*.woff2` | [Lalezar](https://fonts.google.com/specimen/Lalezar) | display — headings, room code, mood names, scores | Google Fonts |
| `vazirmatn-*.woff2` | [Vazirmatn](https://github.com/rastikerdar/vazirmatn) | body — sentences, questions, player answers | Google Fonts |

Each family ships two subsets (`arabic`, `latin`) selected via `unicode-range`
in `templates/index.html`. Vazirmatn is the variable file (weights 100–900).

Both are licensed under the SIL Open Font License 1.1 — see `OFL.txt`.
