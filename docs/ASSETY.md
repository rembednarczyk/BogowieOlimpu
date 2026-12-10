# Inwentarz assetów do wyprodukowania

Źródło kategorii i liczności: analiza kodu ładującego grafikę i dźwięk w eZeus (S-008), który używa oryginalnych plików gry. **Z oryginału bierzemy wyłącznie listę kategorii i liczby** (ile animacji, ile wariantów, ile ścieżek). Wszystkie assety tworzymy sami w Blenderze lub z otwartych źródeł (R-002, `docs/02-ORYGINALNOSC.md`). Pełne notatki z cytatami (plik:linia, 364 szablony tekstur) leżą w katalogu roboczym sesji.

## Jak przekładamy oryginał 2D na nasz potok 3D

| Oryginał (sprite'y izometryczne) | Nasz odpowiednik (Godot 4, 3D) |
|---|---|
| 4 poziomy zoomu (kafel 30×15 ... 120×60 px) | jeden model 3D z LOD (2-3 poziomy) |
| 8 kierunków, 5 rysowanych + 3 lustrzane | model obraca się dowolnie; animacja jedna dla wszystkich kierunków |
| klatki animacji (np. chód 12 klatek) | klip animacji; liczba klatek oryginału = wskazówka długości klipu |
| tłum: każdy spacerujący to sprite | tłum: MultiMesh + animacje wypiekane do tekstur (VAT) |
| nakładki animowane na budynek (6-60 klatek) | animowane części modelu, cząsteczki, shader |
| ~55 300 sprite'ów na poziom zoomu | ok. 150 modeli budynków i ich części, ok. 110 typów postaci, 14 bogów, 8 herosów, 17 potworów, ok. 35 jednostek wojskowych |

Wariant awaryjny (gdyby 3D w czasie rzeczywistym było za drogie na telefonie): renderujemy te same modele z Blendera do sprite'ów izometrycznych w 5 kierunkach. Potok musi to umożliwiać od początku.

## Konwencje potoku (wiążące dla `tools/blender/`)

- 1 kafel = 1 jednostka = 2 m rzeczywiste (człowiek 1,8 m to 0,9 kafla, jak spacerujący w grze; działka domu 2×2 kafle to dom ok. 4×4 m); wysokość kondygnacji i proporcje z architektury greckiej (`PRAKTYKI.md` rozdz. 9: kształt realistyczny, stylizacja w materiale i świetle). Skrypty podają wymiary w metrach przez stałą `M` (`tools/blender/bo_asset.py`).
- Front budynku w osi −Y; punkt odniesienia w narożniku obrysu; obrys zgodny z `data/building_stats.json`.
- Postacie: wspólny szkielet humanoida; jeden zestaw "spacerujący standardowy" (chód + śmierć) dla ok. 30 typów, różnice w ubiorze i rekwizytach.
- Towary: osobne modele ładunków (skrzynie, amfory, bele, bloki, sztaby) wspólne dla wozów, magazynów i stosów przy budynkach.
- Każdy asset ma wpis w rejestrze pochodzenia `game/models/provenance.json` (autor, źródło, licencja, zmiany) przed wejściem do repo (R-017).
- Jeden budynek to jedna siatka i jeden materiał (jedno wywołanie rysowania): kolor części z palety (UV0), maski parametrów w kolorach wierzchołków, punkt obrotu części ruchomej w UV1. Pilnuje tego `tools/checks/check_models.py` (bez Blendera, w CI) razem z obrysem z `data/building_stats.json` i zgodnością palety ze shaderem.

Stan (2026-11-27): `tools/blender/models.py` buduje siedem poziomów domu ludu (chata, szałas, lepianka, zagroda chłopska, kamienica czynszowa, mieszkanie, dom miejski), fontannę, spichlerz, magazyn i obserwatorium atlantydzkie; gra wczytuje je w miejsce brył (`boot.gd` `_model`, `_update_looks`). Domy powstają cegła po cegle i dachówka po dachówce (`tools/blender/bo_detail.py`: cegła 40×40×10 cm w wiązaniu z przesunięciem, spoina rosnąca z warstwą, tynk jako powłoka nad cegłą, dachówki płaskie i nakrywające, kalenica, strzecha warstwami, drzwi z desek, okiennice, kolumny doryckie, pitosy); każdy element ma własny próg budowy, więc w grze dom rośnie warstwa po warstwie przez 4 dni gry (`_grow` co klatkę). Dwa widoki: z bliska (LOD0, 25-82 tys. trójkątów, budżet 120 tys.) i z daleka (`_lod1`, 0,3-2,0 tys., budżet 3 tys.), przełączane przy rozmiarze kamery 26 kafli (`LOD_CLOSE_SIZE`). Zrzuty: `screenshot.gd ... build_view=7` (stany spichlerza), `build_view=15` (magazyny: 8 przegród z towarem, historie drewniany, kamienny, z żurawiem; od 2026-11-29), `build_view=8` (siedem poziomów domu i budowa domu miejskiego). Przeglądarka 3D dla właściciela: artefakt „Domy Bogów Olimpu”.

Dobra przy domu (uwaga właściciela 2026-11-27): każdy poziom ma przy sobie dobra, których potrzebuje do rozwoju (`data/housing.json`): żywność od szałasu (worki ze zbożem, kosze z cebulą, figami, marchwią, oliwkami), woda od lepianki (hydria z trzema uchami, studnia w mieszkaniu), wełna od zagrody (bele runa, krosno pionowe z ciężarkami w kamienicy), oliwa od mieszkania (pitosy z pokrywą, amfory z korkiem). Rekwizyty żywności, wełny i oliwy niosą w UV1 numer dobra (`-1 - HouseGood`) i shader pokazuje je tylko, gdy dom ma to dobro w zapasie (`goods`, maska z `house_goods` rdzenia); woda to zasięg, nie zapas, więc hydria stoi zawsze. Zdobienia wyższych poziomów: gzyms, meander w reliefie, antefiksy z palmetą, akroteria, obramienia okien z daszkiem na konsolach, fryz z tryglifami i metopami, toczone tralki balkonu, donice z roślinami, studnia z żurawiem. Odsłonięta cegła i kamienne bloki mają fazowane krawędzie; dachówki to pełne bryły z grubością; naczynia gładkie z interpolacji profilu (48 boków); drewno ułożone fizycznie: każda kłoda leży na dwóch pod sobą w punkcie styku, połówki płaską stroną w dół, obok pieniek z siekierą.

Uwagi właściciela 2026-11-27, wdrożone: rekwizyty nie wchodzą w budynek ani w siebie i mieszczą się na działce (`Builder.solid`, `Builder.prop`, `check_props`: eksport przerywa się z nazwą kolizji); rekwizyty to zamknięte bryły; pitos wysoki i pękaty jako jedna bryła obrotowa z 32 bokami, z wywiniętym wylewem, opaskami i oliwą w środku, amfora z dwoma uchami; sąg z kłód pnia i gałęzi, połówek i ćwiartek z łupania, z korą i jaśniejszym przekrojem, gałęzie na wierzchu; dachy lakońskie (wklęsła dachówka pod spodem, wypukła nakrywająca na łączeniu) ze szczytami osłoniętymi deską wiatrową i rzędem dachówek nakrywających; strzecha z okapem z pojedynczych źdźbeł w dwóch rzędach i kalenicą związaną sznurem; szałas (poziom 2) z drewnianego szkieletu obciągniętego płótnem i skórami, z fałdami, zwiniętą klapą wejścia, linkami do kołków i paleniskiem; kolumny doryckie żłobkowane (40 boków) z entazą; drzwi z okuciami, okna w ramach ze szczeblinami.

Uwagi właściciela 2026-11-28, wdrożone:
- Dachy nie wchodzą w obrys innej części budynku: ściany, cokoły i kolumny należą do grup (`group`), `check_props` sprawdza punkty każdego dachu względem ścian innych grup. Przybudówki (skrzydło zagrody, skrzydła mieszkania, portyk domu miejskiego) mają dach jednospadowy (`shed_roof`) opadający od wyższej ściany.
- Balkon kamienicy: drzwi z piętra na balkon, balustrada zamknięta z trzech stron (słupki narożne i przyścienne, poręcz, dolny rygiel, tralki), każda tralka sprawdzana w obrysie płyty.
- Trochę stylu Ghibli: paleta cieplejsza i nasycona (28 pozycji, nowe: trawa, trzy kolory kwiatów, pranie); okiennice turkusowe albo ochrowe; w `building.gdshader` funkcja `light()` z miękkim przejściem światła w cień (smoothstep od -0.05 do 0.35), cień chłodny, niebieskawy, strona słoneczna ciepła, cienka ciepła poświata na krawędziach, lekkie plamy koloru jak od pędzla. Zieleń z `bo_detail.py`: kępy trawy i polnych kwiatów tylko na wolnym gruncie (promienie w górę i kolizje z bryłami), bluszcz na ścianach (lepianka, mieszkanie), skrzynki z kwiatami pod oknami (kamienica, mieszkanie, dom miejski), kwitnące donice, pranie na sznurze w zagrodzie. Kalenice lekko się uginają (`sag` 0.05 m).

Uwagi właściciela 2026-11-28 (druga runda), wdrożone:
- Zamiana modeli: poziom 1 to namiot (szkielet z płótnem i skórami, bez dóbr, bo poziom 1 ich nie potrzebuje), poziom 2 to chata z gliny ze strzechą, przy niej worki zboża i kosz cebuli (żywność od poziomu 2, `data/housing.json` Fd). Nazwy poziomów w danych bez zmian (do decyzji, `docs/11-OTWARTE-PYTANIA.md`).
- Nieregularność ręcznej roboty we wszystkich budowlach (`Builder._wonk` w `bo_asset.py`): jedno gładkie pole wygina cały model razem z rekwizytami, więc nic nie wchodzi w ścianę: budynek lekko się przechyla (do 1,2 cm na metr wysokości), ściany pęcznieją w dwóch trzecich wysokości (2-3,5%), linia dachu faluje (do 3,6 cm). Ziemia i działka zostają na miejscu, ziarno z nazwy modelu. Długie płaskie ściany dostają przed wygięciem więcej wierzchołków, żeby tynk wyginał się razem z cegłami. Widok z daleka (LOD1) ma tylko przechył, bez zagęszczania, i mieści się w budżecie 5000 trójkątów.
- Przerysowana greckość: terakotowe kominy z pękatą donicą i daszkiem na trzech nóżkach na kalenicach poziomów 3-7, laurowe wieńce z czerwoną wstążką nad drzwiami zagrody, mieszkania i domu miejskiego, czarnofigurowe pasy z czerwonymi liniami na amforach i hydriach, akroteria o połowę większe.

Uwagi właściciela 2026-11-28 (trzecia runda), wdrożone:
- Dachy łukowe: każda połać dachówkowa ugina się między okapem a kalenicą (`curve` 0,09 m: okap płaski, połać stromieje ku kalenicy), kalenica wygina się w środku (`sag` 0,08 m). Szczyty ścian idą pod spodem łuku, więc nie ma szpary ani tynku przebijającego dachówkę. Wzorzec: charakterystyczne wygięte dachy gry referencyjnej, oglądane tylko jako proporcja (zrzut właściciela, poza repo); kształt i detal nasze.
- Dach przestał wyglądać jak drewniany: podkład pod dachówkami leży 14 cm pod połacią, w kolorze ciemnej terakoty, i nie wychodzi między gąsiorami; deska wiatrowa na szczycie zastąpiona murowaną obróbką w materiale szczytu, deska przy wyższej ścianie dachu jednospadowego zastąpiona zaprawionym rzędem dachówek.
- Kamienica bez lewitujących części: belki balkonu podparte zastrzałami z kamiennych wsporników w ścianie, zamiast wiszących haków. Od 2026-11-28 (uwaga właściciela: zastrzały odchylały się na zewnątrz) balkon wisi na czterech żelaznych ściągach od płyt w ścianie pod fryzem do przedniej poręczy, bez zastrzałów pod spodem.

## Warianty i historie domów (plan 2026-11-28, przyjęty)

Stan 2026-11-28: kroki (a), (b) i (d) zrobione.
- Generator: `tools/blender/bo_story.py`. Funkcja poziomu deklaruje wolny grunt (`slot`: podwórze, pas przy ścianie, róg), `dress` stawia zestaw historii w kolejności, każdy element w pierwszym wolnym miejscu (bryły, rekwizyty i promienie z ziemi jak przy trawie), na końcu `check_props`. Element, który się nie zmieści, eksport wypisuje jako `NO ROOM`.
- Historie poziomów 1-3 (`common_housing_<poziom>_<historia>.glb` z LOD1): pasterze (żerdź z runem, kij pasterski z dzwonkiem i bukłakiem, płot z wikliny, ława do strzyżenia z runem), garncarze (koło garncarskie, piramidy garnków, piec z gliny, półka z naczyniami; dom lustrzany, ściany chaty bielone, namiot ochrowy), ogrodnicy i pszczelarze (grządka, tyczki z fasolą, donice z ziołami, gliniane ule na kamieniu; w lepiance pergola z winoroślą nad drzwiami; namiot z płótna w zgaszonej zieleni (od 2026-11-28; błękit zostaje dla dachów budynków publicznych)).
- Gra (`boot.gd`): historia z id budynku (`house_story`), trwała przy awansie i po wczytaniu; dom obrócony o 0, 90, 180 albo 270 stopni (`house_turn`) i w skali 0,92-1,00 (`house_scale`), zawsze w obrysie działki. Test w `test_ui.gd`: trzy historie, cztery obroty, domy na działkach, historia ta sama na każdym poziomie.
- Poziomy 4-7 (2026-11-28, krok c): każda historia ma na każdym poziomie jeden duży element od frontu, czytelny z kamery gry. Pasterze: farbowana wełna na sznurze w zagrodzie, na balustradzie kamienicy, na drągu między skrzydłami mieszkania, kolorowe tkaniny między kolumnami domu miejskiego. Garncarze: pasiasta markiza z wiszącymi garnkami nad drzwiami zagrody, nad balkonem kamienicy (amfory na balkonie) i na dwóch słupach nad dziedzińcem mieszkania; garnki i talerze między kolumnami i dwa kratery na portyku. Ogrodnicy: winorośl na ramie nad drzwiami zagrody i nad balkonem kamienicy, pergola nad dziedzińcem mieszkania, winorośl na kolumnach i wzdłuż architrawu domu miejskiego. Garncarze mają dom lustrzany na każdym poziomie. Razem 21 modeli historii z LOD1 (`bo_story.py`: `skeins`, `awning`, `vine_canopy`, `swag`, `column_vine`, `garland`, `hanging_pots`, `krater`).
- Szałasy (poziom 1, 2026-11-28, uwaga właściciela: mniejsze, różnej wielkości i kształtu, do połowy działki, bez wrażenia obozu wojskowego): pasterze niska kopulasta chata z wygiętych tyczek pod skórami (średnica 2,6 m, wys. 1,95 m), garncarze wiata jednospadowa otwarta od frontu z ławą i garnkami (2,8 x 1,6 m), ogrodnicy mały namiot z kalenicą (2,2 x 1,8 m), wersja bez historii namiot 2,4 x 2,0 m; każdy przesunięty na działce, obrys z okapem 26-37 % działki, reszta na rekwizyty historii i zieleń.
- Wzmocnienie domu miejskiego (2026-11-28): garncarze dostali pasiastą markizę z sześcioma garnkami pod architrawem, nad schodami; ogrodnicy winorośl od kolumn przez architraw na dach portyku (liście leżą na dachówkach tam, gdzie trafiają promienie z góry, zwisają z okapu, winogrona na szypułkach).
- Zamiana 2026-11-28: poziom 5 to mieszkanie, poziom 6 kamienica (z oliwą; ponad mieszkanie także w detalu: czerwony malowany fryz pod gzymsem, meander na froncie, antefiksy, akroteria); wpisy niżej i wyżej o "kamienicy (poziom 5)" dotyczą dziś poziomu 6.
- Mieszkanie: skrzydła stały 30 cm nad ziemią bez cokołu; dostały własne cokoły (grupy skrzydeł).
- Drzwi do drogi: obrót domu wybierany spośród tych, przy których drzwi patrzą na najbliższą drogę (do 4 kafelków, `door_turns` w `boot.gd`); bez drogi w zasięgu dowolny.
- Do zrobienia: pozostałe budowle; elementy ziemne historii (kij, garnki) dla poziomów 4-7, gdzie zostanie miejsca.

Cel właściciela: każdy dom opowiada swoją historię, miasto jest bardziej zróżnicowane; każdy budynek ma 2-3 warianty.

1. **Historia trwa przez poziomy.** Historia to rodzina, która rośnie razem z domem: namiot pasterzy staje się chatą z zagrodą dla owiec, potem kamienicą z krosnem, w końcu domem miejskim z warsztatem tkackim. Dom dostaje historię przy postawieniu i zachowuje ją przy awansie.
2. **Wybór bez rdzenia.** Historia jest czystą oprawą: `boot.gd` liczy ją z id budynku (mieszanie z solą, modulo liczba historii), więc ten sam dom ma tę samą historię po wczytaniu zapisu, a sąsiedzi rzadko są tacy sami. Rdzeń, zapis i złoty hash bez zmian. Model: `common_housing_<poziom>_<historia>.glb`, gdy go brak, `common_housing_<poziom>.glb`.
3. **Trzy historie domów zwykłych (propozycja):**
   - pasterze: suszące się runo, płot z wikliny, dzwonek, ława do strzyżenia, potem krosno i bele wełny;
   - garncarze: piramidy garnków, mały kopulasty piec, półka z suszącymi się naczyniami, malowane amfory i kratery, w domu miejskim lada z naczyniami;
   - ogrodnicy i pszczelarze: grządki, gliniane ule leżące poziomo, pergola z winoroślą nad wejściem, gołębnik na dachu w wyższych poziomach.
4. **Co się zmienia w wariancie:** zestaw rekwizytów historii, akcenty kolorów (drzwi, okiennice, tkaniny), układ (drzwi z lewej lub z prawej, lustrzane skrzydła), jedna cecha bryły (pergola, schody zewnętrzne na dach, loggia zamiast balkonu, gołębnik) i własny detal grecki historii (herma przy bramie, ołtarzyk domowy, malowany fronton).
5. **Generator, częściowo.** Bryła zostaje pisana ręcznie w `models.py`, z przełącznikami wariantu (`story`), bo to ona daje jakość. Rekwizyty rozstawia generator w nowym `tools/blender/bo_story.py`: funkcja poziomu deklaruje wolne miejsca (`b.slot(nazwa, prostokąt, rodzaj)`: podwórze, ściana, parapet, kalenica), a `dress(b, story, level, rng)` wypełnia je zestawem historii według priorytetu i pomija to, co by kolidowało (ta sama kontrola co dla trawy i `check_props`). Opis historii (zestawy, kolory, cechy na poziom) w `tools/blender/stories.py` jako dane. Nieregularność ma ziarno z poziomu i historii.
6. **Pozostałe budowle:** ten sam mechanizm, 2-3 warianty każdej, gdy dostaną pełny model. Fontanna ma je od 2026-11-28: misy (na razie zamiast lwa), delfin, amfora (`tools/blender/bo_fountain.py`, `STYL-BUDOWLI.md` rozdz. 16); pełna z płynącą wodą tylko, gdy pracuje.
7. **Przeglądarka:** przyciski historii obok poziomów.
8. **Kolejność:** (a) sloty i `dress` bez zmiany wyglądu obecnych modeli; (b) trzy historie poziomów 1-3; (c) poziomy 4-7; (d) wybór w `boot.gd` i test w `test_ui.gd`: różne id dają różne historie, awans zachowuje historię; (e) pozostałe budowle.
9. **Koszt:** 21 modeli domów i 21 widoków z daleka. Teraz 18 plików waży 45 MB, z historiami około 130 MB. Przed krokiem (b) trzeba zdecydować o przechowywaniu (Git LFS albo generowanie przy budowaniu).

## Parametry budynku: wiek, stan, praca (plan 2026-11-27)

Jeden model budynku i jeden shader (`game/shaders/building.gdshader`) dają wszystkie stany z O-005 i wiek. Oprawa tylko czyta stan rdzenia; parametry liczy `boot.gd` co dzień gry i podaje jako `instance uniform` (przy przejściu na MultiMesh, moduł E3: te same cztery liczby w `INSTANCE_CUSTOM`).

| Parametr | Zakres | Z czego (rdzeń, `get_buildings`) | Co widać |
|---|---|---|---|
| `build` | 0-1 | `age_days` / 4 dni (ok. 3,4 s przy 1x) | fundament, mury, dach po kolei; rusztowanie do końca budowy (tylko obraz, budynek działa od pierwszego ticku, O-005) |
| `age` | 0-1 | `age_days` / 1 920 dni (10 lat) | patyna: przygaszony tynk, zabrudzenie przy ziemi, mech na dachu; [ZAŁOŻENIE] liniowo |
| `damage` | 0-3 | `damage_risk` / próg 960: od 40 %, 70 %, 90 % | 1 pęknięcia na tynku, 2 odpadający tynk (kamień pod spodem), 3 przechylone luźne części |
| `fire` | 0-3 | `burning_days` z 32: faza 1 do 1/3, 2 do 2/3, 3 reszta | 1 sadza i żar, 2 płomienie (cząsteczki, etap E), 3 zwęglenie |
| `working` | 0/1 | obsada > 0 i brak klątwy | ruchome części w ruchu (np. kopuła obserwatorium, prasa, krosno, woda w fontannie) |
| wariant | | poziom domu (`house_level`), kategoria ruiny | osobny model na poziom domu; ruina osobnym modelem na kategorię |

Maski części w kolorach wierzchołków modelu (eksport glTF `COLOR_0`), ustawiane w skryptach Blendera:

| Kanał | Znaczenie |
|---|---|
| R | etap budowy części: 0 fundament, 1/3 mury, 2/3 dach, 1 rusztowanie |
| G | tynk lub farba: tu działają patyna, pęknięcia i odpadanie tynku |
| B | część luźna: przechyla się przy `damage` 3 |
| A | część ruchoma: obraca się wokół osi pionowej przez punkt z `UV2` (x, z w metrach), gdy `working` |

Kolor bazowy (stylizowany realizm, etap 1a) idzie w drugim zestawie kolorów materiału według części (tynk, kamień, dachówka, drewno); tekstury CC0 (etap 1b) dojdą w tym samym shaderze jako mapy kafelkowane po świecie, bez zmiany modeli.

Stany domów dopracowane 2026-11-28 (uwaga właściciela: „dopracuj wszystkie stany domów”):
- Budowa: prawdziwe rusztowanie (stojaki, poziome rygle co metr, deski na każdym poziomie, zastrzały, drabina od frontu); szałas z płótna bez rusztowania.
- Wiek: dodatkowo smugi deszczu na murach i więcej mchu na dachówkach.
- Uszkodzenie: 1 pęknięcia przez wszystkie mury (dwie skale, wyraźne); 2 odpada tynk, zsuwają się dachówki (10 %), rwą się płótno i strzecha; 3 więcej tego wszystkiego (25 % dachówek) i cały dom osiada krzywo (pochylenie 3,5 %, luźne części 25 %).
- Pożar: 1 tli się (osmolenie, migoczący żar nisko); 2 płomienie wspinają się po ścianach i dachu (ruchome języki, mocniej na strzesze, płótnie i dachówkach); 3 zgliszcza (czerń, strzecha i płótno spalone do szkieletu, połowa dachówek spadła, żar w ruinie).

Kolejność budowy i zawalenie (uwaga właściciela 2026-11-28: „budowa w realistycznej kolejności”, „realistyczna fizyka zawalania się, tak wyglądają ruiny, z animacją”):
- Budowa: cokół, mury warstwa po warstwie, belki i więźba, zaprawa pod dachówki rząd po rzędzie, dachówki od okapu do kalenicy; stolarka (drzwi, okiennice) od 96,5 % budowy, a wykończenie i dobytek (markizy, rośliny, pranie, dzbany, krosno, sągi, wieńce, kominy) dopiero w ostatnich 2,5 % budowy, gdy dom stoi już pod dachem (`finishing` w `bo_asset.py`, dekorator w `bo_detail.py` i `bo_story.py`).
- Zawalenie, fizyka i pył: zasady dla każdego budynku w `docs/STYL-BUDOWLI.md` rozdz. 13 (i materiały w rozdz. 12); tutaj tylko to, co dotyczy domów.
- Pliki: `common_housing_N_ruin.glb` (kawałek w `UV2.x`, 0 to część stojąca) i `common_housing_N_ruin.bin` („BORU”, klatki, kawałki, fps, potem macierze 3×4 w osiach Godota). Shader czyta je przez teksturę (`ruin_frames`, `ruin_len`, parametr instancji `collapse` w sekundach, -1 to gruz w spoczynku).
- Gra: gdy rdzeń zamienia dom w ruiny (`ruin_building`, to samo miejsce w tym samym ticku), `boot.gd` stawia ruinę tego domu (własną szałasu według historii, `common_housing_1_<historia>_ruin`, inaczej ruinę poziomu) w jego obrocie i skali, odtwarza upadek i pył; po pożarze ruina jest zwęglona (`fire` 3). Ruiny z zapisu (bez domu przed nimi) leżą w spoczynku, poziom 2-4 z id. Ruiny innych budynków zostają na razie płaską bryłą.
- Bez fizyki w czasie gry: upadek jest wypieczony w Blenderze, powtarzalny (ziarno z nazwy modelu), koszt w grze to jedna tekstura na poziom i odczyt w shaderze wierzchołków.

## Animacje postaci (etap 2, Mixamo od właściciela)

Spis czynności wyprowadzamy z kodu eZeus i instrukcji (nazwy animacji i liczby klatek, S-008, rozdz. "2. Postacie" niżej) (R-017: grafikę oryginału wolno analizować, nie kopiować). Właściciel dostarcza klipy z Mixamo, my je wypiekamy do tekstur (VAT, jak w prototypie E4) na wspólnym szkielecie. Wstępny podział: chód i śmierć dla każdego spacerującego; praca w miejscu (budowa, kopanie, zbiór, noszenie wody, gaszenie); występy (aktor w teatrze, filozof na podium, zawodnik na stadionie i gimnazjonie, muzyk); wojsko (marsz, atak wręcz, rzut, strzał, śmierć); bogowie, herosi i potwory po kilka klipów walki i pojawienia. Lista nazw z odpowiednikami Mixamo powstanie na początku etapu 2.

## Budynki interaktywne

Części ruchome sterowane `working` (kanał A): obserwatorium atlantydzkie obraca sferę armilarną na tarasie, fontanna ma płynącą wodę, warsztaty mają ruchome narzędzia (prasa oliwy, krosno, miech kuźni), stadion i hipodrom ruch na trybunach (etap postaci). Ruch tylko w obrazie, symulacji nie dotyczy.

## 1. Budynki

### Mieszkalne
| Asset | Liczba |
|---|---|
| Dom ludu grecki | 7 poziomów × 2 warianty + pusta działka |
| Dom ludu atlantydzki | 5 poziomów (Hovel-Townhouse) × 2; Hut i Shack wspólne z greckimi |
| Dom elity grecki i atlantydzki | po 6 stanów (pusty, 4 poziomy, opuszczony), 4×4; grecki zrobiony 2026-12-04 (`elite_housing_0`, `elite_housing_<poziom>_<historia>`, `tools/blender/bo_elite.py`, `docs/STYL-BUDOWLI.md` rozdz. 67): balustrada z bramą, cyprysy, dom z ciosów `stone_cool`, portyk dorycki od poziomu 2, piętro od 3, stajnia z koniem na 4; historie atleta, kupiec morski, kapłani; opuszczony to ruina poziomu. Do zrobienia: wygląd atlantydzki, więcej koni przy majątku |
| Konie przy Estate | 4 warianty (liczba koni w stajni) |
| Ikony potrzeb domu | 6 par (ma / brak): żywność, wełna, oliwa, wino, broń, konie |

### Produkcja i rolnictwo
| Asset | Zawartość |
|---|---|
| Farmy (pszenica, marchew, cebula) | zrobione 2026-11-29 (`<rodzaj>_farm_<historia>`, `tools/blender/bo_farm.py`): dom pod strzechą, 5 poletek w 6 fazach wzrostu i odłogu, historie stara zagroda, młode gospodarstwo, zamożny gospodarz pod dachówką (`docs/STYL-BUDOWLI.md` rozdz. 19); żuraw studzienny w pętli pracy podlewa pole, 9 ruin |
| Drzewo oliwne, winorośl, drzewo pomarańczowe | 6 faz dojrzewania; wszystkie trzy zrobione 2026-11-30 (`olive_tree`, `grapevine`: `tools/blender/bo_growers.py`, rozdz. 29); drzewo pomarańczowe (`orange_tree`, `tools/blender/bo_orchard.py`, owoce według `ripeness`; `docs/STYL-BUDOWLI.md` rozdz. 28) |
| Growers' Lodge (zrobione 2026-11-30: `growers_lodge_<historia>`, kosze oliwek i winogron według zapasu, sito w pętli, rozdz. 29), Orange Tenders' Lodge (zrobione 2026-11-30: `orange_tenders_lodge_<historia>`, skrzynie według zapasu, bezmian w pętli, rozdz. 28), Dairy (zrobione 2026-11-30: `dairy_<historia>` z zagrodą, dojeniem i kotłem w pętli, pary serów według zapasu, koza `goat` z wymieniem w 2 stanach i skubaniem trawy, rozdz. 33), Carding Shed (zrobione 2026-11-30: `carding_shed_<historia>` z zagrodą, strzyżeniem i czesaniem w pętli, bele runa według zapasu, owca `sheep` z runem w 3 stanach i skubaniem trawy, rozdz. 32), Hunting Lodge, Corral (zrobione 2026-11-30, przebudowane tego dnia według rysunku właściciela: `corral_<historia>` z domem pod dachówką, sekcją bydła w murach z 0-3 krowami i sianem według obłożenia, dziedzińcem w niskim murze, tasakiem w pętli, udźce według zapasu, bydło `cattle_<maść>` w 3 maściach i byk, skubanie trawy, rozdz. 34) | budynek + animacja pracy; Corral: ubój i bydło w zagrodzie; Boar Hunter's Lodge zrobione 2026-11-29 (`boar_hunters_lodge_<historia>`, `tools/blender/bo_hunt.py`, tasak i dzik w pętli pracy, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 24); Hunting Lodge dodatku zrobione 2026-11-29 (`hunting_lodge_<historia>`, ten sam `bo_hunt.py` z jeleniami, wózek z dziczyzną i wieprzowiną; rozdz. 24 punkt 11) |
| Fishery, Urchin Quay | 4 orientacje na brzegu; budowa łodzi, rozładunek; Fishery zrobione 2026-11-29 (`fishery_<historia>`, `tools/blender/bo_fishery.py`, model obracany do wody, łódź na pochylni / przy pomoście / na połowie z pola `boat`, kosze ryb, sieć w pętli; `docs/STYL-BUDOWLI.md` rozdz. 25); Urchin Quay zrobione 2026-11-29 (`urchin_quay_<historia>`, ten sam moduł, schody do wody, kosze jeżowców według zapasu, kosz płukany w pętli; rozdz. 26) |
| Granary | zrobione 2026-11-28 (`granary` w `tools/blender/models.py`, żywność `bo_food.py`): hala z dachem z patyny i dziedziniec z 8 przegrodami w 2 rzędach po 4; w przegrodzie jeden rodzaj żywności, 4 pasy po jednym ładunku, widoczne z góry; z daleka bloki w kolorze żywności; trzy historie: drewniany, kamienny, z żurawiem (`granary_<historia>`; żuraw z kołowrotem przenosi worki w pętli 10 s, R-020); ruina i pył każdej (`docs/STYL-BUDOWLI.md` rozdz. 5 i 14) |
| Storehouse | budynek + **19 towarów × 4 poziomy wypełnienia** na polu + rzeźba |
| Stosy towarów przy budynkach | 4 poziomy dla 10 towarów |
| Warsztaty i wydobycie | Timber Mill (zrobione 2026-11-30: `timber_mill_<historia>` z chatą pod brązową dachówką, kłodami od drwali według kursów, piłą ramową w pętli, tarcicą według zapasu, rozdz. 36), Masonry Shop (zrobione 2026-11-30: `masonry_shop_<historia>` z wiatą, blokiem ciętym na płyty według miesięcy pracy, młotkiem i dłutem w pętli, blokami marmuru według zapasu, rozdz. 35), Black Marble Workshop (zrobione 2026-12-01: `black_marble_workshop_<historia>` z domem o ościeżach i narożnikach z czarnego marmuru, blokiem na saniach ciętym na płyty według miesięcy pracy, polerowaniem płyty w pętli, wypolerowanymi blokami według zapasu, rozdz. 44), Mint (zrobione 2026-11-30: `mint_<historia>` z portykiem, kowadłem i młotem w pętli, koszami rudy srebra według zapasu, monetami od 200 jednostek, rozdz. 38), Foundry (zrobione 2026-11-30: `foundry_<historia>` z kuźnią pod brązową dachówką, koszami rudy według kursów, piecem szybowym i miechami w pętli, sztabami brązu według zapasu, rozdz. 37), Refinery (zrobione 2026-12-02: `refinery_<historia>`: ten sam ciąg co odlewnia (ruda, kopulasty piec z miechem w pętli, spust płynnego orichalku do form, skrzące czerwone sztaby według zapasu) w domu w wyglądzie Atlantydy, rozdz. 45), Sculpture Studio (zrobione 2026-11-30: `sculpture_studio_<historia>` z wiatą, posągiem w pracy, ramieniem cyzelowanym w pętli, sztabami brązu i gotowymi posągami według zapasu, rozdz. 39), Olive Press (zrobione 2026-11-30: `olive_press_<historia>`, kosze oliwek i amfory oliwy według zapasu, młyn i prasa w pętli, rozdz. 30), Winery (zrobione 2026-11-30: `winery_<historia>`, kadź do deptania, kosze winogron i amfory wina według zapasu, mieszadło i deptanie w pętli, rozdz. 31), Armory (zrobione 2026-12-01: `armory_<historia>`: otwarta kuźnia na całą szerokość działki z paleniskiem, kowadłem i korytem w środku, młot kuje rozgrzany miecz w pętli, sztaby brązu i hełmy z tarczami według zapasu, rozdz. 40), Artisans' Guild (zrobione 2026-12-01: `artisans_guild_<historia>` z domem cechu, żurawiem z kołowrotem podnoszącym bęben kolumny w pętli, zapasem budowniczych, rozdz. 42), Horse Ranch (zrobione 2026-12-02: `horse_ranch_<historia>` ze stajnią pod strzechą, koniem pijącym przy korycie w pętli i workami pszenicy według zapasu, wybieg `horse_ranch_enclosure` osobnym modelem z końmi według zapasu, rozdz. 46), Chariot Factory (zrobione 2026-12-02: `chariot_factory_<historia>` z halą w wyglądzie Atlantydy, pudłem rydwanu na kozłach i kołem obracanym na stojaku w pętli, drewnem, końmi przy żerdzi i gotowymi rydwanami na sztorc według zapasu, rozdz. 47), Trireme Wharf (zrobione 2026-12-02: `trireme_wharf_<historia>` z brukowaną pochylnią do wody, trierą na klockach w etapach budowy i gotową przed wodowaniem, bramą z bloczkiem podnoszącą deskę w pętli, drewnem i zbrojami według zapasu, obrót do wody jak łowisko, rozdz. 48): każdy z animacją pracy |

### Dystrybucja, administracja, kultura, nauka
| Asset | Zawartość |
|---|---|
| Agora zwykła i wielka | zrobione 2026-11-29: plac z barwnym wzorem posadzki, pas drogi z krawężnikiem, obrót na drogę; stoiska 6 rodzajów w 3 historiach (`docs/STYL-BUDOWLI.md` rozdz. 18); stoisko z rydwanami (Atlantyda) zrobione 2026-12-02: rydwan na placu, zapasowe koło, markiza w kolorze brązu, koło na chorągwi (rozdz. 18 pkt 12) |
| Stoiska (7) | jedzenie, wełna, oliwa, broń, wino, konie, rydwany; każde z animacją |
| Trading Post, Pier, Palace (2 orientacje), Tax Office, Watchpost, Maintenance Office, Fountain, Infirmary | budynek + animacja; Trading Post zrobione 2026-12-03 (`trading_post_<historia>`, `tools/blender/bo_trading.py`, skład jak w molo, wielki bezmian ważący skrzynię z wózka w pętli, 8 przegród z każdym towarem, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 54); Pier zrobione 2026-12-03 (`pier_<historia>`, `tools/blender/bo_pier.py`, molo z ciosów z żurawiem i kołowrotem w pętli, skład pod patyną, 8 przegród z każdym towarem, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 53); Palace zrobione 2026-12-03 (`palace_<historia>`, `tools/blender/bo_palace.py`, portyk joński, złote dachy, proporce w pętli, 2 orientacje, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 49); Infirmary zrobione 2026-11-29 (`infirmary_<historia>`, `tools/blender/bo_infirmary.py`, kocioł z mieszadłem w pętli pracy i źródło, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 23); Watchpost zrobione 2026-11-29 (`watchpost_<historia>`, `tools/blender/bo_watch.py`, proporzec w pętli pracy, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 22); Maintenance Office zrobione 2026-11-29 (`maintenance_office_<historia>`, `tools/blender/bo_works.py`, ściernica w pętli pracy, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 21), fontanna zrobiona 2026-11-28 |
| College, Gymnasium, Drama School, Podium, Theater, Stadium (2 orientacje, wykonawcy i publiczność) | budynek + animacja; College zrobione 2026-12-03 (`college_<historia>`, `tools/blender/bo_college.py`, sala z portykiem jońskim pod dachówką łupkową, eksedra, cyrkiel kreślący okrąg w piasku w pętli, 3 historie, ruiny; `docs/STYL-BUDOWLI.md` rozdz. 55); Podium zrobione 2026-12-03 (`podium_<historia>`, `tools/blender/bo_podium.py`, mównica z trzech stopni bez dachu, pulpit ze zwojem, zegar wypływowy w pętli, ława słuchaczy, 3 historie, ruiny; rozdz. 56); Gymnasium zrobione 2026-12-03, przebudowane tego samego dnia (`gymnasium_<historia>`, `tools/blender/bo_gymnasium.py`, okrągła arena z piasku i eksedra w półpierścieniu z kolumnadą dorycką pod dachówką łupkową, worek treningowy wahający się w pętli, 3 historie, ruiny; rozdz. 57); Drama School zrobione 2026-12-03 (`drama_school_<historia>`, `tools/blender/bo_drama.py`, sala na cokole ze sceną z desek, maski i malowane tablice, dwa periakty obracające dekoracje w pętli, 3 historie, ruiny; rozdz. 58; amfiteatr z tego dnia przeszedł na teatr); Theater zrobione 2026-12-03 (`theater_<historia>`, `tools/blender/bo_theater.py`, amfiteatr szkoły powiększony do 5×5: skene z trojgiem drzwi, proskenion, logejon z dwoma periaktami w pętli, orchestra, widownia w dwóch piętrach z obejściem, 3 historie, w jednej żuraw z liną i hakiem na aktora, ruiny; rozdz. 59); Stadium zrobione 2026-12-04 (`stadium_<historia>`, `tools/blender/bo_stadium.py`, 10×5 w dwóch orientacjach jak pałac, od 2026-12-04 owalna arena według zrzutu właściciela: piasek z torami i progami startowymi, mur areny, cztery rzędy trybun wokół prostych i zachodniego półkola, trybuna sędziów, kolumnada dorycka w półkolu na wschodzie, brama z napisem w południowej trybunie, hysplex z belkami opadającymi w pętli, fasada z telamonami, kolumnami, fryzem wyścigu rydwanów i filozofami, kolory z palety przewodnika (malowany fryz, meander, szachownice płyt, proporce, donice z kwiatami), 3 historie, ruiny; rozdz. 60) |
| Bibliotheke (zrobione 2026-12-04: `bibliotheke_<historia>`, `tools/blender/bo_library.py`, marmurowa sala pod turkusową dachówką z portykiem, pulpit z przewijanym zwojem w pętli, ława czytelników i stela katalogu, prawdziwe pismo greckie, 3 historie, ruiny, rozdz. 61), University (zrobione 2026-12-04: `university_<historia>`, `tools/blender/bo_university.py`, sala uczonych pod turkusową dachówką, krużganki po bokach dziedzińca, model nieba z krążącymi planetami w pętli, basen z muszlą, 3 historie, ruiny, rozdz. 62), Observatory (zrobione 2026-12-01: `observatory_<historia>`, okrągła budowla na podium z kolumnadą pod turkusowym dachem pierścieniowym, sfera armilarna na tarasie w pętli, rozdz. 41), Laboratory (zrobione 2026-12-04: `laboratory_<historia>`, `tools/blender/bo_laboratory.py`, sala wynalazców pod turkusową dachówką, otwarta pracownia z kulą Herona nad ogniem, koło wodne w korycie z przekładnią zębatą w pętli, 3 historie, ruiny, rozdz. 63), Inventors' Workshop (zrobione 2026-12-04: `inventors_workshop_<historia>`, `tools/blender/bo_inventors.py`, marmurowa sala i wieża z kołem wiatrowym Herona, które przez wały i koła zębate macha skrzydłami Dedala, koła zębate na fasadzie, gołąb Archytasa na drucie, wszystko w pętli, 3 historie, ruiny, rozdz. 64), Museum (zrobione 2026-12-04, przebudowane tego samego dnia: `museum_<historia>`, `tools/blender/bo_museum.py`, świątynia z kolumnadą 7 × 5 wokół marmurowej sali, szerokie schody, dach dwuspadowy z turkusowej dachówki z bogatym gzymsem i pierścieniami Atlantydy, tarcza z morza z kołami zębatymi i wskazówkami Słońca i Księżyca w pętli, basen z muszlami, 2 historie, ruiny, rozdz. 65) | budynek + animacja |
| Hipodrom | zrobione 2026-12-04 (`hippodrome_<kawałek>`, `tools/blender/bo_hippodrome.py`, rozdz. 66): kawałki 4 × 4 prosty, łuk ze słupem zawrotu, meta ze słupem sędziów, kładka jako mostek nad nieprzerwanym torem w 4 kolumnach; piaszczysty tor, mury z turkusową nakrywą, 3 rzędy siedzisk, niebieski pas z meandrem, chorągwie; gra wybiera kawałek i obrót według sąsiadów; bez ruin. Do zrobienia: publiczność, sprzedawcy, konie i rydwany w miejsce pudełek |

### Wojskowe i ozdoby
| Asset | Zawartość |
|---|---|
| Mur | elementy łączące się automatycznie; zrobione 2026-12-05: 6 kawałków (`wall_<kawałek>_<historia>`: słupek, koniec, prosty, narożnik, trójnik, krzyż) × 3 historie, gra dobiera kawałek i obrót po sąsiadach (`tools/blender/bo_walls.py`, `docs/STYL-BUDOWLI.md` rozdz. 69) |
| Wieża, brama (2 orientacje), wieża atlantydzka z orichalkiem | zrobione 2026-12-05: `tower_<historia>`, `tower_atlantean_<historia>` (turkusowy dach, syfony ognia z orichalku), `gatehouse_<historia>` (dwie wieże, przejazd pod łukiem, otwarte skrzydła; obrót według orientacji), `gatehouse_atlantean_<historia>` (turkusowe dachy, łuk z marmuru i turkusowego kamienia, zwornik i okucia z orichalku), po 3 historie, rozdz. 69 |
| Blokada drogi | zrobione 2026-11-29: `roadblock_<historia>` (szlaban, kozły; herma usunięta 2026-11-29), z bliska i z daleka, obrót w poprzek drogi (`docs/STYL-BUDOWLI.md` rozdz. 17) |
| Sztandary kompanii | drzewce, flagi, zwieńczenia (grecki, atlantydzki) |
| Ozdoby greckie | park (3 rozmiary), ławka, ogród, altana, labirynt, staw z rybami, 3 porządki kolumn + łuk łączący, aleja i bulwar (zestawy elementów), 9 pomników pamiątkowych; zrobione 2026-12-05 (`tools/blender/bo_aesthetics.py`, STYL-BUDOWLI rozdz. 70): kolumna w 3 porządkach, park, ławka, ogród kwiatowy, altana, labirynt, staw z rybami, każde w 3 historiach; potem (rozdz. 71-72) bulwar i aleja jako pola ozdoby obracane do drogi (po 2 wzory na przemian) i pomnik pamiątkowy w 3 historiach (posąg, kolumna z trójnogiem, tropajon); potem (rozdz. 75) 6 kolejnych pomników: kula, lira, okręt, kaduceusz, eksedra, rotunda chorega; łuk łączący kolumny (`column_arch`, rozdz. 76): wszystkie ozdoby greckie zrobione |
| Ozdoby atlantydzkie | 12: park wodny (8 wariantów w referencji; u nas 3 historie), poidełko, 2 obeliski, ogród z muszli, zegar słoneczny (zrobione 2026-12-05 wszystkie z tego wiersza: `<typ>_<historia>`, `tools/blender/bo_atlantis_ae.py`, rozdz. 73-74, po 3 historie), delfiny, planetarium, źródło, ogród topiarny, łaźnie (zrobione 2026-12-05: `baths_<historia>`, `tools/blender/bo_baths.py`, okrągła budowla z kolumnadą i dwoma dachami jak obserwatorium, piec z jasnym dymem, basen, 3 historie, rozdz. 68), krąg kamienny |

### Sanktuaria, herosi, piramidy
| Asset | Zawartość |
|---|---|
| Elementy sanktuarium | płytki, schody, ołtarz, ogień ofiarny, poświata; **świątynia w 3 fazach budowy × 4 orientacje** |
| Posągi bogów | 14 bogów × 4 orientacje; posąg nagrody za zadanie: 14 |
| Ofiary | animacje ofiary z byka, owcy, towarów |
| Układy sanktuariów | 14 planów (płytki, posąg, świątynia, ołtarz, pola specjalne: miedź, srebro, drzewa); Gaj Dionizosa zrobiony 2026-12-05 (`sanctuary_dionysus`, `tools/blender/bo_sanctuary.py`: posadzka z rombami, świątynia na krepidomie w fazach budowy według dowiezionych ładunków, ołtarz, kolosalny posąg, 2 menady, pergole z winoroślą, ruina, rozdz. 78); Schronienie Hermesa zrobione 2026-12-05 (`sanctuary_hermes`: portyki dla podróżnych, latający Hermes, hermy, kopiec kamieni); sanktuarium Afrodyty zrobione 2026-12-05 (`sanctuary_aphrodite`: ogród różany, basen-muszla, gołębie, kolos z jabłkiem, 6 postaci z lustrami); sanktuarium Aresa zrobione 2026-12-05 (`sanctuary_ares`: mur z tarczami wotywnymi, tropajon, zaprzęg z brązu, hoplici, kolos z włócznią i tarczą); sanktuarium Hefajstosa zrobione 2026-12-05 (`sanctuary_hephaestus`: kuźnia z paleniskiem i kowadłem, trójnogi, złote służebnice, kolos z młotem); sanktuarium Artemidy zrobione 2026-12-05 (`sanctuary_artemis`: święty gaj cyprysów, mur z trofeami myśliwych, pochodnie przy ołtarzu, 6 łowczyń, kolos z łukiem i sierpem); sanktuarium Apollina zrobione 2026-12-06 (`sanctuary_apollo`: wyrocznia z omfalosem i złotym trójnogiem wśród pięciu laurów, święte źródło z basenem, 6 Muz z kitarami, kolos z kitarą i złotym wieńcem); sanktuarium Ateny zrobione 2026-12-06 (`sanctuary_athena`: portyk sześciu kariatyd, święta oliwka w ogrodzeniu, sowy na kolumnach, kolos w hełmie z włócznią i tarczą, przednie narożniki wolne na gaj oliwny); sanktuarium Atlasa zrobione 2026-12-06 (`sanctuary_atlas`: kolos dźwigający kulę nieba ze złotymi gwiazdami, ogród Hesperyd z drzewem złotych jabłek, wężem i 4 Hesperydami, wotywny stos białego i czarnego marmuru, dwa portyki dla pielgrzymów); Ogród Demeter zrobiony 2026-12-06 (`sanctuary_demeter`: święte pole pszenicy z makami, klepisko z kopcem ziarna i snopami, kolos z pochodnią i kłosami, 10 dziewcząt z koszami pierwocin); sanktuarium Hery zrobione 2026-12-06 (`sanctuary_hera`: krosno peplosu, zagroda świętych krów, 6 malowanych pawi z rozpostartymi ogonami, kolos w koronie z berłem i granatem, przednie narożniki wolne na dwa gaje pomarańczy); sanktuarium Hadesa zrobione 2026-12-06 (`sanctuary_hades`: trzy poziomy z tarasami i schodami, kolos z bidentem i kluczem, trójgłowy Cerber, Styks z łodzią przewoźnika, grota z oparem, róg obfitości ze srebrem, łąka asfodeli, granatowce Persefony, 4 postacie z pochodniami, przednie narożniki wolne na srebro); sanktuarium Posejdona zrobione 2026-12-06 (`sanctuary_poseidon`: trzy poziomy, delfin tryskający do kanału, przelew taflą do wielkiego basenu, kolos z trójzębem na skale, 8 skaczących delfinów i 4 konie z brązu, gaje pinii); sanktuarium Zeusa zrobione 2026-12-09 (`sanctuary_zeus`: cztery poziomy, jedna oś schodów, największa świątynia ze złotym piorunem w tympanonie, ołtarz z popiołu, kolos na tronie z Nike i berłem z orłem, 4 orły i 4 Nike na kolumnach, 14 posągów Zeusa z brązu, dąb wyroczni z 6 trójnogami, gaj dębów); Cytadela Posejdona zrobiona 2026-12-09 (`sanctuary_poseidon_citadel`: pierścienie wody i lądu, mury z trzech kamieni, okrągła świątynia z kopułą, Posejdon w rydwanie-muszli ze skrzydlatymi końmi, 2 Nereidy z delfinami, fontanny w narożnikach); wszystkie sanktuaria mają model |
| Hero's Hall | grecki, atlantydzki + 8 posągów herosów; zrobione 2026-12-05 (grecki): `heros_hall` (sala czekająca ze złotym trójnogiem) i `heros_hall_<heros>` (8 posągów z brązu z atrybutami), `tools/blender/bo_heros_hall.py`, gra wybiera posąg według herosa mieszkającego w sali, ruiny, rozdz. 77; wariant atlantydzki do zrobienia |
| Piramidy | elementy ścian, szczytów, płytek w białym i czarnym marmurze na każdy poziom; świątynia, ołtarz, obserwatorium, muzeum; 1-3 fazy budowy; kolumny nieba zrobione 2026-12-10 (`monument_to_the_sky_small`, `_standard`, `_grand`, `tools/blender/bo_sky.py`, STYL-BUDOWLI rozdz. 80): tarasy z trzech kamieni jak w kaplicach (2, 2 i 3 według `levels`), na szczycie marmurowa kolumna z pierścieniami z orichalku niosąca kulę nieba, w średniej i wielkiej basen z czterema nurkującymi delfinami, w wielkiej sfera armilarna i cztery małe kolumny z kulami z orichalku; z bliska, z daleka i ruina; faza budowy z wbudowanych ładunków jak kaplice; grobowce schodkowe zrobione 2026-12-10 (`pyramid_modest`, `_standard`, `_great`, `_majestic`, `tools/blender/bo_pyramid.py`, STYL-BUDOWLI rozdz. 81): piramida z tarasów kaplic (2, 3, 4 i 5 według `levels`) z jednymi schodami na osi od południa, na szczycie grobowiec z marmurowych ciosów z drzwiami z orichalku, fryzem fal i schodkowym turkusowym dachem z płomieniem z orichalku; w wielkim i królewskim przedsionek dwóch kolumn; znicze z żarem (2, 4, 6) od średniego w górę; wysokość 5,6, 8,3, 11,6 i 17,4 m (królewski najwyższym pomnikiem Atlantydy); z bliska, z daleka i ruina; ołtarz i świątynia olimpijska zrobione 2026-12-10 (`altar_of_olympus`, `temple_of_olympus`, `tools/blender/bo_olympus.py`, STYL-BUDOWLI rozdz. 82-83): ołtarz na trzech niskich tarasach, długi ołtarz z wiecznym ogniem, dwunastu złoconych bogów, trójnogi i znicze (wys. 5,5 m); świątynia peripteros z 24 kolumnami Atlantydy, turkusowym dachem i złoconym tympanonem z piorunem i orłami, na dwóch wysokich tarasach, Nike na kolumnach (wys. 12,8 m); grobowiec wszystkich bogów zrobiony 2026-12-10 (`pyramid_of_the_pantheon`, rozdz. 84): dwa tarasy 22 × 18 m, szeroki grobowiec z przedsionkiem i 14 bogów jako kolosy sanktuariów w skali 1,8 m; wieża niebios i sala cudów zrobione 2026-12-10 (`observatory_kosmika`, `museum_atlantika`, `tools/blender/bo_wonders.py`, rozdz. 85-86): ośmioboczna wieża z zegarem słonecznym, stożkowym dachem i gwiazdą z orichalku (17,7 m); sala z portykiem i kopułą, przed nią muszla, globus nieba i amfory (11,9 m). Wszystkie pomniki Atlantydy mają model |

W oryginale zwykłe budynki nie mają faz budowy ani stanów uszkodzenia; zawalony budynek to ogólny gruz. **U nas (O-005, decyzja właściciela):**
- każdy budynek ma wizualną fazę budowy (rusztowanie, mury, dach), odtwarzaną bez wpływu na symulację;
- 3 stany uszkodzenia sterowane licznikiem ryzyka zawalenia, pożar w 2-3 fazach;
- własna ruina dla każdej kategorii budynku.

Konsekwencja dla produkcji: na każdy model budynku dochodzą warianty "budowa" (3 etapy, najlepiej generowane proceduralnie z modelu gotowego), "uszkodzenie" (3 stopnie, przez materiał i deformację) i "ruina".

## 2. Postacie

| Grupa | Liczba typów | Animacje (długość w klatkach oryginału) |
|---|---|---|
| Spacerujący standardowy | ok. 30 | chód 12, śmierć 8 |
| Spacerujący z pracą | ok. 20 | np. strażak: chód, noszenie wody, gaszenie 40; rzemieślnik: budowa 9; górnik: kopanie 10; ogrodnik: praca i zbiór przy oliwkach i winoroślach; zbieracz jeżowców: pływanie, zbiór 40 |
| Wozy i łodzie | | wóz z ładunkiem dla 16 towarów (2-3 poziomy załadunku), wóz z wołami (marmur, drewno, rzeźba, czarny marmur), łódź rybacka, statek handlowy, triera, fregata, okręty wroga; statek handlowy zrobiony 2026-12-03 (`trade_ship`, `tools/blender/bo_pier.py`, żagiel w pętli; `docs/STYL-BUDOWLI.md` rozdz. 53a) |
| Zwierzęta | 11 | dzik, koza, wilk, jeleń, owca (ostrzyżona i nie), koń, byk, bydło (3 umaszczenia), wół, konie wyścigowe (4 maści), ryby i jeżowce jako znaczniki |
| Jednostki gracza | 7 | rabble (rzut 12), hoplita, jeździec, łucznik na wieży; atlantydzkie: hoplita, łucznik, rydwan |
| Wrogowie | 11 nacji, ok. 30 jednostek | Grecy, Trojanie, Persowie, centaury, Amazonki, Egipcjanie, Majowie, Fenicjanie, Oceanidy, Atlantydzi; wojownicy Aresa |
| Bogowie | 14 | chód 13-31, walka 16-33, pojawienie/zniknięcie 16-40; 5 bogów z błogosławieństwem |
| Herosi | 8 | chód 15-32, walka 15-35, śmierć 20-31 |
| Potwory | 17 | chód, śmierć, 2 ataki; Kraken i Scylla wodne |

## 3. Teren

- Ląd suchy, zarośla, łąka kwietna, przejścia między nimi.
- Las (grecki i atlantydzki), las wycięty.
- Woda animowana (oryginał: 15 typów), plaża, bagno (płytkie i głębokie), lawa.
- Skały i złoża w 3 rozmiarach (1×1, 2×2, 3×3): kamień, miedź, srebro, orichalk.
- Kamieniołom marmuru i czarnego marmuru z pogłębianiem.
- Wzniesienia i klify (pojedyncze, podwójne, połówkowe).
- Drogi: zwykła, **ładna (zależna od atrakcyjności)**, przy plaży, aleja; mosty grecki i atlantydzki.
- Pęknięcia po trzęsieniu ziemi.
- Nakładki: atrakcyjność (10 stopni), podstawa budynku, kafel wybrany i nieprawidłowy.
- Znaczniki edytora: 13 punktów (wejście, wyjście, katastrofy, zwierzęta, potwory).

## 4. Efekty

Pożar budynku (3 warianty), ogień ofiarny, aura błogosławieństwa i klątwy, magia boga, chmura zarazy, fala pływowa, wypływ lawy (10 animacji), pył przy zawaleniu i osuwisku, wybuch orichalku, pociski: kamień, włócznia, strzała (oryginał: 32 kierunki), pociski bogów (6 kolorów), ogień atlantydzki.

## 5. Interfejs

- Panele i ramki, przyciski 12 kategorii budowy (populacja, rolnictwo, przemysł, dystrybucja, higiena i bezpieczeństwo, administracja, kultura, nauka, mitologia, wojsko, estetyka, przegląd), ok. 45 podprzycisków.
- 19 ikon alertów, 23 ikony towarów + drachma, 14 ikon zadań bogów, ikony rozkazów magazynów, panel wojska (taktyki, rozkazy).
- Mapa świata: tła, znaczniki miast dla 10 nacji, kolonie, ruiny, strzałki dalekich miast, znaczniki armii i herosów, flagi, ikony siły i buntu.
- Portrety: doradcy i postacie (oryginał ok. 166), bogowie (32).
- Ekrany: ładowanie, menu, wybór gry, wprowadzenie do misji, zwycięstwo, porażka, ilustracje kampanii.
- Czcionka: własna, w stylu greckim, z pełnym zestawem polskich znaków.

Projekt UI robimy pod dotyk (`docs/06-MOBILE-UX.md`); lista mówi, **jakie informacje** muszą mieć swoje grafiki.

## 6. Audio

| Kategoria | Oryginał | Nasz plan |
|---|---|---|
| Muzyka | 12 utworów miejskich, 6 bitewnych, menu, 3 dżingle | muzyka adaptacyjna z warstwami (`08-OPRAWA.md`) |
| Narracja kampanii | per epizod | własne teksty, lektor PL i EN |
| Ambient | ok. 240 plików w 2 warstwach, ok. 60 kategorii (budynki, zwierzęta, teren, katastrofy) | dźwięk z pozycji budynku, natężenie z zoomu |
| Głosy spacerujących | ok. 45 typów, 7 komentarzy o stanie miasta + kwestia bezczynności + kwestie zdarzeń; ok. 400 plików | ta sama struktura kwestii; teksty piszemy sami |
| Bogowie | ok. 25 plików na boga (zazdrość, zaloty, inwazja, potwór, zadanie, pomoc, pojawienie, klątwa, sanktyfikacja, ataki) | |
| Herosi | ok. 13 na herosa | |
| Potwory | ok. 7 na potwora | |
| Walka i UI | ok. 60 | |

## Kolejność produkcji (propozycja)

1. Zestaw testowy do prototypu tłumu (E4): 1 postać standardowa z chodem i śmiercią, 5 budynków różnej wielkości, kafle terenu.
2. Vertical slice (faza 2): łańcuch żywności, domy 7 poziomów, Agora, fontanna, 1 sanktuarium, 1 bóg, 1 heros, 1 potwór, podstawowe UI.
3. Reszta greckiej treści, potem atlantydzka.
