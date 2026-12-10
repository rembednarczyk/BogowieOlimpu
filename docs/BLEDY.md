# Rejestr błędów

Błąd: rozjazd między tym, co gra pokazuje albo symuluje, a specyfikacją lub tym, co gracz uzna za realne. Zgłoszenie bez dowodu ma status "niepotwierdzone".

## Ważność

| Poziom | Znaczenie |
|---|---|
| S1 | awaria, utrata zapisu, czerwony main, niedeterminizm |
| S2 | zła reguła rozgrywki, zablokowana gra, błąd widoczny dla każdego gracza |
| S3 | błąd w rzadkiej sytuacji, kosmetyka wpływająca na czytelność |
| S4 | kosmetyka |

Priorytet = ważność × zasięg / koszt. S1 zawsze pierwsze.

## Format

```
### B-NNN [S?] <tytuł>
- Status: niepotwierdzone | potwierdzone | w naprawie | naprawione (commit)
- Miejsce i liczba wystąpień:
- Dowód: <licznik / pomiar / zrzut / ziarno + log komend>
- Test "co dziś pada":
- Przyczyna:
```

## Otwarte

### B-043 [S2] Części pętli pracy gięte ręcznym wybrzuszeniem: obrazy na periaktach przecinały deskę
- Status: naprawione (2026-12-04, zgłoszenie właściciela: „popraw jeszcze obrazy na periaktach, aby nie było z-przecięcia i żeby cienie się dobrze kładły na wypukłościach również podczas okręcania”)
- Miejsce i liczba wystąpień: `tools/blender/bo_asset.py` `Builder._wonk` (wszystkie 163 modele z pętlą pracy); najbardziej widoczne na periaktach szkoły dramatu i teatru (warstwy 4-6 mm od siebie). Osobno przeglądarka domów: shader nie obracał normalnych części pętli (światło i cień na wypukłościach stały jak w spoczynku) i przycinał indeks koloru do 111 (papirus i piasek kolegium w złym kolorze).
- Dowód: wybrzuszenie zależy od wysokości (sinus), a deska periaktu i farba na niej miały inaczej podzielone krawędzie, więc w połowie wysokości przesuwały się o różną odległość; w teście farba 1 mm przed deską kończy 2,8 setnej pola (5,5 cm) w desce.
- Test "co dziś pada": `test_checks.py` „a loop's part under the swell” (na kodzie sprzed poprawki: 16 różnych przesunięć i farba w desce; po poprawce jedno przesunięcie, `loop_shift[1]`).
- Przyczyna: `_wonk` traktował części ruchome jak mury. Naprawa: część pętli nie jest dzielona ani gięta, przesuwa się w całości o wybrzuszenie w środku grupy, a `bo_loop.write` składa to przesunięcie z klatkami. Warstwy obrazów periaktów na nowo: każda wchodzi tyłem 2 mm w poprzednią, płaskorzeźba 14 mm (STYL-BUDOWLI rozdz. 58 pkt 4). W przeglądarce normalne obracane z klatką pętli, paleta do 115 kolorów.

### B-042 [S3] Kontrola widoku z daleka nie widzi wykończenia (historie, rekwizyty)
- Status: naprawione 2026-12-04 (gałąź `claude/b042-lod-fit-finishing`)
- Miejsce i liczba wystąpień: `tools/checks/check_lod_fit.py` `load()` pomijał wierzchołki z fazą budowy (R koloru) od 0,99, żeby odsiać rusztowanie (faza 1,0); wykończenie (`@D.finishing`, historie i rekwizyty) dostaje fazę 0,975-0,995, więc wszystko z fazą 0,95 i wyższą wypadało z porównania. Przy progu 0,999 kontrola zgłosiła 93 widoki w 48 modelach ponad limitem 0,45 m² (najgorszy `infirmary_baths` z góry, 1,63 m²).
- Dowód: posąg nauczyciela na podium (różnica 0,51 m², `SAVE=<katalog>` pokazuje cały posąg na czerwono); mapy różnic 2026-12-04: w 47 z 48 modeli czerwień to kępki dzikiej trawy (`D.grass`, tylko z bliska), w drzewie oliwnym 6 z 10 kęp korony.
- Test "co dziś pada": `tools/checks/test_check_lod_fit.py` (w CI): wierzchołki o fazie 0,975-0,995 muszą wejść do porównania, rusztowanie, dzika trawa i dobra warunkowe nie; pada przy progu 0,99.
- Przyczyna: próg ustawiony przed wprowadzeniem wykończenia (B-040); dzika trawa dzieliła fazę z wykończeniem. Poprawka: próg 0,999; trawa ma własną fazę `GROUND_COVER` 0,997 (`bo_asset.py`, `_tag` jej nie przelicza), którą kontrola pomija; drzewo oliwne z daleka ma wszystkie kępy korony. Zapadka `tools/checks/lod_fit_baseline.json` (widok z listy nie może urosnąć, naprawiony musi z niej zejść) jest po poprawce pusta.

## Naprawione

### B-031 [S3] Ruina tego samego modelu wychodzi inna przy każdym eksporcie
- Status: naprawione (2026-12-10; znalezione 2026-11-29 przy kolizjach)
- Miejsce i liczba wystąpień: `tools/blender/bo_collapse.py` (`ruin`); każda ruina z wytłoczonymi kawałkami: `common_housing_2_ruin.glb` z niezmienionego modelu miał przy każdym eksporcie te same 10 441 788 bajtów i inną sumę SHA-256. Upadek (`_ruin.bin`) był za każdym razem ten sam.
- Dowód: dwa eksporty `common_housing_2` do dwóch katalogów: te same pozycje, normalne, UV i kolory wierzchołków, te same trójkąty (99 193), inna kolejność 36 702 z nich w buforze indeksów. Po poprawce obie sumy równe (`2ef2875ace96…`).
- Test "co dziś pada": `tools/blender/test_checks.py`, `ruin_twice`: dwór 14 cienkich paneli z tynku i cegieł, ruina dwa razy, pliki muszą być identyczne; na starym `bo_collapse.py` trzy uruchomienia, trzy razy różne pliki.
- Przyczyna: `bmesh.ops.extrude_face_region` dokłada nowe ściany w kolejności, której bmesh nie trzyma między uruchomieniami; przypuszczenie ze zbiorem wierzchołków (`list({...})`) nie było przyczyną (upadek się nie zmieniał), ale też zamienione na kolejność ścian (`dict.fromkeys`). Poprawka: przed zapisem ściany ruiny sortowane po indeksach swoich wierzchołków. Ruiny w repo zmienią sumę przy najbliższym eksporcie danego modelu (tylko kolejność trójkątów, wygląd i upadek bez zmian).

### B-044 [S3] Ziemia za murkiem w sanktuariach przykryta płytami posadzki
- Status: naprawione (2026-12-06, znalezione przy sanktuarium Hery)
- Miejsce i liczba wystąpień: `tools/blender/bo_sanctuary.py`, `paving`: płyty leżą do `PAVE`, ziemia ogrodzona murem 3 cm nad nimi, a ręczne wybrzuszenie (`b.wonk` 0,12-0,16) unosi wierzchołki płyt ponad ziemię. Trzy modele: zagroda krów Hery, ogród Hesperyd (Atlas), ogrodzenie świętej oliwki (Atena). Na renderze ziemia wyglądała jak marmurowa posadzka z kępkami trawy.
- Dowód: render z góry wnętrza zagrody Hery (siatka płyt 1 m zamiast brązowej ziemi); po poprawce ta sama ramka brązowa.
- Test "co dziś pada": `tools/blender/test_checks.py`, `slabs_in`: posadzka 8 × 8 m z obszarem bez płyt 2-6 m; bez parametru `bare` na tym obszarze są ściany płyt nad łożem zaprawy, z `bare` zero.
- Przyczyna: ziemia cieńsza niż wybrzuszenie płyt, warstwy położone jedna na drugiej. Poprawka: `paving(..., bare=(prostokąt,))` pomija płyty pod ziemią, ziemia od `PAVE - 0.02` (łoże zaprawy), 5 cm.

### B-041 [S2] Zagroda bydła i bydło budowane modułem kolegium po dodaniu kolegium
- Status: naprawione (2026-12-03, znalezione przy następnym budynku po kolegium)
- Miejsce i liczba wystąpień: `tools/blender/models.py`, alias `_CO` nadany dwa razy: `import bo_corral as _CO` i `import bo_college as _CO`. Funkcje `corral` i `cattle` oraz lista budynków z ruiną (`corral_<historia>`) czytały `_CO` dopiero przy eksporcie, czyli już moduł kolegium: następny eksport zagrody zbudowałby kolegium, eksport bydła by padł, a historie zagrody straciłyby ruiny. Pliki w `game/models` są nietknięte (od kolegium nikt nie eksportował zagrody; eksport po poprawce daje te same bajty `corral_hera`, `corral_hera_lod1`, `cattle_bull`).
- Dowód: `check_models.duplicate_aliases` na `models.py` z commitu 923c085 zgłasza `_CO` (bo_corral i bo_college).
- Test "co dziś pada": kontrola w `tools/checks/check_models.py` (CI): alias modułu nadany na poziomie modułu `models.py` dwóm różnym modułom jest naruszeniem; na pliku sprzed poprawki 1 naruszenie, po poprawce 0. Importy wewnątrz funkcji (`F` dla fontanny i jedzenia) są lokalne i kontrola ich nie liczy.
- Przyczyna: skrót kolegium wzięty z pierwszych liter nazwy bez sprawdzenia, czy jest wolny; Python bez ostrzeżenia nadpisuje nazwę. Poprawka: kolegium ma alias `_CL`.

### B-040 [S3] Towar i historie budynków pojawiały się w czasie budowy, przed dachem
- Status: naprawione (2026-12-01, audyt na polecenie właściciela: „sprawdź czy każdy budynek spełnia nasz przewodnik budowania”)
- Miejsce i liczba wystąpień: 18 modułów budynków (`tools/blender/bo_armory.py`, `bo_carding.py`, `bo_corral.py`, `bo_dairy.py`, `bo_fishery.py`, `bo_foundry.py`, `bo_growers.py`, `bo_hunt.py`, `bo_infirmary.py`, `bo_masonry.py`, `bo_mint.py`, `bo_orchard.py`, `bo_press.py`, `bo_sculptor.py`, `bo_timber.py`, `bo_watch.py`, `bo_winery.py`, `bo_works.py`), 39 funkcji towaru i historii bez dekoratora `finishing` (STYL-BUDOWLI rozdz. 3 pkt 13); dekorator miały tylko domy, stragany, fontanna i blokada.
- Dowód: towar i rekwizyty historii dostawały fazę budowy ze swojego `stage` (0,9-0,96), więc stały gotowe w czasie, gdy kładziono jeszcze dachówki (0,65-0,95); z `finishing` wchodzą w ostatnich 2,5 % budowy.
- Test "co dziś pada": `test_checks.py` („goods or a story not under finishing”): na kodzie sprzed poprawki zgłasza wszystkie funkcje z towarem (`b.store`) i historie (37; dwie pozostałe, opał odlewni i tartaku, nie mają przegrody), po poprawce 0. Wyjątki jawne w teście: wiata z mięsem w zagrodzie, łodzie łowiska, blok cięty w kamieniarni, stanowisko bicia monet w mennicy (budowla albo praca, nie rekwizyt).
- Przyczyna: moduły budynków spoza domów budowane od kamieniarni wzorem poprzednich, a reguła 13 sprawdzana tylko przy domach; lista z rozdz. 3 w raportach odbioru podawała „fazy przez `stage`”. Poprawka: `@D.finishing` nad każdą z tych funkcji, eksport wszystkich historii, widoków z daleka i ruin tych budynków.

### B-039 [S2] Spód dachu widoczny z góry w korytach dachówek (owale w każdej kolumnie)
- Status: naprawione (2026-11-30)
- Miejsce i liczba wystąpień: każdy dach z dachówki (`tiled_roof`), zgłoszone przez właściciela na domach 4-7, strażnicy, lecznicy, zagrodzie bydła i kamieniarni („patrz od góry”); kontrola znalazła także tłocznię, winiarnię i magazyn (44 widoki).
- Dowód: przekrój promieni pionowo w dół przez kolumnę dachówek kamieniarni (`column.py` w scratchpadzie): w miejscu owalu pierwsze trafienie to przednia belka wiaty (`bark`) 1-3 cm nad dachówką; nad kamieniarnią 1404 trafienia w podkład (`FILL_TINT`) przed poprawką; po poprawce 0 przebić i 0 trafień w podkład na wszystkich 144 modelach z bliska i z daleka.
- Test "co dziś pada": `test_checks.py` „a beam in the troughs” (pada bez głębokości pokrycia w kontroli), „a bed open to the sky”.
- Przyczyna: pokrycie liczone od wierzchu murów i belek jako od linii połaci, a koryto dachówki sięga 11 cm pod tę linię, więc wierzchy murów i belki wychodziły w każdym korycie; do tego zaprawa zamykająca końce koryt wypełniała ich dno, a w dachu jednospadowym podkład wychodził przy murze. Kontrola przebicia dawała 3 cm zapasu i pomijała ściany samego dachu. Naprawa: pokrycie 11 cm nad murami (`ROOF_BED`), zatyczki koryt na krawędzi okapu, podkład w obrysie połaci, kontrola z głębokością pokrycia i z góry (STYL-BUDOWLI rozdz. 3 pkt 4b).

### B-038 [S3] Mury i słupy wychodzą przez wygiętą połać dachu
- Status: naprawione (2026-11-30)
- Miejsce i liczba wystąpień: kamieniarnia (4 modele: występy muru pod wiatą, białe odpryski kamienia na połaci), zagroda bydła (4 modele: przednie słupy wiaty z mięsem, 5 cm nad połacią; zwieńczenia bocznych murów pod daszkiem nad żłobem), namioty poziomu 1 (4 modele: słupy, widły i drągi przez płótno; tyczki szałasu pasterzy przez skóry, także z daleka), dom poziomu 7 ogrodników (winorośl przez daszek portyku).
- Dowód: zrzut przeglądarki z bliska (właściciel 2026-11-30: „aby nie przebijał przez niego spód”); kontrola `Builder._through_roof` (od 2026-11-30 na siatce, każdy dach budynku: dachówka, strzecha, płótno, markizy) na wszystkich 144 modelach z bliska i z daleka: 25 widoków przed poprawką, 0 po.
- Test "co dziś pada": `test_checks.py` (słup i ściana przez dach, słup pod dachem, dzban na dachu, własne ściany dachu); kontrola przy eksporcie w `check_props`.
- Przyczyna: wysokość muru i słupa liczona z prostej krawędzi połaci, a połać jest wygięta łukiem (`curve`) i nad końcem występu leży niżej; dotychczasowa kontrola dachów patrzyła tylko na ściany innej części domu. Naprawa: występy do stopy szczytu (2,0 m), słupy wiaty pod połacią (2,22 m), reguła STYL-BUDOWLI rozdz. 3 pkt 4a z kontrolą przy eksporcie.

### B-037 [S3] Agory w przeglądarce w złych kolorach; stoiska w innych kolorach niż przed B-036
- Status: naprawione (2026-11-30)
- Miejsce i liczba wystąpień: przeglądarka domów, 6 złożonych modeli agor (plac ze stoiskami, 3 historie, zwykła i wielka) z ruinami; w grze 15 modeli stoisk.
- Dowód: pliki agor w przeglądarce z 2026-11-29 17:05, paleta 128 od 22:56 (695c3d3): indeksy z palety 64 czytane jako 128 dawały inne kolory. Porównanie ściana po ścianie modeli sprzed 695c3d3 i po (kolor z palety i odcień, najbliższa ściana do 3 cm, 100 % powierzchni dopasowane): znaki na proporcach ciemne drewno → ciemne płótno, brąz → szafranowe płótno, ziarno → szafranowe płótno, liście → zielone płótno; pióropusze czarna glazura → ciemne płótno; wstążki czerwony kwiat → płótno; podściółka ziarno → siano; oliwki liście → oliwka; środek kwiatu ochra → czerwony kwiat.
- Test "co dziś pada": porównanie kolorów (skrypt porównania w raporcie) daje 0 różnic na wszystkich stoiskach i placach.
- Przyczyna: złożone agory w przeglądarce nie zostały przebudowane po zmianie palety; w B-036 materiały zmieniono według rzeczy razem z kolorem. Naprawa: materiały tego samego rodzaju w kolorach sprzed zmiany (`black_cloth`, `bronze_cloth`, `wheat_cloth`, `leaf_cloth`, `scarlet_cloth`, `straw`, `green_olive`, `flower_ochre`; `dark_cloth` w kolorze `dark_wood`), agory w przeglądarce złożone od nowa.

### B-036 [S2] Materiał wybrany dla koloru: zła fizyka elementów i brak płócien w liście miękkich
- Status: naprawione (2026-11-29, polecenie właściciela: „sprawdźmy wstecz, czy wszystkie budynki mają zdefiniowane materiały gęstości etc”, potem „napraw zgodnie z rekomendacją”)
- Miejsce i liczba wystąpień: 78 miejsc w `tools/blender/*.py` (71 z wywołań i 7 w listach i zmiennych, pełna lista: audyt w raporcie sesji), w tym drzwi i okiennice wszystkich budynków z otworami (`bo_detail.py` `_openings`: powłoka tynku `blue_paint` lub `ochre` bez muru pod nią, w upadku wiązana jak mur), antefiksy i akroteria (`palmette`: `ochre` zamiast terakoty), żar (farba i kwiat), winogrona (`blue_paint`), cebula i marchew (`ochre`), barwiona wełna (`DYES`: farby i kwiaty), sól (`linen`), solanka i garbnik (`oil`), podściółka (`grain`), kosze plecione (`hay`, 80 kg/m³), gąbki (`ochre`). Osobno: płótno szafranowe i purpurowe nie były w liście `soft` shadera (nie rwały się przy uszkodzeniu i pożarze).
- Dowód: spis części z palety w każdym `game/models/*.glb` porównany z tabelą materiałów; każde miejsce użycia oceniane z kodu i komentarza.
- Test "co dziś pada": `check_models.py` porównuje listę `soft` shadera z flagą `tears` w `bo_materials.py` (przed poprawką pada: brak 51 i 52) i spis materiałów każdego budynku w `STYL-BUDOWLI.md` rozdz. 27 z modelami (przed poprawką rozdziału nie było). Od 2026-11-29 dwie kontrole eksportu (rozdz. 20, „Materiał według rzeczy”): powłoka bez podparcia (na kodzie sprzed poprawki zgłasza 55 modeli: drzwi, okiennice, antefiksy, żar, korki, gąbki, grzebień hełmu; po poprawce 0) i materiał kwiatu lub żywności poza swoim miejscem; dowód w `test_checks.py`. Kontrola powłok znalazła przy tym oczy łodzi łowiska leżące poziomo 8 cm od burty (przeniesione na burtę). Od 2026-11-29 (polecenie właściciela „dodaj przypadki z tą samą klasą materiału aby były wykrywane”) także materiały tej samej klasy: każdy materiał rzeczy ma rodzaj (`only`), towar ma swoje materiały (`GOOD_DOMAINS`), drobny detal nie może być z drewna (`solid_paint`), funkcje malujące przyjmują tylko farbę (`paint_only`). Próba na kodzie z przywróconymi 73 miejscami B-036 (polecenie „uruchom kontrolę materiałów na kodzie”; kopia drzewa, wszystkie 102 modele, oba widoki): kontrole łapią 71. Jedno miejsce jest w modelu próbnym poza grą (`common_housing_5_bold`, tylko z `BO_BOLD`). Jedno przechodzi: ziemia w skrzynce na kwiaty z `dark_wood`, bo drewno nie ma rodzaju (buduje większość budynku). Po drodze dodane kontrakty: wycinki szyldu tylko z tkaniny (`made_of`), pas na amforze tylko z farby albo glinki (`paint_only(clay=True)`). Na obecnym kodzie po drodze znalazły i poprawiono: gąbki z siana (`sponge`), czerwone fryzy i pasy z płótna (`red_paint`), oczy ryb, dzików, jeleni z drewna (`dark_flesh`), kopyta z drewna (`horn`), źrenicę rzeźby z drewna (czarny marmur), tęczówkę delfina z drewna, czarny fryz z drewna na dzbanach w domu garncarzy, łodygi dojrzałego zboża i snopki z trzciny (`hay`), pióro wiosła wystające przez burtę. Dziura w samej kontroli: `@makes` nad `@finishing` rejestrował wspólne opakowanie i przepuszczał każdą funkcję wykończenia; poprawione.
- Przyczyna: kolor i materiał to jedna pozycja palety, a w palecie 64 brakowało miejsc na kolory rzeczy. Poprawka: paleta 128 miejsc, 6 nowych materiałów (`embers`, `salt`, `painted_wood`, `painted_wood_ochre`, `wool`, `dark_cloth`), w pozostałych miejscach właściwe istniejące materiały; flaga `tears`; wszystkie modele wyeksportowane ponownie.

### B-035 [S2] Szpara nad nadprożem drzwi i okien w murze z bloków
- Status: naprawione (2026-11-29, zgłoszenie właściciela: „nad drzwiami zlikwiduj dziurę w futrynie”, strażnica)
- Miejsce i liczba wystąpień: `tools/blender/bo_detail.py`, `brick_wall`: warstwa bloków, którą przecina otwór, była wycinana na całej swojej wysokości, a nadproże (12 cm) zasłaniało tylko jej dół; nad nadprożem zostawała szpara do górnej krawędzi warstwy (strażnica: 1,72-1,85 m nad drzwiami), tak samo pod parapetem okna. Dotyczy każdego muru z otworem, którego nadproże albo parapet kończy się w połowie warstwy.
- Dowód: zbliżenie drzwi strażnicy w Blenderze (prostokątny prześwit nad nadprożem i nad nadprożem okienka).
- Test "co dziś pada": `test_checks.py` „a course over a lintel”: drzwi 1,6 m w murze z warstw po 27 cm; warstwa 1,58-1,85 m dostaje nad drzwiami blok od 1,72 m do 1,85 m (`course_fillers`); bez poprawki lista pusta (pada), z poprawką przechodzi.
- Przyczyna: wycięcie otworu liczone na całą warstwę. Poprawka: nad nadprożem i pod parapetem, w obrębie warstwy, krótszy blok z zaprawą (`course_fillers`). Wszystkie modele wyeksportowane ponownie.

### B-034 [S2] Otwory w narożniku: szczelina przy drzwiach biura utrzymania
- Status: naprawione (2026-11-29, zgłoszenie właściciela: „szczelina w ścianie przy drzwiach”)
- Miejsce i liczba wystąpień: `models.py` `_room` i `bo_works.py`: otwór ściany frontowej lub tylnej sięgał w grubość ściany bocznej, więc przy narożniku zostawała szczelina od ziemi po nadproże. Pięć modeli z historiami: biuro utrzymania (drzwi 1,7-2,5 m przy ścianie do 2,1 m), dom poziomu 4 (drzwi i okno skrzydła), dom poziomu 5 (okno parteru 2,50-2,95 m przy 2,92 m, okno piętra, drzwi i okno skrzydeł), dom poziomu 6 (dwa okna piętra), spichlerz z dźwigiem (drzwi strychowe 6,30-7,10 m przy 6,80 m).
- Dowód: zrzut biura z bliska (prześwit przy wschodnim narożniku); `BO_AUDIT=1` wypisuje wiersze `CORNER`, przed poprawką 9 otworów, po niej 0.
- Test "co dziś pada": `test_checks.py` „a door into the corner”: drzwi 0,8 m na 1,7 m w ścianie 2,4 m z bocznymi po 0,3 m zgłoszone, na 1,2 m nie; eksport każdego modelu przerywa się na otworze w narożniku (`bo_detail.openings_in_corners`).
- Przyczyna: położenie otworu liczone od zewnętrznego narożnika bez odjęcia grubości ściany bocznej. Poprawka: otwory przesunięte (drzwi biura na 1,2 m, okna domów o 5-15 cm, drzwi strychowe spichlerza na 6,0 m i maszt dźwigu na 6,8 m, żeby ładunek trafiał w środek drzwi); modele wyeksportowane ponownie.

### B-033 [S2] Lico przy granicy działki migotało (murek zamożnego gospodarza)
- Status: naprawione (2026-11-29, zgłoszenie właściciela: „interferująca tekstura na murku”)
- Miejsce i liczba wystąpień: `tools/blender/bo_asset.py`, `Builder._wonk` (ręczne wybrzuszenie i przechył brył): wierzchołek wypchnięty poza działkę był przycinany do jej krawędzi, więc wszystko przy krawędzi lądowało na jednej płaszczyźnie; dotyczyło każdego modelu (np. dom poziomu 3: 778 wierzchołków, młode gospodarstwo: 2677, agora: 264), widoczne na murku z cegły przy granicy działki (cegła i zaprawa na jednej płaszczyźnie walczyły o głębokość).
- Dowód: zrzut gry z bliska: kreskowanie lica w świetle, bez cieni i bez obrysu tak samo; po eksporcie bez zaprawy lico czyste; licznik przyciętych wierzchołków w `_wonk` (przycięte wierzchołki murka).
- Test "co dziś pada": `test_checks.py` „the swell at the plot's edge”: cegła 1,2 cm i zaprawa 1,4 cm od krawędzi, po `_wonk` lico cegły przed licem zaprawy; na starym kodzie oba na 0,0 (pada), z poprawką przechodzi.
- Przyczyna: przycinanie położenia zamiast ograniczenia przesunięcia. Poprawka: przesunięcie boczne wygasa w pasie przy krawędzi (dwa razy największe przesunięcie w modelu), co zachowuje kolejność wierzchołków i relief i nie wychodzi poza działkę. Przy okazji: faza cegieł murów z bloków najwyżej 15 % wysokości warstwy (3 cm ścinały 6,5-centymetrowej cegle po trzeciej części). Wszystkie modele wyeksportowane ponownie.
- Uwaga: okapy części dachów sięgają 4-14 cm poza północną krawędź działki i nadal są przycinane do niej (od strony kamery niewidoczne); do osobnego sprawdzenia.

### B-032 [S2] Elementy budynków bez kolizji; części ruchome przez stóg
- Status: naprawione (2026-11-29)
- Miejsce i liczba wystąpień: dachy wszystkich budynków (dachówki, strzecha, gąsiory, antefiksy, komin) poza kontrolą rekwizytów; bez pudełek: płoty magazynu drewnianego i młodego gospodarstwa, koła i dyszel wozu, nadproże bramy, boczne poręcze balkonów, kołki szałasu, belka żurawia magazynu, kwiaty w rabatach i donicach, mur basenu (bryła 1,08 m przy murze do 1,58 m), cokół, czasza i rzeźby fontann, obserwatorium; w pętli żurawia studziennego wiadro przez stóg. Kontrole znalazły przy tym kolizje: słupki pergoli i markizy w okapach skrzydeł domu poziomu 5 (ogrodnicy, garncarze), skrzynię żurawia magazynu 15 cm w ścianie kantoru, wagę magazynu drewnianego w płocie.
- Dowód: zgłoszenie właściciela (wiadro przez stóg); audyt `BO_AUDIT=1`: 48 modeli z elementami bez kolizji (np. `common_housing_7_gardeners`: 1332 liście, 490 elementów `ochre`, 310 dachówek).
- Test "co dziś pada": `test_checks.py` (pętla przez stóg zgłoszona, przez dozwolony nie); eksport każdego modelu przerywa się na elemencie bez kolizji (`Builder.uncovered`) i na rekwizycie w dachu; 199 modeli przechodzi.
- Przyczyna: kontrole sprawdzały tylko zarejestrowane pudełka, nie to, czy każdy element jakieś ma; części ruchome nie miały kontroli wcale.

### B-030 [S3] Kępa trawy przy krawędzi działki mogła wyjść poza obrys
- Status: naprawione (przed commitem, przy szczegółach gospodarstw 2026-11-29)
- Miejsce i liczba wystąpień: `tools/blender/bo_detail.py`, `grass`: środek kępy losowany 8 cm od krawędzi, promień do 9 cm; dotąd żaden zapisany model (eksport przerywa się na naruszeniu), pierwszy raz w `carrot_farm_wealthy` po dodaniu donicy i prania.
- Dowód: eksport `carrot_farm_wealthy` przerwany: "grass 3 leaves the plot".
- Test "co dziś pada": kontrola eksportu `check_props` ("leaves the plot") pada bez poprawki na `carrot_farm_wealthy`, przechodzi z nią; `check_models` 176 modeli, 0 naruszeń.
- Przyczyna: margines losowania mniejszy niż największy promień kępy. Poprawka pomija kępę, która wyszłaby poza działkę, bez zmiany kolejności losowania (trawa w pozostałych modelach bez zmian).

### B-029 [S2] Kolory palety dodane po 47. wychodziły czarne
- Status: naprawione (przed commitem, przy agorze 2026-11-29)
- Miejsce i liczba wystąpień: `game/shaders/building.gdshader`, odczyt części: `clamp(..., 0, 46)`; każdy kolor od 47 (kamienie posadzki agory, markizy szafranowa i purpurowa).
- Dowód: zrzut gry, posadzka agory w czarnych łatach, pasy markizy stoiska z winem czarne; `check_models` i `test_shaders` przechodziły.
- Test "co dziś pada": `check_models.py` sprawdza, że shader przycina numer koloru do `PALETTE.length() - 1`; ze stałą 46 zgłasza naruszenie.
- Przyczyna: stała z ostatnim numerem palety wpisana ręcznie przy palecie 47 kolorów; poszerzenie palety jej nie zmieniło.

### B-028 [S3] Zepsuty shader budynku przechodził testy bez okna
- Status: naprawione (luka w testach)
- Miejsce i liczba wystąpień: `game/shaders/building.gdshader`, raz przy przebudowie palety magazynu (przecinki palety w komentarzach, 2026-11-29); wyłapał go dopiero zrzut.
- Dowód: `test_ui.gd` przechodził, choć shader się nie kompilował; Godot w trybie bez okna zgłasza błąd shadera tylko w logu i kończy z kodem 0.
- Test "co dziś pada": `game/tests/test_shaders.gd` kompiluje każdy `*.gdshader` gry i łapie zgłoszenia przez `Logger`; najpierw sprawdza, że wykrywa celowo zepsuty shader. Z zepsutą stałą palety w `building.gdshader` kończy z kodem 1.
- Przyczyna: żaden test bez okna nie kompilował shaderów. Test jest w CI.

### B-027 [S1] Zapis z półspadkiem nie dawał się wczytać
- Status: naprawione
- Miejsce i liczba wystąpień: `core/src/serialize_city.cpp` `read_tile`; każdy zapis mapy z półspadkiem (demo greckie od dodania wzgórza, 2026-11-29).
- Dowód: `test_ui.gd` „the save was loaded” i „the file holds the state exactly” padały; `BoSimulation.load` zwracało `save.corrupt`.
- Test "co dziś pada": "a map with ramps and half slopes saves and loads (L-099; the loader took only ramps 1-4)" (`core/tests/test_save.cpp`), pada bez poprawki.
- Przyczyna: odczyt kafla odrzucał wartość rampy powyżej 4, a półspadek (commit def00ba) używa 5-12. Format bez zmian, odczyt przyjmuje teraz 0-12.

### B-023 [S2] Dane w postaci obiektu po cichu dawały wartość domyślną
- Status: naprawione
- Miejsce i liczba wystąpień: `core/src/data_economy.cpp` `load_production`; `max_storage_distance` przystani i nabrzeża jeżowców (300 zamiast pomiaru 25/40) oraz `loads_per_year` w postaci `{"close": n, "dist20": m}` u przystani, nabrzeża, odlewni, rafinerii i innych wydobywczych (0 zamiast 13).
- Dowód: sonda na zapisie demo bogów (`max_storage_distance == 300`); test poniżej na starym kodzie: 300 == 40 i 0 == 13 dla każdego takiego wpisu.
- Test "co dziś pada": "every production distance and rate reads as written, in any of its forms (production.json, B-023)" (`core/tests/test_data.cpp`), pada bez poprawki.
- Przyczyna: loader rozumiał liczbę i tablicę, a obiekt pomiarów według odległości od źródła oddawał domyślną. Teraz wspólna funkcja `measured` czyta wszystkie trzy postacie: zasięg dowozu to najdłuższy zmierzony, tempo to pomiar przy źródle [ZAŁOŻENIE, L-103]. Demo greckie straciło przez to zarazę (krótszy dowóz ryb, zdrowsze miasto); pierwsza infirmeria stoi teraz od dnia 160, więc zaraza przychodzi z higieny poniżej 40 (Z:84-85).

### B-026 [S2] Przy dwóch potworach w mieście żaden heros nie przychodził, gdy pierwszy nie miał spełnionych wymagań
- Status: naprawione
- Miejsce i liczba wystąpień: `core/src/monsters.cpp` `summon_hero`; każde miasto z dwoma potworami (demo herosów: Bellerofont spełniał wszystko od dnia 512, a wezwanie odmawiało, bo pierwszy był Sfinks Atalanty).
- Dowód: sonda bramki "demo gate: heroes": `bellerophon` bez braków, `myth.hero_requirements` przy każdym wezwaniu.
- Test "co dziś pada": "with two monsters in the city the hero whose demands are met comes; a hall holds one hero (B-026)" (`core/tests/test_heroes.cpp`), pada bez poprawki.
- Przyczyna: wezwanie brało herosa pierwszego żywego potwora i odmawiało, gdy ten nie miał kompletu. Teraz przychodzi pierwszy potrzebny heros ze spełnionymi wymaganiami; jeden dom herosa mieści jednego herosa (`myth.hall_taken`, buildings.json `per_hero`).

### B-025 [S2] Cytadela Posejdona nigdy się nie kończyła: nikt nie wbudowywał orichalku
- Status: naprawione
- Miejsce i liczba wystąpień: `core/src/sanctuary.cpp` `phase_goods`; każda cytadela (demo bogów Atlantydy: cała budowa stała przez 6 lat z 16 orichalku do wbudowania). Przy okazji `data_economy.cpp` nie wczytywał orichalku cytadeli do materiałów.
- Dowód: log bramki "demo gate: Atlantean gods": `sanctuary_poseidon_citadel marble:0 orichalc:16 sculpture:0 wood:0` od dnia 863 do końca.
- Test "co dziś pada": "the Citadel of Poseidon is finished with its orichalc (P:26, B-025)" (`core/tests/test_expansion_myth.cpp`), pada bez poprawki.
- Przyczyna: fazy budowy sanktuarium (S-005) znały tylko marmur, drewno i rzeźby; orichalk występował tylko w pomnikach. Teraz wchodzi do ostatniej fazy razem z rzeźbami [ZAŁOŻENIE, L-134].

### B-024 [S1] Wezwanie Herkulesa lub Tezeusza kończyło się wyjątkiem; czterech herosów nie dało się wezwać
- Status: naprawione
- Miejsce i liczba wystąpień: `core/src/monsters.cpp` `requirement_met`; Herkules, Tezeusz (podstawa), Atalanta, Bellerofont (dodatek); każda próba wezwania.
- Dowód: test "heroes: a city that has all they ask for..." na starym kodzie: `THREW exception: "stoll"`, SIGABRT; wymagania `win_any_panhellenic_game`, `working_stadium`, `citywide_*` zawsze niespełnione.
- Test "co dziś pada": `core/tests/test_heroes.cpp` (5 przypadków: komplet wymagań każdego herosa, każde wymaganie od stanu miasta, Hall przy pałacu i atrakcyjność, mury z luką i bez, każdy z 16 potworów wzywa swojego herosa); pada bez poprawki.
- Przyczyna: wymagania z dwukropkiem bez liczby (`hall_appeal:good`, `hall_culture_access:excellent`) trafiały do `std::stoll`, a wymagania czekające na moduły (L-116) zwracały `false` także po ich powstaniu. Teraz wymagania są w `core/src/hero_requirements.cpp`, liczone według L-116, a do `stoll` trafiają tylko cyfry.

### B-022 [S2] Rzemieślnicy czekali bez końca na placu bez materiału, gdy inne sanktuarium miało go na miejscu
- Status: naprawione
- Miejsce i liczba wystąpień: demo bogów: Zeus z kompletem materiałów na placu od dnia ok. 400 bez postępu; wcześniej Afrodyta (marmur, drewno i rzeźby na placu) i Demeter.
- Dowód: `BO_DEMO_HOUSE` na placu i gildii: `on_site marble 97 ... sculpture 22 ... wood 28` bez zmian przez lata, rzemieślnik gildii stoi przy innym placu.
- Test "co dziś pada": "artisans build where the stone is, not idle at the nearest empty site (Z:117, B-022)" (`core/tests/test_gods.cpp`), pada bez poprawki.
- Przyczyna: gildia wysyłała rzemieślnika na najbliższy niedokończony plac, a ten czekał tam, aż przyjdzie materiał. Teraz gildia wybiera najbliższy plac z materiałem na bieżącą fazę, a bezczynny rzemieślnik wraca, jeśli inny plac ma pracę (`core/src/sanctuary.cpp` `has_work`) [ZAŁOŻENIE: Z:117 nie opisuje wyboru placu].

### B-021 [S3] Magazyn z rozkazem Get nie zasilał stoczni obok (odrzucone: błąd układu demo, nie rdzenia)
- Status: odrzucone 2026-11-27
- Miejsce: demo bogów, magazyn (55,43) i stocznia (61,47), potem magazyn (49,43) i stocznia (39,47).
- Dowód: testy z "(Z:67, B-021)" i "(Z:141, B-021)" w nazwie (`core/tests/test_goods.cpp`, `core/tests/test_naval.cpp`): magazyn z rozkazem Get zasila warsztat i stocznię przy wspólnej drodze. W demo droga brzegowa była odcięta od sieci, potem stocznia leżała poza zasięgiem 40 kafli (objazd ok. 47).
- Co zostaje: kontrola `cut_off` w bramkach demo (`core/tests/demo_probes.h`): każdy budynek z dostępem do drogi musi być połączony drogą z punktem wejścia, a mapa musi go mieć; test "the demo gates find a building whose road does not reach the land entry (B-021)". Kontrola wykryła, że w obu mapach demo bogów droga zasłaniała znacznik wejścia 'E' (poprawione w `tools/make_demo_gods.py`).

### B-020 [S1] Awaria symulacji przy rozkazie dla kompanii, której żołnierz zniknął tego dnia z mapy
- Status: naprawione
- Miejsce i liczba wystąpień: demo greckie z przekupieniem najazdu (dzień 433) i z Auto-Defend: wyjątek `std::out_of_range` w `soldier_killed` (combat.cpp) i `send_company_home` (military.cpp).
- Dowód: `gdb -ex "catch throw"` na bramce demo, `map::at` dla identyfikatora usuniętego piechura.
- Test "co dziś pada": "a company breaks ranks while one of its soldiers is already gone from the map (Z:140, B-020)" i "a company is moved and sent home while one of its soldiers is already gone (Z:137-139, B-020)" (`core/tests/test_combat.cpp`); pierwszy pada bez poprawki z `map::at`.
- Przyczyna: lista żołnierzy kompanii czyszczona raz dziennie (`update_companies`), a rozkazy i ucieczka sięgały po nieistniejące postacie. Teraz każdy rozkaz czyści listę (`prune_soldiers`), a ucieczka pomija brakujących.

### B-019 [S2] Łowiska, przystań jeżowców i chata łowców dzików w demo nic nie dawały
- Status: naprawione
- Miejsce i liczba wystąpień: demo greckie, przez całe 10 lat; 4 łowiska i przystań z obsadą 0 %, chata z 4 ładunkami bez odbiorcy.
- Dowód: `BO_DEMO_LOG=2`, linie `fishery ... road 0 staff 0`, `boar_hunters_lodge ... out 4`; licznik bramki `made_fish`, `made_urchins`, `made_pork` = 0.
- Test "co dziś pada": bramka demo, mechaniki `made_fish`, `made_urchins`, `made_pork` (`core/tests/test_demo.cpp` kChains).
- Przyczyna: budynki stały po skosie od drogi (dostęp tylko przez krawędź), oba spichlerze pełne marchwi i cebuli, a chata łowców 27+ kafli od spichlerza przy zasięgu dostawy 27 (S-004). Poprawka w `tools/make_demo.py`: przesunięcie pod drogę, limity 8 ładunków marchwi, cebuli i pszenicy w spichlerzach, chata i stado przy spichlerzu (68,14).

### B-018 [S2] Kompania wybita do nogi zostawała w polu na zawsze i blokowała formowanie armii
- Status: naprawione
- Miejsce i liczba wystąpień: demo greckie, najazd Sparty w roku 6: 17 pustych kompanii motłochu w stanie Marching do końca gry, jeźdźcy z majątków nigdy się nie uformowali.
- Dowód: `BO_DEMO_INV=1`, linie `rabble/ st1 ... n0`.
- Test "co dziś pada": "a company whose soldiers all fell is at home again and forms anew from its houses (Z:136, B-018)" (`core/tests/test_combat.cpp`).
- Przyczyna: `update_companies` wracał kompanię do domu tylko ze stanu GoingHome lub Fleeing; kompania bez żołnierzy w każdym stanie poza służbą za granicą jest teraz w domu.

Od najnowszego. Źródła zgłoszeń: B-002 do B-007 agent weryfikujący, B-008 do B-011 agent przeglądu referencji, B-012 do B-015 przebudowa demo i autopilot, B-016 i B-017 testy taktyk i bramka demo.

### B-017 [S2] Rozkaz taktyki ginął przy codziennym przeformowaniu kompanii
- Status: naprawione: kompania zachowuje taktykę, nowa kompania bierze taktykę kompanii tego samego rodzaju; test "B-017" w `core/tests/test_combat.cpp` (pada bez poprawki)
- Miejsce: `core/src/military.cpp` (`form_companies`).
- Dowód: w demo po rozkazie z dnia 1000 żadna kompania nie miała taktyki innej niż obronna (licznik `tactics_set` 0); bramka tego nie złapała, bo liczyła klucz z zerem jako pokazaną mechanikę (poprawione w `core/tests/test_demo.cpp`).
- Referencja: rozkaz taktyki należy do kompanii (Z:138, `docs/gameplay/11-wojsko.md`).

### B-016 [S3] Jeźdźcy w taktyce specjalnej stali przy wrogu zamiast nękać
- Status: naprawione: jeździec po ciosie jedzie do miejsca przy sztandarze, póki ładuje następny cios; test "special tactics: horsemen harass" w `core/tests/test_combat.cpp` (pada bez poprawki)
- Miejsce: `core/src/tactics.cpp` (`fight`).
- Dowód: po ciosie trasa powrotu była kasowana w następnym ticku przez `stand`, bo wróg wciąż stał obok; jeździec zostawał na 1 pole.
- Referencja: nękanie, atak i odwrót jeźdźców (Z:139, `docs/gameplay/11-wojsko.md`).

### B-015 [S2] Pałac padał, gdy najeźdźca do niego doszedł, bez porównania sił
- Status: naprawione: pałac pada tylko przed armią silniejszą od wojska gracza w polu (suma zdrowia razy atak, [ZAŁOŻENIE, L-110]); słabsi najeźdźcy walczą dalej pod pałacem; test "B-015" w `core/tests/test_fortifications.cpp` (pada bez poprawki)
- Miejsce: `core/src/combat.cpp` (`combat_tick`, `invaders_stronger`).
- Dowód: jeden najeźdźca przy pałacu kończył bitwę porażką, nawet gdy 12 hoplitów gracza stało w mieście.
- Referencja: "wróg silniejszy od obrońców, który dotrze do Palace, zdobywa go" (Z:144, `docs/gameplay/11-wojsko.md`).
- Uwaga: wcześniejsza obserwacja "bitwa bez obrońców kończy się od razu" była błędna: w teście relacji najazd 20 żołnierzy szedł 5 dni i zdobył pałac, którego nikt nie bronił, zgodnie z Z:144.

### B-014 [S2] Winogrona bez odbiorcy blokują wysyłkę oliwek z chaty ogrodników
- Status: naprawione: chata próbuje kolejnych owoców, aż któryś ma odbiorcę w zasięgu; test "B-014" w `core/tests/test_husbandry.cpp` (pada bez poprawki)
- Miejsce: `core/src/logistics.cpp` (`next_shipment` zwracał pierwszy owoc z pełnym ładunkiem; dziś `shipments` i `ship_one`).
- Dowód: w demo chata (6, 46) trzymała 369 jednostek oliwek i 236 winogron, a jej dwie tłocznie przez lata nie dostały oliwek; winiarnia była poza zasięgiem chaty (10 kafli).
- Zgłoszenie pierwotne (wydajność poniżej danych) nie potwierdziło się: 20 pielęgnowanych drzew daje 17-20 ładunków w roku (S-004: ok. 20); test wydajności w tym samym pliku. Druga przyczyna w demo: tłocznie nie miały gdzie oddać oliwy, bo magazyny zapchała wełna (poprawione w `tools/make_demo.py`: limit wełny 12, eksport nadwyżki oliwy).
- Przyczyna: jeden dostawca na budynek i wybór towaru bez sprawdzenia odbiorcy.

### B-013 [S2] Nowa rodzina elity wyprowadza się po 3 dniach, zanim dostanie towary
- Status: naprawione: dom elity porzucany tylko po utracie spełnionych raz warunków (bit `established` w zapisie domu); test "B-013" w `core/tests/test_elite.cpp` (pada bez poprawki)
- Miejsce: `core/src/housing.cpp`, `update_houses`.
- Dowód: w demo rodziny wprowadzały się z towarami 0 i po 3 dniach dom był porzucony (atrakcyjność 34-67, kultura 35-60).
- Referencja: wyprowadzka po **utracie** warunków (`docs/gameplay/03-mieszkancy.md`, Z:34); eZeus trzyma nową rodzinę na poziomie poniżej rezydencji (S-008, `eelitehousing.cpp` updateLevel).
- Przyczyna: brak stanu "jeszcze nie rezydencja".

### B-012 [S2] Rodziny elity nie dostają imigrantów, póki zwykłe domy mają miejsce
- Status: naprawione: dom elity liczy się w pierwszej kolejce zasiedlania (rodzina do 8 osób, L-108); test "B-012" w `core/tests/test_elite.cpp` (pada bez poprawki)
- Miejsce: `core/src/migration.cpp`, `fill_houses`.
- Dowód: w demo 3 domy elity stały puste przez 6 lat przy 2000 mieszkańców.
- Przyczyna: pierwsza kolejka bierze domy z co najmniej 8 wolnymi miejscami, a rezydencja ma 6; rosnące zwykłe domy zawsze mają miejsce.

### B-011 [S3] Cel "sanktuarium" wymaga łaski boga
- Status: naprawione (decyzja właściciela): cel liczy ukończone i stojące sanktuarium bez warunku łaski; test "B-011" w `core/tests/test_gods.cpp` (pada bez poprawki)
- Miejsce: `core/src/scenario.cpp:64` sprawdza cel przez `god_blesses` (`core/src/gods.cpp:24-34`), więc cel przepada także, gdy kapłani nie znajdą ofiar.
- Dowód: instrukcja nie wiąże celu z ofiarami (Z:16, Z:21); eZeus liczy cel z postępu budowy (S-008, `eepisodegoal.cpp:378-401`).
- Przyczyna: użyto warunku błogosławieństwa w miejscu warunku "ukończone i stoi".



### B-010 [S2] Miejsca występów działają bez szkół, gimnazjon szkoli bez stadionu
- Status: naprawione razem z B-008: scena bez szkoły nie występuje, gimnazjon bez stadionu nie wysyła zawodników; testy w `core/tests/test_culture.cpp`
- Miejsce: pola `trains_requires` i `target` w danych spacerujących ignorowane.
- Dowód: Z:108 (gimnazjon nie szkoli zawodnika bez stadionu), Z:105-107 (występy wymagają wykonawców ze szkół).
- Test "co dziś pada": razem z B-008.
- Przyczyna: jak B-008.

### B-009 [S2] Brak limitu jednego pałacu i jednego stadionu
- Status: naprawione: pole `unique` w rozmieszczeniu (`build.only_one`), hipodrom z segmentów wyłączony; test "B-009" w `core/tests/test_culture.cpp`
- Miejsce: pole `"unique": true` w `data/buildings.json` nieczytane przez rozmieszczenie.
- Dowód: Z:95 (jeden pałac), Z:109 (jeden stadion).
- Test "co dziś pada": do napisania (drugi pałac odrzucony).
- Przyczyna: pole danych bez obsługi w `placement.cpp`.

### B-008 [S2] Spacerujący dwufazowi (filozof, aktor, zawodnik) nigdy nie wychodzą
- Status: naprawione: szkoła wysyła wykonawcę do sceny, scena wysyła krążących w trakcie występu (L-120); premia stadionu i muzeum dla miasta; testy "B-008" w `core/tests/test_culture.cpp` (padają bez poprawki)
- Miejsce: `core/src/systems.cpp:73` wysyła tylko `WalkerKind::Roaming`; `TwoPhase` ustawia jedynie `core/src/data.cpp:157`.
- Dowód: mównica, teatr i stadion nie dają kultury; w mieście greckim kulturę daje tylko gimnazjon. Bez kultury domy nie dochodzą do poziomu z wymaganiem rozrywki 35 ani do elity (Z:105-109), więc nie ma też hoplitów i jeźdźców. Testy domów ustawiają pokrycie ręcznie (`core/tests/test_housing.cpp:62`).
- Test "co dziś pada": do napisania (mapa z kolegium i mównicą, pokrycie domu kulturą filozofa).
- Przyczyna: kurs szkoła → miejsce występu nie został zaimplementowany.

### B-007 [S1] Zapis gry w trakcie przygody gubi przygodę i miasto macierzyste
- Status: naprawione: zapis przygody w kontenerze (tekst przygody, krok, kolonie, zapis miasta macierzystego, bieżąca symulacja); `load` rozpoznaje rodzaj zapisu i czyści stary stan; testy "B-007" w test_adventure.cpp i test_simulation.gd
- Miejsce: `gdext/src/bo_simulation.cpp` (`save` zapisuje tylko symulację; `AdventureRun` z zapisem miasta macierzystego jest tylko w pamięci).
- Dowód: po `load()` w nowej instancji `get_adventure()` zwraca {}; `load()` w tej samej instancji zostawia stare `run_`.
- Przyczyna: zapis przebiegu przygody nie powstał (L-119); autozapis z kroku E2 zapisuje tylko demo jednoepizodowe.

### B-006 [S4] Pusty identyfikator scenariusza w kolejnym epizodzie macierzystym
- Status: naprawione: identyfikator `<przygoda>#<krok>`; test w test_adventure.cpp
- Miejsce: `core/src/adventure.cpp`, `start_parent_episode` (podmienia cele i zdarzenia, `id` zostaje z pierwszego kroku pustego epizodu).
- Dowód: `get_scenario()["id"]` w drugim epizodzie przykładowej przygody jest pusty.

### B-005 [S3] Brak pomnika za założenie kolonii
- Status: naprawione: pomnik kolonii po epizodzie kolonii; test w test_adventure.cpp
- Miejsce: `core/src/adventure.cpp`; `data/monuments.json` ma wyzwalacz `found_colony`, Z:156 wymienia pomnik kolonii.
- Dowód: po epizodzie kolonii `monuments` w mieście macierzystym jest puste.

### B-004 [S2] Morale kompanii odbudowuje się podczas walki z potworem
- Status: naprawione: brak odbudowy morale, póki potwór walczy w mieście (decyzja właściciela); test "B-004" w test_monsters.cpp (test walki agenta)
- Miejsce: `core/src/combat.cpp`, `recover_morale` (+5 dziennie, gdy nie trwa inwazja).
- Dowód: kompanie walczące z potworem nigdy nie uciekają; żołnierz ginie co ok. 3 dni (−10), odbudowa +5 dziennie.
- Przyczyna: odbudowa sprawdza tylko inwazję, nie potwory w mieście. Do decyzji właściciela, czy walka z potworem to bitwa.

### B-003 [S2] Demo nie da się wygrać
- Status: naprawione: demo budowane etapami przez autopilota (`scenarios/demo_build.json`), dystrybucja przed hodowlą; bramka "demo gate" wygrywa przed 7. rokiem i sprawdza każdą mechanikę
- Miejsce: `game/scenes/boot.gd` (priorytety sektorów), `scenarios/demo.json` (cel 300 mieszkańców).
- Dowód: przez 10 lat ludność 200 (25 chat po 8), farmy, zgrzeblarnia, stadnina, gimnazjon i wieże z obsadą 0; bez żywności domy zostają chatami; 0 kompanii; wieże nie strzelają.
- Przyczyna: 84 pracowników idzie na dystrybucję, utrzymanie i mitologię (priorytet 5), na żywność nie zostaje nikt.



### B-002 [S3] Infirmeria w demo bez dostępu do drogi
- Status: naprawione: nowe demo z `tools/make_demo.py`; każde postawienie z kolejności budowy sprawdza bramka `core/tests/test_demo.cpp` (odmowa = błąd testu)
- Miejsce: `game/scenes/boot.gd`, infirmeria na (9, 9).
- Dowód: w 7. miesiącu 1. roku się zawala (brak pracowników i utrzymania).
- Przyczyna: błąd rozmieszczenia w skrypcie demo.

### B-001 [S2] Zapis gry przekłamywał kwarantannę i dni płonięcia budynku
- Status: naprawione (commit z testem "B-001" w `core/tests/test_save.cpp`)
- Miejsce i liczba wystąpień: `core/src/serialize_city.cpp`, `read_risks`; każdy wczytany zapis od formatu v12 z domem w kwarantannie albo płonącym budynkiem.
- Dowód: demo w 412. dniu, zapis i odczyt w tym samym ticku dawały inny hash stanu; dom nr 22 miał kwarantannę 1 dzień przed zapisem i 256 po odczycie. Znalezione przy teście zapisu w interfejsie (krok E).
- Test "co dziś pada": "B-001: burning days and quarantine survive a save" pada bez poprawki, przechodzi z nią.
- Przyczyna: `write_risks` zapisuje cztery liczniki, dni płonięcia (1 bajt), potem kwarantannę; `read_risks` czytał pięć liczb 4-bajtowych, a dni płonięcia na końcu. Zapisy są zgodne wstecz: zmieniła się tylko kolejność czytania, układ bajtów został.
