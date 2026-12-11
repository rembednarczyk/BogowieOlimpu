# Przeglądarka postaci

Osobna strona dla ludzi spacerujących po mieście (właściciel 2026-12-11), obok katalogu budynków (`tools/catalog`). Zasady modelowania postaci: `docs/STYL-POSTACI.md`.

- Budowa: `python3 tools/people/build_viewer.py . <wyjście>/postacie.html <wyjście>` (osoby z `game/models/people.json`, modele z `game/models` jako pliki `<wyjście>/m/<model>.txt`, spis postaci z `docs/STYL-POSTACI.md` rozdz. 4, paleta z `game/shaders/building.gdshader`, krok i cykl z `people.json`).
- Publikacja: strona i 98 plików `m/*.txt` (pole `files`, katalog główny `<wyjście>`; jedna publikacja mieści 255 plików), artefakt pod stałym adresem: https://claude.ai/artifact/R3iteAeGXFYcNiVTkSGCeF (prywatny; dostęp nadaje właściciel w menu udostępniania). Po każdej nowej lub zmienionej postaci budujemy stronę ponownie i publikujemy pod ten sam adres.
- Szablon: `viewer.template.html` (three.js 0.147: ten sam cień i pętla co `building.gdshader`, z mieszaniem dwóch kości).
