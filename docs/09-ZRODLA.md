# Rejestr źródeł

Każde źródło dostarczone przez właściciela ma wpis. Reguły wydestylowane ze źródła trafiają do `10-REGULY.md` i odwołują się do jego identyfikatora.

## Format wpisu

```
### S-NNN: <krótki tytuł>
- Typ: dokument / strona WWW / wideo / zrzut ekranu / notatka właściciela / dane liczbowe
- Lokalizacja: <link lub ścieżka>
- Dostarczone: RRRR-MM-DD
- Zakres:
- Wiarygodność: wysoka / średnia / niska (uzasadnienie)
- Wydestylowane: R-NNN, dokumenty
- Notatki:
```

Materiały chronione prawem autorskim (instrukcje, zrzuty z gry referencyjnej) trzymamy poza repo i używamy wyłącznie do analizy.

## Źródła

### S-001: Instrukcja gry podstawowej (Zeus: Master of Olympus)
- Typ: dokument PDF, 102 strony (numeracja drukowana do ok. 200), wersja "post-release".
- Lokalizacja: poza repo (przesłane przez właściciela w sesji 2026-11-26).
- Dostarczone: 2026-11-26
- Zakres: wszystkie systemy gry podstawowej: teren, budowa, spacerujący, domy, żywność, przemysł, dystrybucja, handel, higiena, bezpieczeństwo, administracja, kultura, mitologia, wojsko, estetyka, przegląd, świat, interfejs; notatki projektantów.
- Wiarygodność: wysoka dla reguł jakościowych; instrukcja sama zaznacza, że w razie konfliktu rozstrzyga plik README gry (Z:14). Brak większości wartości liczbowych.
- Wydestylowane: `docs/gameplay/01`-`16`, `data/*.json`, R-005 do R-010.
- Notatki: cytujemy jako `Z:nn` (strona drukowana).

### S-002: Instrukcja dodatku (Poseidon)
- Typ: dokument PDF, 17 stron (numeracja drukowana do ok. 33), z diagramem łańcuchów atlantydzkich.
- Lokalizacja: poza repo.
- Dostarczone: 2026-11-26
- Zakres: kultura atlantydzka (rolnictwo, przemysł, nauka, hipodrom, wojsko, fregaty), Hera i Atlas, nowe potwory i herosi, piramidy, wstrzymywanie budowy, edytor (tylko wzmianka).
- Wiarygodność: wysoka dla reguł; brak ścieżki ewolucji domów atlantydzkich i liczb.
- Wydestylowane: `docs/gameplay/15-atlantyda.md` i wpisy w 04, 05, 10, 11, 12, 14; `data/*.json`.
- Notatki: cytujemy jako `P:nn`. Osobna instrukcja edytora (PDF na płycie dodatku) nie została dostarczona.

### S-003: Wytyczne "Dobre praktyki tworzenia gier" właściciela
- Typ: dokument Markdown, 904 linie, stan na 25.11.2026.
- Lokalizacja: poza repo (przesłane w sesji 2026-11-26).
- Dostarczone: 2026-11-26
- Zakres: architektura, determinizm, testy, audyty, zapadki, wydajność, weryfikacja wizualna, świat, rozgrywka, assety, UI i mobile, audio, praca z agentami, ciągłość, git, błędy, dokumentacja, współpraca z właścicielem.
- Wiarygodność: wysoka (praktyka z trzech projektów właściciela).
- Wydestylowane: `docs/PRAKTYKI.md`, `CLAUDE.md`, `docs/DECYZJE.md`, `docs/BACKLOG.md`, `docs/BLEDY.md`, `docs/ODSTEPSTWA.md`, `docs/adr/`, R-011.

### S-004: Portal Zeus Heaven (zeus.heavengames.com)
- Typ: strony WWW, pobrane skryptem 2026-11-26 (200 stron: gameinfo, buildings, units, scendesign, walkthroughs, history, archives, interview).
- Lokalizacja: https://zeus.heavengames.com/ (kopia robocza poza repo).
- Dostarczone: 2026-11-26 (linki od właściciela: gameinfo, buildings, units, blocks/legend, downloads fileid=598).
- Zakres: tabela modelu budynków (rozmiar, pracownicy, koszty per trudność, atrakcyjność, ryzyka), modele domów per trudność, podatki, płace, odsetek pracujących, zasięgi i prędkości spacerujących, produkcja, sanktuaria, herosi, zadania, potwory, statystyki jednostek i wrogów, okup, piramidy, hipodrom, porady projektowania scenariuszy.
- Wiarygodność: wysoka dla tabel "Building Model Data" i "Housing Models" (pochodzą z plików modelu gry); średnia dla opisów i pomiarów (różnice między podstronami, patrz `docs/gameplay/98-konflikty-zrodel.md`).
- Wydestylowane: `docs/gameplay/17`-`23`, `98`, `99`; `data/building_stats.json`, `housing.json`, `difficulty.json`, `logistics.json`, `production.json`, `gods.json`, `gods_rules.json`, `heroes.json`, `quests.json`, `enemies.json`, `monuments.json`, `hippodrome.json`, `walkers.json`; R-012.
- Notatki: plik fileid=598 to ZeusMapper 1.2 (narzędzie do minimap z plików .pak/.map/.sav); strona autora z opisem formatów jest niedostępna z tego środowiska (archiwum zablokowane przez politykę sieci). Opisy przejść kampanii (walkthroughs) traktujemy tylko jako źródło obserwacji mechanik; treść kampanii nie trafia do gry (R-002).

### S-005: Wątki forum City Builders (caesar3.heavengames.com, dział Zeus)
- Typ: 9 wątków wskazanych przez S-004 jako najważniejsze ("Ok Folks - Let's Crunch Numbers", "Hungry? So are your people", "Everything You Ever Wanted to Know About Industries in Zeus", "On the Building of Sanctuaries", "Odds & Ends", "How To Do Colonies", "The Tower Switch of Sparta", "Balanced Block", "My Favorite Housing Blocks").
- Dostarczone: 2026-11-26 (pobrane w ramach skanu portalu).
- Zakres: model czasu i prędkości z plików `figure_model`, tempo produkcji, pojemności, zachowanie doręczycieli, fazy budowy sanktuariów, ciekawostki edytora.
- Wiarygodność: średnia (pomiary graczy, część na wersji 1.0 gry; rozbieżności w 98-konflikty).
- Wydestylowane: `docs/gameplay/17`, `19`, `21`, `23`; `data/production.json`, `logistics.json`.

### S-006: Julius (reimplementacja Caesar III)
- Typ: kod źródłowy, https://github.com/bvschaik/julius (AGPL), klon tylko do odczytu.
- Dostarczone: 2026-11-26 (wskazane przez właściciela).
- Zakres: algorytm spacerującego losowego, zasięgi w tickach, obsługa i zanik usług, praca, nastroje, migracja, pożary i zawalenia, zdrowie, przestępczość, ewolucja domów, walka, handel, czas gry.
- Wiarygodność: wysoka dla Caesar III; dla Zeusa pośrednia (ta sama rodzina silnika), potwierdzona zgodnością liczb z S-004 i S-005.
- Wydestylowane: `docs/gameplay/24-algorytmy-silnika.md`, R-014.
- Notatki: wartości per poziom domu Julius ładuje z plików oryginału (`c3_model.txt`), więc nie ma ich w repo.

### S-007: Akhenaten (reimplementacja Pharaoh)
- Typ: kod źródłowy, https://github.com/dalerank/akhenaten (GPL), klon tylko do odczytu; oryginalne zachowania oznaczone `// OG`, wartości w `src/scripts/**/*.js`.
- Dostarczone: 2026-11-26 (wskazane przez właściciela).
- Zakres: jak S-006, plus nastroje bogów, budowa monumentów fazami, punkt wyjścia z budynku, 51 ticków na dzień.
- Wiarygodność: wysoka dla zachowań `// OG`; niska dla opcji remake i miejsc oznaczonych TODO (np. przestępczość, malaria).
- Wydestylowane: `docs/gameplay/24-algorytmy-silnika.md`, R-014.

### S-008: eZeus (reimplementacja Zeusa i Posejdona)
- Typ: kod źródłowy, https://github.com/MaurycyLiebner/eZeus (GPL-3), klon tylko do odczytu.
- Dostarczone: 2026-11-26 (wskazane przez właściciela).
- Zakres: z oryginału czyta scenariusze (zdarzenia, cele, dozwolone budynki, fundusze), mapy świata (towary i roczne ilości, siła militarna 1-6, bogactwo, początkowa opinia, trybut) i teksty. Reguły symulacji i stałe czasowe (`enumbers.cpp`) ustala autor; część tabel (koszty, ryzyka, pracownicy, ceny, płace, herosi) wygląda na przepisaną z oryginału.
- Wiarygodność: wysoka dla danych scenariusza i nazw sektorów pracy; niska dla reguł symulacji (README projektu: "not an exact copy"; znalezione błędy w zaniku wody i kultury).
- Wydestylowane: `docs/gameplay/24-algorytmy-silnika.md`, `docs/ASSETY.md`, konflikty K-021, K-024 do K-030 w `docs/gameplay/98-konflikty-zrodel.md`, poprawki w `data/`.

### S-009: Instrukcja edytora przygód (Zeus/Poseidon Adventure Editor)
- Typ: instrukcja PDF (archive.org, tekst OCR), materiał chroniony prawem autorskim: tylko do analizy, poza repo.
- Pobrane: 2026-11-26 (sesja źródłowa dla L-096 do L-099).
- Zakres: wysokość terenu (poziomy do 15, rampy łączące poziomy różniące się o 1, półspadki), wymagania prostego brzegu i miejsca dla łodzi.
- Wiarygodność: wysoka (dokument wydawcy).
- Wydestylowane: `docs/gameplay/99-luki.md` (L-096, L-097, L-099), `docs/gameplay/01-podstawy.md`.

### S-010: Oficjalny poradnik Prima (Zeus, eGuide)
- Typ: poradnik PDF (archive.org, tekst OCR), chroniony: tylko do analizy, poza repo.
- Pobrane: 2026-11-26.
- Zakres: rozmiary budynków nabrzeżnych, koszt przeprawy "za kafel" o szerokości 1, okno Undo "kilka chwil".
- Wiarygodność: średnia (OCR z błędami, część tabel zniekształcona).
- Wydestylowane: `docs/gameplay/99-luki.md` (L-035, L-096, L-097).

Uzupełnienie S-004 i S-005 z tej samej sesji: strona spacerujących Zeus Heaven (`/units/`, kafel powrotu fontanny z diagramami) oraz wątki forum o rampach, płaskowyżach i cofaniu rozbiórki.

## Kandydaci na kolejne źródła

Potrzebne do zamknięcia pozostałych luk P0 (`docs/gameplay/99-luki.md`: L-001, L-008, L-012b, L-017):
- opis plików modelu gry albo reimplementacje gier z tej rodziny (algorytm spacerujących, migracja),
- instrukcja edytora przygód dodatku,
- nagrania rozgrywki do pomiarów.

### S-011: Zeus Heaven, galeria zrzutów (analiza stylu)
- Typ: zrzuty ekranu z gry referencyjnej w galerii fanowskiej, https://zeus.heavengames.com/gallery/screenshots/ (świątynia, agora, stadion, sanktuarium Zeusa, osiedle domów, domy ludu, dzielnica usług, małe miasto).
- Warunki strony: obrazy do oglądania prywatnego; dystrybucja zastrzeżona (HeavenGames LLC, prawa do gry Impressions/Sierra).
- Użycie: obejrzane jednorazowo 2026-11-28 w folderze roboczym poza repo i usunięte; wnioski tylko słowami w `docs/STYL-BUDOWLI.md` rozdział 8 (R-017). Strona nie ma paczek grafiki ani zdjęć pojedynczych budynków (przewodniki budynków są tekstowe).

### S-012: Zdjęcie figurki Hermesa od właściciela (2026-11-29)
- Typ: zdjęcie współczesnej figurki w kolorze brązu (Hermes w skrzydlatym kapeluszu, z kaduceuszem, w chlamidzie, w skrzydlatych sandałach, z nogą na żółwiu, na cokole z napisem), przesłane w rozmowie jako wzór do przerobienia hermy blokady drogi.
- Użycie: próba posągu Hermesa przy blokadzie drogi (tylko układ postaci i atrybuty), przerwana; posąg i herma usunięte tego samego dnia (`docs/DECYZJE.md`), z tego źródła nic nie zostało w repo. Zdjęcia nie ma w repo.

### S-013: Zrzuty agory z gry referencyjnej od właściciela (2026-11-29)
- Typ: trzy zrzuty ekranu gry referencyjnej (agora ze stoiskami, widok miasta), przesłane w rozmowie jako inspiracja do stoisk.
- Użycie: obejrzane w rozmowie, poza repo; wnioski tylko słowami: stoiska mają nad sobą chorągiew ze znakiem towaru, towaru jest dużo, leży nieregularnie, przy stoisku z oliwą stoi wiele naczyń i trochę oliwy jest rozlane. Kształty, znaki i kolory nasze (`tools/blender/bo_market.py`), `docs/STYL-BUDOWLI.md` rozdz. 18.


### S-014: Skan grupy „Herkules i Omfale” od właściciela (2026-12-03)
- Typ: model 3D (glTF, 687 tys. trójkątów), skan marmurowej grupy z Museo Archeologico Nazionale di Napoli (inw. 84835), autor skanu Ancient World 3D, Sketchfab; licencja CC BY-NC-SA 4.0 (zapis w pliku).
- Decyzja właściciela 2026-12-03: tylko jako wzór. Licencja NC wyklucza użycie komercyjne, SA narzuciłaby tę licencję naszemu modelowi; pliku nie ma w repo ani w grze.
- Użycie: obejrzany w folderze roboczym poza repo; wnioski tylko słowami w `docs/STYL-BUDOWLI.md` rozdz. 49 pkt 7 (pomnik fundatora pałacu): mocne barki i naramienne, grube ramię i przedramię przy łokciu, szeroka płaska pierś z wyraźną dolną krawędzią, zębate na boku żeber, gruba szyja z czworobocznym. Siatka nasza (`tools/blender/bo_palace.py`, `statue`).

### S-015: Paczki animacji Mixamo od właściciela (2026-12-10)
- Typ: klipy FBX z Mixamo (Adobe) na Dysku Google właściciela: Farming, Sword and Shield (zwykła i Pro), Longbow (4 paczki), Pro Melee Axe, Magic Spell, Gestures Basic, Female Basic Locomotion, Female Locomotion, Male Drunk, Male Injured, Action Adventure oraz pojedyncze klipy (śmierci, wspinaczka, ciosy). Klipy bez siatki, szkielet `mixamorig` (65 kości), 30 kl./s, chód z ruchem korzenia (ok. 1,65 m na cykl). Postać X Bot w paczkach jest w FBX 6100, którego Blender 4.5 nie wczytuje.
- Licencja: R-017 (do gry tylko w postaci wypieczonej, surowe pliki poza repo).
- Użycie: przejrzane 2026-12-10 w folderze roboczym poza repo (Farming, Sword and Shield, Female Basic Locomotion, Action Adventure); chód „walking” z Action Adventure wypieczony do pętli nosiwody (`game/models/walker_water_bearer_loop.bin`, STYL-BUDOWLI rozdz. 87).

### S-016: Quaternius, Ultimate Animated Animals (od właściciela, 2026-12-10)
- Typ: 12 zwierząt FBX (m.in. byk, krowa, koń, osioł, jeleń, wilk, lis, alpaka), 2000-2400 trójkątów, kolor z materiałów bez tekstur, szkielet `AnimalArmature` (56-65 kości), 12-13 klipów: Walk, Gallop, Idle, Eating, Death, ataki. Licencja CC0 (Quaternius).
- Użycie: przejrzane 2026-12-10 poza repo; kandydat na zwierzęta w ruchu (wilk, jeleń, koń, osioł). Universal Base Characters (CC0, plik licencji w paczce) pobrana 2026-12-10 z linku Dysku właściciela (łącznik ma limit 10 MB na plik): ciała mężczyzny i kobiety po ok. 12,5 tys. trójkątów ciała, tekstury 2048² (kolor, normalne, chropowatość), szkielet o nazwach Unreala (`pelvis`, `spine_01`, `upperarm_l`), 65 kości, wagi gładkie; 8 fryzur i brwi. Universal Animation Library nie pobrana. Od 2026-12-11 ciało mężczyzny z UBC jest ciałem nosiwody (`tools/blender/bo_people.py`, czytane z `BO_QUATERNIUS` poza repo; w repo tylko zbudowany model).

### S-017: Modele „Handpaint Tex ... Ancient Greek” z Sketchfab (od właściciela, 2026-12-10)
- Typ: glTF, autor EMHUYPINK, licencja CC BY 4.0 (zapis w pliku): kowal 21 tys. trójkątów, uczony 35 tys., po kilka tekstur 1024², bez szkieletu. Pozostałe GLB z tego folderu (hoplita, hoplici spartańscy, Polibiusz, Dyskobol, ceramika, popiersie Meduzy) mają ponad 10 MB i nie zostały pobrane ani sprawdzone.
- Użycie: tylko wzór stroju i proporcji; R-017 nie dopuszcza CC BY w repo. Wnioski słowami, plików nie ma w repo ani w grze.

### S-018: Anatomia chwytu dłoni (wiedza ogólna, literatura, 2026-12-11)
- Typ: literatura naukowa, cytowana z wiedzy ogólnej, bez pobierania: J. R. Napier, „The prehensile movements of the human hand”, J. Bone Joint Surg. 38-B (1956), podział na chwyt siłowy i precyzyjny według zadania; M. R. Cutkosky, „On grasp choice, grasp models, and the design of hands for manufacturing tasks”, IEEE Trans. Robotics and Automation 5(3) (1989), drzewo chwytów (siłowy cylindryczny, hakowy, płaska dłoń, podparcie); zakresy zgięcia stawów palców (MCP do ok. 90°, PIP do ok. 110°, DIP do ok. 80°) z podręcznikowej anatomii.
- Użycie: `tools/blender/bo_hands.py` (zadanie dłoni, chwyt, zgięcie palców), STYL-POSTACI rozdz. 6 pkt 10. Liczby kątów i środków chwytu dopasowane sondą do ciała UBC (S-016), nie z literatury.
