# Styl budowli miasta: przewodnik

Jedno miejsce dla każdego, kto buduje nowy model budynku (sesja albo agent). Reguła: R-018 (`10-REGULY.md`). Historia uwag właściciela i stan wdrożeń: `ASSETY.md`. Wzorzec w kodzie: domy w `tools/blender/models.py`, detal w `bo_detail.py`, historie w `bo_story.py`, kontrole w `bo_asset.py` (`check_props`).

Grafikę gry referencyjnej wolno oglądać i analizować (zrzuty od właściciela, dane sprite'ów z eZeus), wnioski zapisujemy tu słowami i liczbami; pliki graficzne oryginału nie trafiają do repo, kształtów nie odrysowujemy (R-002, R-017). Kształty, detale i nazwy są nasze.

## 1. Klimat w liczbach

| Cecha | Wartość | Gdzie w kodzie |
|---|---|---|
| Skala | 1 kafelek = 2 m (`M = 0.5`); dom 2 x 2 kafelki = działka 4 x 4 m | `bo_asset.py` |
| Paleta | 77 kolorów w 128 miejscach (`PALETTE_SIZE` 128 w `bo_asset.py` i shaderze, zgodność pilnuje `check_models.py`), ciepłe i nasycone (popołudnie lata): tynk, kamień, terakota, drewno, trawa, 3 kolory kwiatów, pranie, turkus okiennic | `PALETTE` w `bo_asset.py` = `building.gdshader` (pilnuje `check_models.py`) |
| Światło | miękkie przejście w cień (smoothstep od -0,05 do 0,35), cień chłodny niebieskawy, strona słoneczna ciepła, cienka ciepła poświata krawędzi, plamy koloru jak od pędzla | `light()` w `building.gdshader` |
| Dachy dwuspadowe | 1,4 raza wyższe od rzutu, połać ugięta o 7,5% swojej długości, kalenica ugięta o 8 cm w środku | `ROOF_STEEP`, `tiled_roof(curve, sag)` |
| Okap | dachy dwuspadowe co najmniej 34 cm (`EAVE`), przycięty do brzegu działki | `tiled_roof` |
| Przybudówki | dach jednospadowy od wyższej ściany, bez wchodzenia w ściany innych części | `shed_roof` |
| Ręczna nieregularność | przechył do 1,2 cm na metr, pęcznienie ścian 2-3,5%, falujący dach do 3,6 cm; jedno gładkie pole dla całego modelu z rekwizytami; widok z daleka tylko przechył | `Builder._wonk` |
| Odstęp od ściany | rekwizyt co najmniej 3,5 cm od lica muru (tynk wystaje 3 cm) | bryła `wall` w `brick_wall` |
| Budżet trójkątów | z bliska do 120 000, z daleka do 5 000 (właściciel 2026-11-28, wcześniej 3 000) | `check_models.py` |
| Miasto | historia z id budynku, obrót o ćwierć obrotu drzwiami do najbliższej drogi (do 4 kafelków), skala 0,92-1,00 | `boot.gd`: `house_story`, `door_turns`, `house_scale` |

## 2. Elementy stylu (R-018)

1. Realizm budowany: cegła po cegle, dachówka po dachówce (wklęsła pod spodem, wypukła na styku), drewno ułożone fizycznie (każda kłoda leży na dwóch pod nią), naczynia jako gładkie bryły obrotowe.
2. Ghibli: ciepło, miękki cień, zieleń wszędzie, gdzie jest wolny grunt, kwiaty w skrzynkach i donicach, pranie, lekko krzywe bryły, łukowe strome dachy.
3. Przerysowana greckość: akroteria i antefiksy o rozmiar większe, meandry, fryzy, terakotowe kominy z daszkiem, wieńce laurowe nad drzwiami, czarnofigurowe pasy na naczyniach, kolumny z entazą.
4. Życie przy budynku: dobra, których budynek potrzebuje, widoczne według zapasu (maska `goods`); narzędzia i wytwory tego, kto w nim pracuje.
5. Historia: 2-3 warianty każdego budynku, każdy z jednym dużym elementem od frontu, czytelnym z kamery gry (markiza, pergola, farbowana wełna); wariant trwa przez awanse i zapisy.

### Kolor dachu według funkcji (przyjęte 2026-11-28)

Z daleka budynek rozpoznaje się po kolorze dachu (wniosek z analizy referencji, rozdział 7). Kolor podaje `tiles` w `tiled_roof` i `shed_roof` (część palety):

| Kategoria | Dach | Część palety |
|---|---|---|
| Domy zwykłe i elity | terakota | `roof_tile` (0,82; 0,40; 0,26) |
| Budynki publiczne, administracja, kultura, nauka | łupkowy błękit | `roof_slate` (0,40; 0,52; 0,68) |
| Sanktuaria i świątynie | złota dachówka | `roof_gold` (0,90; 0,70; 0,30) |
| Warsztaty i produkcja | brąz | `roof_brown` (0,58; 0,36; 0,22) |
| Magazyny, spichlerze, punkt handlowy, przystań | zielona patyna miedzi | `roof_patina` (0,26; 0,50; 0,46) |
| Gospodarstwa (rolnictwo i hodowla) | strzecha; zamożny gospodarz terakota (właściciel 2026-11-29) | `thatch`, `roof_tile` |
| Handel (stoiska, agora) | terakota i markiza w kolorze towaru | `roof_tile` + kolor towaru |
| Wojsko (mury, wieże, bramy) | szary kamień | `stone` |
| Ozdoby | bez dachu | |

**Ściany:** domy elity i budynki publiczne z niebiesko-szarego kamienia (`stone_cool` (0,68; 0,71; 0,80)), domy ludu w ciepłym tynku i cegle; chłodne ściany przy ciepłej ziemi dają kontrast (rozdział 8, punkt 2).

**Posadzki:** place, aleje i platformy sanktuariów z jasnego kamienia z barwnymi płytami w powtarzalnym wzorze naszego projektu (meander, rozety, romby) w kolorach palety: fiolet `porphyry`, róż `rose_stone`, turkus `teal_stone`, zieleń `green_stone` (dopisane przy pierwszym placu, agorze, 2026-11-29, rozdz. 18).

**Gęstość ozdób według zamożności:** dzielnice ludu i gospodarstwa proste (trawa, pranie, dobra), centrum i dzielnice elity gęste (kolumnady wzdłuż ulic, posągi, fontanny, sadzawki, ogrody ze strzyżonych żywopłotów, cyprysy). Model budynku niesie ozdoby swojej klasy; ozdoby miasta (budynki estetyczne) dokładają gęstości tam, gdzie gracz je stawia.

Te same grupy i kolory koloruje minimapa miasta, gdy powstanie (decyzja właściciela 2026-11-28): gracz rozpoznaje budynek po kolorze na mapie i w mieście.

## 3. Budowa nowego budynku krok po kroku

Ta lista obowiązuje przy budowie nowego budynku i przy sprawdzaniu istniejącego (CLAUDE.md, „Start sesji”): przechodzimy ją punkt po punkcie razem z rozdziałem kategorii budynku, a wynik (spełnia, poprawione, wyjątek z uzasadnieniem) trafia do raportu.

0. Przeczytaj rozdział kategorii (np. 14 magazyny, 16 fontanna) i rozdział 2: rozmiar, wzorzec z referencji, historie, kolor dachu, **zdobienia i życie przy budynku** dla tej kategorii.
1. Rozmiar z `data/building_stats.json`; model mieści się w obrysie i nie schodzi pod ziemię (pilnuje `check_models.py`).
2. Cokół pod każdą ścianą (`footing`), także pod przybudówką; każda część bryły w swojej grupie (`group`).
3. Ściany przez `_room` lub `brick_wall` z otworami; wysokość otworu nad cokołem. Okno w bocznej ścianie (zachodniej, wschodniej) stoi na jej środku, kilka okien symetrycznie względem środka; zapis `("w", "mid", ...)`; eksport przerywa się przy oknie poza środkiem (`side_windows_off_centre`, audyt `SIDEWIN`; właściciel 2026-11-30: „przesuń boczne okno tłoczni na środek ściany, dodaj to jako warunek dla bocznych okien”). Ściana boczna z drzwiami jest wyłączona.
4. Dach przez `tiled_roof` (zwraca wysokość kalenicy dla komina i ozdób), przybudówki `shed_roof`, strzecha `thatch_roof` (od 2026-11-30 kryta warstwami: 5 pasów słomy od okapu w górę, w każdym źdźbła co 3 cm wzdłuż spadku, kłosem pod pas wyżej, ściętym końcem u stopy pasu, na wszystkich czterech połaciach; właściciel: „popraw słomowość słomianych dachów”; w ruinie 4 z 10 źdźbeł odlatuje, źdźbła nie są cięte przy rwaniu, `bo_collapse.py`). Nic nie stawiamy na dachu na sztywnej wysokości.
5. Każda pozioma płyta, na której coś stoi (podłoga portyku, balkon, architraw), rejestrowana jako bryła (`b.solid`), żeby kontrola podparcia ją widziała.
6. Dobra i rekwizyty przez funkcje `bo_detail.py`; każdy rejestruje swoje pudełko (`b.prop`).
6a. Każdy element ma kolizję (jak ją dodać: rozdz. 20) (właściciel 2026-11-29: „sprawdź czy budynki mają wszystkie kolizje”): każdy spójny kawałek siatki dotyka pudełka rekwizytu, bryły albo objętości dachu; eksport przerywa się z listą części bez kolizji (`Builder.uncovered`, `BO_AUDIT=2` pokazuje, gdzie leżą). Dach to punkty na połaciach (`roof_points`, też strzecha i komin): nie przebija go ściana innej części ani rekwizyt. Bryłę wokół rzeźby albo czaszy daje `b.solid_since` (pudełko z jej własnych wierzchołków). Poza kontrolą: rusztowanie, towar i dobra (pokazuje je stan gry), części pętli pracy (punkt 6b), woda.
6b. Części ruchome pętli pracy (rozdz. 15) nie przechodzą przez nic, co stoi: co 1/8 s każda grupa w położeniu z pętli wobec pudełek rekwizytów i brył (`bo_loop.check`, przy eksporcie); `b.loop_allow` nazywa własne podparcie (słup żurawia, studnia, belka z bloczkiem).
7. Wolny grunt jako sloty (`S.slot`), zestaw historii przez `S.dress`; duży element od frontu ręcznie, w miejscu czytelnym z kamery.
8. Zieleń na końcu (`grass` szuka wolnego gruntu promieniami).
9. Widok z daleka (`b.detail` False) z tym samym podparciem i tymi samymi rekwizytami w prostszej formie.
10. Eksport: `blender -b --factory-startup --python tools/blender/models.py -- game/models <model>`; przerywa się przy każdym naruszeniu z nazwą elementu.
11. Kontrola: `python3 tools/checks/check_models.py .`, `python3 tools/checks/check_lod_fit.py .` (widok z daleka pasuje do widoku z bliska: obrys z góry i z obu stron kamery, najwyżej 0,45 m² różnicy na widok; `SAVE=<katalog>` zapisuje mapy różnic) i `blender -b --factory-startup --python tools/blender/test_checks.py`.
12. Materiały (R-019, rozdział 12): każda część ma materiał z `tools/blender/bo_materials.py` z grubością, gęstością, klasą i kształtem; `Builder` sam buduje deski, cegły i płyty do grubości materiału, dachówki biorą ją z tabeli. Nowy kolor palety dostaje wpis w tabeli, inaczej `check_models.py` się zatrzymuje; nowy materiał dostaje też wiersz w spisie materiałów (rozdz. 12), kroki w rozdz. 20.
12a. Materiał według rzeczy, nie koloru (rozdz. 12 pkt 8a, B-036): każdy nowy element dostaje materiał tego, czym jest; gdy w tabeli nie ma materiału w potrzebnym kolorze, dopisujemy wiersz (paleta mieści 128). Kontrole eksportu pilnują tego same (rozdz. 20, „Materiał według rzeczy”): powłoka musi na czymś leżeć, materiał rzeczy (roślina, żywność, tkanina, wełna, skóra, słoma, trzcina, ciecze, ziarno, sól, żar, ziemia, gąbka) tylko tam, gdzie się tę rzecz robi, cienki detal nie jest z drewna, a funkcje malujące przyjmują tylko farbę. W raporcie: zmiana wiersza budynku w spisie z rozdz. 27 (`check_models.py --write-materials`) z jednym zdaniem, do czego jest każdy nowy materiał.
13. Stany i kolejność budowy (rozdział 13): element dostaje fazę budowy według kolejności z placu budowy; rekwizyty i wykończenie przez funkcje z dekoratorem `finishing` (nowa funkcja rekwizytu też go dostaje). Budynek dostaje ruinę z `bo_collapse.py` przy eksporcie (dziś automatycznie domy: `common_housing_N` i szałasy według historii; inne budynki dopisujemy w `models.py` przy ich pierwszym pełnym modelu).
13a. Zdobienia i życie przy budynku według rozdziału 2 i rozdziału kategorii (meander, antefiksy, akroteria, bluszcz, donice, dzbany): każde wymienione tam jest w modelu albo zapisane jako wyjątek.
13b. Wejścia od strony kamery (kamera patrzy z południowego wschodu) wolne: przed drzwiami, na południe i wschód od nich, nie stoi rekwizyt, który je zasłania.
14. Przegląd oczami: zrzuty z czterech stron, z góry i od dołu (okap, szczyt), w przeglądarce domów i w grze po `godot --headless --path game --import` (bez importu gra pokazuje stare modele).

## 4. Błędy, które już się zdarzyły (i ich kontrola)

| Objaw | Przyczyna | Zabezpieczenie |
|---|---|---|
| Rekwizyt w ścianie, w innym rekwizycie, poza działką | ręczne współrzędne | `check_props` (kolizje) |
| Dach przybudówki przebija ścianę | dach z wysokości ściany niższej części | `check_props` (punkty dachu względem ścian innych grup), `shed_roof` |
| Skrzydło wisi 30 cm nad ziemią | brak cokołu | `check_props` (podparcie brył), `test_checks.py` |
| Skrzynka z kwiatami odstaje od ściany, drąg nie sięga słupka | odstęp większy niż tynk | `check_props` (rekwizyt musi dotykać czegoś, co stoi) |
| Dziura w szczycie | wklęsły wielokąt pod łukowym dachem nie wyświetla się | szczyt z wachlarza trójkątów (`tiled_roof`) |
| Szczelina między szczytem a dachem (poziomy 3-7, spichlerze; z jednej lub obu stron) | szczyt kończył się 15 cm pod linią połaci, proste rzędy podkładu (cięciwy łuku) i proste trójkąty `_gables` w widoku z daleka zostawiały prześwit pod wygiętym dachem | szczyt wymurowany po łuku połaci (`walled_gables` w `tiled_roof`): z bliska 21 punktów, 11 cm pod linią połaci (nad podkładem, pod korytami dachówek), z daleka 4 punkty, 2 cm w płyty; zrzuty szczytów z przodu i z tyłu w obu widokach |
| Okna boczne piętra poziomu 5 przy narożu | okno ustawione na 0,5 m ściany, która między narożami ma 0,74 m | okno liczone od środka ściany: (głębokość − 2 × grubość − szerokość okna) / 2, w obu widokach |
| Cegły przebijają tynk po wygięciu | płaski tynk bez wierzchołków nie gnie się z cegłami | zagęszczenie długich krawędzi przed `_wonk` |
| Prześwit pod dachówkami | otwarte końce koryt na okapie i pod kalenicą | pas zaprawy w pierwszym i ostatnim rzędzie |
| Deska wystaje ponad dachówki | prosta obróbka na wygiętej połaci | obróbka w odcinkach po łuku |
| "Drewniany" dach | podkład wyżej niż dno dachówek | podkład 14 cm pod połacią, w kolorze terakoty |
| Białe plamy na dachach z daleka | białe podstawy kominów i obróbki | kolor zaprawy |
| Element w powietrzu pod balkonem | haki zamiast zastrzałów | zastrzał z kamiennego wspornika w ścianie |
| Gra pokazuje stare modele | brak importu | `godot --headless --path game --import` po eksporcie |
| Widok z daleka gubi okap strzechy (pas 10-13 cm wokół dachu) | prosta bryła bez źdźbeł okapu | bryła z daleka szersza o zasięg źdźbeł; `check_lod_fit.py` |
| Dach z dachówki z daleka płaski i prosty, „skacze” przy zmianie widoku | płyta zamiast łuku i okapu | płyty na tym samym łuku, z okapem, grube jak dachówki (13 cm); `check_lod_fit.py` |
| Rekwizyty historii z daleka w innym miejscu niż z bliska | rozmieszczenie losowane wspólnym generatorem, który widoki zużywają różnie | własny generator rozmieszczenia i każdego rekwizytu z nazwy modelu (`bo_story.dress`) |
| Z daleka brak słupów namiotu, paleniska, obręczy otworu dymnego, run, okiennic, blanków | detal pominięty w widoku z daleka | te elementy w prostszej formie także z daleka |
| Ruina z cienkich "wafelków" | dom cięty siatką kostek przez warstwy tynku | podział według elementów i wiązań materiału (rozdz. 12, 13) |
| Gruz piętrzy się na kilka metrów | do mapy wysokości trafiało pudełko kawałka, a nie jego kształt | wierzchołki leżącego kawałka i zagęszczenie `PACK`; `BO_RUIN_DEBUG=1` (`HM1`) |
| Kawałki skaczą w górę | podnoszenie na wierzch stosu, skokowe kładzenie na płask, rozsuwanie przez wielu sąsiadów naraz | zatrzymanie z boku stosu, unoszenie najwyżej 8 mm na krok, płynne przewracanie, odpychanie ograniczone; `JUMP` w `BO_RUIN_DEBUG=1` |
| Gruz rozpryskuje się poza dom | rozsuwanie w tłoku na boki, toczenie po uderzeniu | rozsuwanie głównie w pionie, małe odbicia i toczenie; `SPREAD` w `BO_RUIN_DEBUG=1` |
| Kolce gruzu daleko poza działkę | `bmesh.ops.solidify` na zdegenerowanych ścianach | własne wytłoczenie wzdłuż najcieńszej osi, w obrębie działki; `check_models.py` (obrys ruiny) |
| Żerdzie szałasu stoją po upadku | żerdź wbita w ziemię uznana za przysypaną | „przysypany” tylko, gdy środek kawałka jest pod gruzem |
| Płótno przelatuje pod żerdziami | płótno ruszało razem z żerdziami | płótno rusza 0,35 s po swojej ramie |
| Cegły tracą spoiny po pogrubieniu | cegła mniejsza o spoinę uznana za za cienką | płyty muru pogrubiane dopiero poniżej 75 % grubości materiału |
| Magazyn bez meandra, palmet i donicy, które przewodnik podaje dla budynków magazynowych (2026-11-29) | przewodnik czytany przy budowie, ale rozdział kategorii (14) nie przy sprawdzaniu | lista z rozdz. 3 punkt 0 i 13a przy budowie i sprawdzaniu; `CLAUDE.md` |
| Waga magazynu drewnianego zasłaniała drzwi kantoru (2026-11-29) | rekwizyt historii postawiony na osi drzwi od strony kamery | rozdz. 3 punkt 13b; waga przy płocie, dzban i donica na zachód od drzwi |
| Czarne plamy w pyle | materiał cząstek z teksturą gradientu w rendererze Mobile | własny shader `dust.gdshader` bez tekstury |
| Lico murku przy granicy działki migotało (2026-11-29, B-033) | ręczne wybrzuszenie (`_wonk`) przycinało wierzchołki do krawędzi działki: cegła i zaprawa na jednej płaszczyźnie | przesunięcie wygasa przy krawędzi; test w `test_checks.py` |
| Szpara nad nadprożem drzwi strażnicy i nad okienkiem (2026-11-29, B-035) | warstwa bloków przecięta otworem wycinana na całą wysokość, nadproże 12 cm zasłaniało tylko jej dół | `brick_wall` dokłada krótszy blok nad nadprożem i pod parapetem (`course_fillers`); test w `test_checks.py` |
| Kosze ryb i łódź łowiska srebrnoniebieskie, chude mięso na wózkach w kolorze towaru (2026-11-29) | element przegrody z kodem 99 („dowolny towar”) shader przemalowuje na kolor towaru | element przegrody ma kod swojego towaru (`GD.code`), rozdz. 25 punkt 11 |
| Kadłub łodzi niewidoczny w grze, widoczny w Blenderze (2026-11-29) | ścianki zbudowane ręcznie z odwróconą orientacją; Godot rysuje tylko przód | `bmesh.ops.recalc_face_normals` po budowie kadłuba |
| Szczelina przy drzwiach biura utrzymania; okna domów 4-6 i drzwi strychowe spichlerza w narożniku (2026-11-29, B-034) | położenie otworu liczone od zewnętrznego narożnika, bez grubości ściany bocznej | eksport odrzuca otwór w narożniku (`bo_detail.openings_in_corners`); otwór od `grubość` do `szerokość - grubość` |
| Wiadro żurawia studziennego przechodziło przez stóg siana (2026-11-29) | części ruchome pętli bez kontroli kolizji | rozdz. 3 punkt 6b (`bo_loop.check`); żuraw obraca się przez wschód |
| Elementy bez kolizji: dachy, komin, płoty, koła wozu, boczne poręcze balkonu, kwiaty, cokół i rzeźby fontann, obserwatorium; słupki pergoli i markizy przebijały okapy skrzydeł domu poziomu 5, skrzynia żurawia wjeżdżała w ścianę kantoru (2026-11-29, B-032) | kontrola widziała tylko zarejestrowane pudełka | rozdz. 3 punkt 6a (`Builder.uncovered`, rekwizyty a dach) |

## 5. Historie budynków (przyjęte 2026-11-28 jako punkt wyjścia)

Tabela jest punktem wyjścia: przy pierwszym pełnym modelu kategorii jej warianty doprecyzowujemy (rekwizyty, akcenty, element od frontu) i wpisujemy tutaj, jak przy domach zwykłych w `ASSETY.md`.

Zasada: wariant opowiada, kto w budynku mieszka albo pracuje. Zmienia akcenty kolorów, rekwizyty, czasem układ (odbicie lustrzane) i ma jeden duży element od frontu. Mechanika bez zmian; wybór w oprawie z id budynku.

| Kategoria | Warianty (2-3) | Duży element od frontu |
|---|---|---|
| Domy zwykłe (przyjęte) | pasterze, garncarze, ogrodnicy i pszczelarze | wełna, markiza z garnkami, winorośl |
| Domy elity | rodzina atlety, kupiec morski, kapłańska rodzina | mała palestra z dyskami; żagiel jako markiza i amfory transportowe; ołtarzyk i herma przy bramie |
| Łowisko (przyjęte 2026-11-29, `fishery_<historia>`, rozdz. 25) | wędzarnia, ołtarzyk Posejdona, solarnia | ruszt z rybami nad żarem; ołtarz z trójzębem; kadzie z solonymi rybami i amfory sosu |
| Nabrzeże jeżowców (przyjęte 2026-11-29, `urchin_quay_<historia>`, rozdz. 26) | ołtarzyk Posejdona, skorupy, gąbki | ołtarz z trójzębem; kopiec skorup i amfory ikry; gąbki na sznurze |
| Chata sadowników pomarańczy (przyjęte 2026-11-30, `orange_tenders_lodge_<historia>`, rozdz. 28) | ołtarzyk Hery, szkółka, wózek | ołtarz z misą pomarańczy i drzewko w donicy; ława z sadzonkami; wózek ze skrzyniami |
| Chata ogrodników (przyjęte 2026-11-30, `growers_lodge_<historia>`, rozdz. 29) | ołtarzyk Ateny, ołtarzyk Dionizosa, przycinanie | ołtarz z brązową sową i wieńcem oliwnym; ołtarz z kantarosem, kiśćmi i tyrsem; wieszak z sierpami, wiązki pędów, polana |
| Tłocznia oliwy (przyjęte 2026-11-30, `olive_press_<historia>`, rozdz. 30) | kadzie, pitosy, wytłoki | trzy kamienne kadzie z oliwą i chochlą; dwa pitosy z czerpakiem; kopiec wytłoków, placki, pusty worek prasy |
| Winiarnia (przyjęte 2026-11-30, `winery_<historia>`, rozdz. 31) | dolia, rodzynki, ołtarzyk Dionizosa | cztery dzbany zakopane po bark z pokrywami i czerpak; kiście suszące się na trzcinowej macie na kozłach; ołtarz z kantarosem, kiścią i bluszczem, dzban wina |
| Zgrzeblarnia (przyjęte 2026-11-30, `carding_shed_<historia>`, rozdz. 32) | farbiarnia, krosno, ołtarzyk Ateny | dwie kadzie barwnika i motki farbowanej wełny na drągu; krosno pionowe z ciężarkami i zaczętą tkaniną; ołtarz z brązową sową |
| Mleczarnia (przyjęte 2026-11-30, `dairy_<historia>`, rozdz. 33) | twaróg, ołtarzyk Pana, koźlęta | trzy płócienne worki z twarogiem na drągu nad cebrem serwatki; ołtarz z fletnią, miską mleka i gałęzią sosny; niska zagroda z plecionek z dwojgiem koźląt przy korycie z sianem |
| Zagroda bydła (przyjęte 2026-11-30, `corral_<historia>`, rozdz. 34) | ołtarzyk Hery, cielę, jarzmo | ołtarz z glinianą krówką, misą i granatami u stóp; krowa płowa z cielęciem przy boku; radło z żelaznym lemieszem i jarzmo na dwóch kamieniach, zwój liny |
| Chata łowiecka dodatku (przyjęte 2026-11-29, `hunting_lodge_<historia>`, rozdz. 24 punkt 11) | trofea, psiarnia, skóry | tablica z głowami jeleni z porożem; buda, miska i smycze; skóra w ramie i kadź |
| Chata myśliwych (przyjęte 2026-11-29, `boar_hunters_lodge_<historia>`, rozdz. 24) | trofea, psiarnia, skóry | tablica z głowami dzików i oszczepami, sieć; buda, miska i smycze; skóra w ramie i kadź garbarska |
| Lecznica (przyjęte 2026-11-29, `infirmary_<historia>`, rozdz. 23) | zielarski, kąpielowy, wotywny | grządki ziół i stojak z pękami; kamienna wanna ze stopniem i ręczniki na sznurze; półki z wotami, marmurowa stela, stół ofiarny i kadzielnica |
| Strażnica (przyjęte 2026-11-29, `watchpost_<historia>`, rozdz. 22) | zbrojny, ognisko straży, dyby | stojak z włóczniami i tarcze z brązu; żelazny kosz z żarem i sąg; dyby na pomoście i bielona tablica ogłoszeń |
| Biuro utrzymania (przyjęte 2026-11-29, `maintenance_office_<historia>`, rozdz. 21) | strażacki, budowlany, warsztatowy | stojak ze skórzanymi wiadrami i dzban wody; belki, drabina i koryto z wapnem; stół ciesielski i beczka z narzędziami |
| Gospodarstwa (przyjęte 2026-11-29, `<rodzaj>_farm_<historia>`, rozdz. 19) i sady | stara zagroda, młode gospodarstwo, zamożny gospodarz | stóg i żuraw studni przy pracy (pętla, rozdz. 15); nowy płot i sadzonki; wóz, bogata brama, dach z dachówki i ceglany murek |
| Warsztaty i wydobycie | warsztat rodzinny, cech z uczniami, stary mistrz | wytwór rzemiosła na pokaz (stos desek, bloki kamienia, rząd amfor wina), szyld cechu, zarośnięta pracownia z kotem |
| Spichlerze (przyjęte 2026-11-28, `granary_<historia>`) | drewniany (hala z desek na cokole), kamienny (hala z ciosów), z żurawiem (drzwi na strych) | rampa z desek i stos worków przy zachodniej bramie; wyższy mur dziedzińca z blankami; żuraw w przejściu podciągający sieć worków pod drzwi strychu |
| Magazyny (przyjęte 2026-11-29, `storehouse_<historia>`, rozdz. 14) | drewniany, kamienny, z żurawiem | przegrody w płotach z desek i belka wagi przy kantorze; krawężniki z ciosów i stela z miarami; żuraw na murze kantoru podnoszący skrzynię |
| Blokada drogi (przyjęte 2026-11-29, `roadblock_<historia>`, rozdz. 17) | szlaban, kozły | belka w ochrowe pasy z kamieniem przeciwwagi; czerwona chusta na kozłach |
| Handel (stoiska przyjęte 2026-11-29, `<rodzaj>_<historia>`, rozdz. 18) | stragan rodzinny, kupiec z daleka, stragan świąteczny | markiza w paski w kolorze towaru z donicą; dywany z tyłu i proporzec; girlandy i wstęgi |
| Administracja, kultura, nauka | fundator, miasto, mecenas | posąg i tablica fundatora; godło miasta na fryzie; malowany fronton |
| Sanktuaria | archaiczne, klasyczne, ludowe | drewniane kolumny w jaskrawej polichromii; marmur; wota, girlandy i ofiary |
| Mury i wieże | nowe, połatane, porośnięte | czyste blanki; łaty z innego kamienia; bluszcz |
| Fontanny (przyjęte 2026-11-28, rozdz. 16) | misy, delfin, amfora | filar z przechylonymi misami; delfin z brązu nad czaszą; terakotowa amfora lejąca wodę |
| Ozdoby | według pory roku | kwiaty, liście, owoce |

Kategorie i zasada wariantów obowiązują też kulturę atlantydzką (rozdział 6).

Schronienia najniższego poziomu (szałasy, namioty, także przyszłe obozowiska; decyzja właściciela 2026-11-28): mniejsze niż działka (obrys z okapem 26-37 %, najwyżej 50-60 % działki), różnej wielkości i kształtu (kopuła z tyczek, wiata, namiot z kalenicą), przesunięte na działce, bez równych rzędów i wojskowego wrażenia; reszta działki na rekwizyty historii i zieleń; bez rusztowania przy budowie.

## 6. Wygląd Atlantydy (przyjęty 2026-11-28)

Te same zasady R-018 (budowa element po elemencie, miękkie światło, łukowe dachy, ręczna nieregularność, życie przy budynku, bez dziur, historie), inny materiał i ornament:
- **Orichalk:** czerwonawozłoty metal na okuciach, zwieńczeniach, krawędziach dachów, drzwiach i posągach; połyskuje (niska szorstkość w shaderze), na wyższych poziomach więcej.
- **Błękit morza:** tynki i dachówki w odcieniach turkusu, błękitu i bieli; woda blisko budynków (kanały, baseny, fontanny).
- **Muszle i koralowce:** zamiast palmet i meandrów ornament z muszli, koralowców, fal i spiral; antefiksy w kształcie muszli, ogrody z muszli.
- **Kształty:** łagodniejsze, bardziej zaokrąglone niż greckie (kopuły, łuki, okrągłe okna), dachy łukowe tak samo strome.
- **Paleta:** nowe kolory (orichalk, turkus, koral, perłowa biel) dopisujemy do `PALETTE` przy pierwszym modelu atlantydzkim, w obu miejscach naraz (pilnuje `check_models.py`); miejsc jest 128.
- Nazwy, kształty i detale nasze; z gry referencyjnej tylko kategorie i liczby (R-002, R-017).

## 7. Analiza referencji: eZeus (2026-11-28)

eZeus (S-008) nie zawiera obrazów: wczytuje grafikę z zainstalowanej gry. Zawiera za to rozmiary każdej klatki sprite'ów (`spriteData/*30.h`, skala natywna: kafelek 58 x 30 px) i to, jak budynek je składa (`textures/ebuildingtextures*.cpp`, `buildings/*.cpp`). Z tego wnioski liczbowe; postać ma ok. 30-35 px wysokości (tragarz 28, kapłan 34, uzdrowiciel 37, mediana klatek), 1 m w pionie to ok. 17,8 px.

**Wysokość ponad rzutem (najwyższa klatka budynku, px; w nawiasie w wysokościach postaci):**

| Grupa | Budynki |
|---|---|
| Niskie tło miasta | mennica 13 (0,4), szpital 17 (0,5), warsztat rękodzielników 23 (0,7), kamieniarz 25 (0,8), mleczarnia 25 (0,8), gimnazjon 27 (0,8), urząd podatkowy 28 (0,8), odlewnia i tłocznia oliwy po 28-29 (0,9), winiarnia 34 (1,0), fontanna 34 (1,0) |
| Średnie | agora 41 (1,2), tartak 42 (1,3), posterunek 48 (1,4), obserwatorium 49 (1,5), college 54 (1,6), teatr 55 (1,6), spichlerz 60 (1,8), zbrojownia 64 (1,9) |
| Domy | dom ludu najwyższy poziom 68 (2,0), dom elity 89 (2,7) |
| Znaki orientacyjne | szkoła dramatyczna 90 (2,7), biblioteka 92 (2,8), uniwersytet 107 (3,2), pałac 110 (3,3), warsztat wynalazców 117 (3,5), muzeum 171 (5,2) |

**Dom ludu poziom po poziomie** (wysokość ponad rzutem 2 x 2, px; dwa warianty na poziom): poziom 1: 0 i 0, poziom 2: 0 i 0, poziom 3: 2 i 3, poziom 4: 8 i 5, poziom 5: 16 i 12, poziom 6: 31 i 36, poziom 7: 68 i 65. Uwaga: niski budynek mieści się w wysokości rombu rzutu (60 px), więc dla poziomów 1-4 liczba zaniża jego wysokość; pewne jest, że do poziomu 5 dom jest niski i przysadzisty, a w górę rośnie dopiero na poziomach 6-7. Domy atlantydzkie mają te same wysokości (`poseidonCommonHouse`). Dom elity: 60-91 px na każdym etapie.

**Drzewa, ozdoby, posągi** (wysokość całej klatki, px): drzewo oliwne 36-62 i drzewa dodatku 30-66 na jednym kafelku (1-2 postaci, czyli mniej więcej dom poziomu 5-6), winorośl 47-48, kolumny ozdobne 19-62, park 30-90, altana 84, ogród kwiatowy 60 (płaski), proporce 21-52, pomnik pamiątkowy 148-155 na 3 x 3, **posąg boga 219-257 na 2 x 2 (7-8 postaci: najwyższy obiekt w mieście poza muzeum)**.

**Kolory według funkcji na minimapie eZeus** (`widgets/eminimap.cpp`, kolory mapy, nie farby budynków; pokazują, jak oryginał grupuje funkcje): domy ludu ceglasta czerwień (164, 65, 49); domy elity i świątynie pomarańczowa czerwień (238, 65, 16); magazyny, spichlerze, punkt handlowy i przystań jasny błękit (115, 186, 247); kultura i sport (podium, college, stadion, gimnazjon) morska zieleń (33, 129, 115); rolnictwo i hodowla oliwkowy brąz (123, 113, 49); pałac złoto (230, 162, 0); drogi jasna szarość (225, 225, 225); pozostałe czarne. Teren: sucha ziemia od piaskowej (214, 170, 99) do zielonkawej z zaroślami (95, 170, 99), plaża (238, 202, 164), żyzna (155, 110, 110), las (90, 129, 41), woda (25, 105, 115), miedź (206, 105, 8), marmur i srebro (125, 235, 255), czarny marmur (45, 45, 60), skały (123, 146, 164).

eZeus nie zawiera kolorów samych budynków ani tekstur: grafika jest tylko w plikach oryginalnej gry (`Zeus_General/*.sg3`, `*.555`), wczytywanych z instalacji gracza. Do analizy farb potrzebne są zrzuty albo pliki z legalnej kopii właściciela (pliki poza repo, wnioski słowami, R-017).

Wnioski:
1. **Sylwetka miasta ma dwa piętra:** niskie, szerokie tło (domy, warsztaty, gospodarstwa, większość usług do ok. 2 postaci) i kilka wysokich znaków orientacyjnych (pałac, nauka, muzeum: 3-5 postaci). Wysokość jest nagrodą dla ważnych budowli.
2. **Dom ludu na najwyższym poziomie to ok. 2 postaci nad rzutem** (szerokość rzutu 116 px, wysokość 68 px: bryła szersza niż wyższa). Nasz dom miejski z kominem ma ok. 4 postaci, czyli względnie mniej więcej dwa razy więcej (do oceny przy proporcjach, pytanie 5 właściciela).
3. **Dwa warianty na każdy poziom domu,** wybierane z ziarna budynku (`esmallhouse.cpp`: `seed() % liczba`). U nas trzy historie z id: zgodne co do zasady, bogatsze w treści.
4. **Budynki żyją:** większość ma nakładki pracy z wieloma klatkami (rzeźbiarnia 36, laboratorium 41, zagroda 48, warsztat wynalazców 38), więc ruch przy pracy jest regułą, nie wyjątkiem (u nas kanał `working`, do zrobienia przy warsztatach).
5. **Towary widać na budynku:** magazyny mają nakładki zapełnienia (`stor_bays`), stoiska i sprzedawcy osobne nakładki towaru (u nas maska dóbr i plan wypełnienia magazynu).

Ze zrzutu właściciela (analiza słowami): kolor dachu według funkcji (przyjęte wyżej); ważne budowle na kamiennym podwyższeniu z wybrukowanym placem i wzorem pośrodku; latarnie lub pochodnie ze złotymi kulami i kolorowe proporce wokół placów; cyprysy i okrągłe drzewka przy budynkach, kwiaty w kamiennych skrzynkach przy ścieżkach; posągi na cokołach przy wejściach; mocny kontrast światła i wyraźny zarys brył (kontur do próby, pytanie 4); piaskowo-ochrowy grunt i jasne kamienne drogi.

## 8. Analiza referencji: zrzuty z Zeus Heaven (S-011, 2026-11-28)

Obejrzane jednorazowo (osiedle domów, domy ludu, dzielnica usług, sanktuarium Zeusa, świątynia, małe miasto) i usunięte; poniżej tylko opis słowami. Kształtów nie przenosimy, uczymy się kolorystyki, gęstości i rytmu.

**Kolory i materiały**
1. Dach mówi o funkcji (potwierdza rozdział 2): domy ludu i elity ceglasto-pomarańczowa dachówka; pałac i główne budynki złoto-żółta; drobne budynki usług w zieleni miedzianej patyny (turkusowo-zielone dachy) i w łupkowym błękicie; szopy gospodarcze i zabudowania rolne w zgaszonej oliwkowej zieleni; świątynia w sanktuarium czerwona dachówka nad białym marmurem.
2. Zimne ściany przy ciepłej ziemi: wiele ścian, zwłaszcza domów elity i budynków publicznych, w niebiesko-szarym, lekko liliowym kamieniu; strony w cieniu wyraźnie błękitne. Domy ludu w piaskowym tynku, z ciemnym brązem drewnianych balkonów.
3. Grunt piaskowo-ochrowy z trawą w kępach; drogi i place z kremowo-białego kamienia.
4. Kolorowe posadzki: place, aleje i platformy sanktuariów mają w jasnym bruku wstawki z płyt w kolorze fioletu, różu, turkusu i zieleni, w powtarzalnym wzorze (romby, rozety, meander).

**Gęstość i rytm**
5. Bogactwo widać po gęstości ozdób: dzielnice elity i centrum są zapchane ozdobami (kolumnady wzdłuż ulic, posągi, fontanny, sadzawki, ogrody), a dzielnice ludu i gospodarstwa są proste.
6. Kolumnady jako ozdoba ulic: rzędy wolno stojących kolumn wzdłuż alei i obwodu placów.
7. Ogrody: żywopłoty strzyżone w spirale i esy, klomby kwiatów wzdłuż dróg, rzędy cyprysów, sadzawki z błękitną wodą o miękkich, falistych brzegach.
8. Domy ludu wyższych poziomów stoją gęsto w szeregach; schodkowe, wysokie bryły z drewnianymi balkonami i daszkami na różnych wysokościach. Domy elity z ogrodzonymi ogrodami (biała balustrada) i rzędem cyprysów.
9. Sanktuarium: stopniowa platforma z białego marmuru z barwnymi płytami, świątynia z kolumnadą na szczycie, rzędy posągów z brązu na cokołach wzdłuż schodów i ogromny posąg boga przy wejściu.
10. Pomniki: masywny cokół z płaskorzeźbą zwieńczony złotą kulą, dobrze widoczny nad dachami.
11. Rynek: otwarte stragany z kolorowymi daszkami i masy towarów na widoku (beczki, amfory, kosze w rzędach).
12. Wokół pałacu las kolorowych proporców i latarni ze złotymi kulami.

**Światło**
13. Światło z lewej u góry, cień w prawo w dół; cienie chłodne, niebieskawe, przejścia miękkie, faktura malarska (zgodne z naszym `light()`).

Decyzje właściciela 2026-11-28 (wszystkie według rekomendacji): zieleń patyny dla magazynów i handlu (1), niebiesko-szare ściany domów elity i budynków publicznych (2), barwne posadzki placów, alei i sanktuariów (4), gęstość ozdób według zamożności jako reguła R-018 (5); wpisane w rozdziale 2.

## 9. Kontur (przyjęty 2026-11-28: cienki)

Kontur w przestrzeni ekranu (`game/shaders/outline.gdshader`, `boot.gd` `set_outline`, w zrzutach `outline=1` lub `2`; w przeglądarce domów przełącznik "Kontur"): ciepła ciemnobrązowa linia (0,22; 0,14; 0,09, krycie 80 %) tam, gdzie głębia między sąsiednimi pikselami skacze o więcej niż 0,18 kafelka (36 cm). Obrysowuje sylwetki, okapy nad ścianami, dachy na tle gruntu i postacie; spoiny cegieł i dachówek zostają bez linii. Grubość: cienki 1 px, wyraźny 2 px do sąsiadów. Koszt: jeden dodatkowy przebieg pełnoekranowy z czterema odczytami głębi (w przeglądarce dodatkowo drugi render sceny). Decyzja właściciela 2026-11-28: cienki (1 px) domyślnie w grze (`OUTLINE_DEFAULT`), wyłączony nad widokami specjalnymi (kolumny i płytki nakładek), test w `test_ui.gd`.

## 10. Proporcje (przyjęte 2026-11-28: B, poziomy 5 i 6 zamienione)

Wersja A: obecne domy. Wersja B (`BO_PROPORTION=B` w eksporcie, modele w `game/models_b/` poza repo): dachy poziomów 1-5 w nachyleniu z rzutu (bez `ROOF_STEEP`), kamienica z niższymi kondygnacjami (parter 2,0 m zamiast 2,3 m, piętro 1,85 m zamiast 2,1 m, drzwi 1,7 m); poziomy 6-7 bez zmian. Porównanie: `screenshot.gd build_view=9` (z kamery gry) i `build_view=9 side=1` (z boku), postać 1,75 m przy każdym domu, przy wersji B bryły zastępcze pałacu (1,62 x wysokość domu miejskiego) i posągu boga (3,57 x), według proporcji sprite'ów eZeus.

| Poziom | A | B |
|---|---|---|
| 1 szałas | 2,73 m (1,6 postaci) | 2,73 m |
| 2 chata | 4,21 m (2,4) | 3,67 m (2,1) |
| 3 lepianka | 4,32 m (2,5) | 3,98 m (2,3) |
| 4 zagroda | 4,47 m (2,6) | 4,17 m (2,4) |
| 5 kamienica | 6,76 m (3,9) | 5,83 m (3,3) |
| 6 mieszkanie | 6,20 m (3,5) | 6,20 m (3,5) |
| 7 dom miejski | 7,29 m (4,2) | 7,29 m (4,2) |

Wysokość mierzona do najwyższego punktu (komin); dane z oryginału: dom ludu najwyższego poziomu ok. 2 postaci nad rzutem, niskie poziomy przysadziste.

Wersja C (`BO_PROPORTION=C`, `game/models_c/` poza repo): B i dodatkowo niższe kondygnacje mieszkania (parter o 0,25 m, piętro o 0,2 m) i domu miejskiego (o 0,3 i 0,25 m), okna piętra mieszkania 15 cm niżej, portyk, architraw, fryz, gzyms i rekwizyty historii przesunięte razem z piętrami. Mieszkanie 5,79 m (3,3 postaci zamiast 3,6), dom miejski 6,74 m (3,9 zamiast 4,2). Porównanie: `build_view=9 compare=b,c`.

Decyzja właściciela 2026-11-28: wersja B; poziom 5 mieszkanie, poziom 6 kamienica (pełne kondygnacje, steep 1,4). Wysokości do komina: 2,73 / 3,67 / 3,98 / 4,17 / 5,95 / 6,78 / 7,29 m (1,6 / 2,1 / 2,3 / 2,4 / 3,4 / 3,9 / 4,2 postaci). Budynki ważne: pałac 1,6 raza, posąg boga 2,5 raza wysokości domu miejskiego.

## 11. Próba śmielszej bryły (2026-11-28: kierunek przyjęty na później, w grze zostają obecne bryły)

Wzorzec: zrzuty S-011 (domy ludu wyższych poziomów jako schodkowe bryły z kilku części o różnej wysokości, drewniane balkony i daszki na różnych poziomach, grube dachy z głębokim okapem) i proporcje z eZeus (dom do poziomu 5 szerszy niż wyższy). Próba: mieszkanie (poziom 5) jako trzy przylegające bryły: zachodnia izba o jednej kondygnacji pod dachem jednospadowym, środkowy dom o trzech kondygnacjach ze stromym dachem dwuspadowym (okap 34 cm) i czerwonym pasem, wschodnie skrzydło o dwóch kondygnacjach pod dachem jednospadowym opartym o dom środkowy; drewniany balkon na ściągach przed piętrem domu środkowego. Wysokość 6,9 m (do komina), 89 640 trójkątów z bliska, 2 156 z daleka. Funkcja `flat_bold` w `models.py`, eksport tylko z `BO_BOLD=1`, poza grą.

## 12. Materiały: wymiary, gęstość, ciężar, kształt i fizyka (R-019, przyjęte 2026-11-28)

Jedna tabela dla wszystkich materiałów gry: `tools/blender/bo_materials.py`. Czyta ją budowa każdego modelu (grubość elementów) i zawalenie każdego budynku (`bo_collapse.py`: jak pęka, ile waży, jak spada). Kontrola: `tools/checks/check_models.py` (każdy kolor palety ma wpis, klasa istnieje, gęstość dodatnia). Liczby to rzędy wielkości z typowych tablic materiałowych; wartości fizyki upadku są `[ZAŁOŻENIE]` do oceny oczami.

Zasady kształtu:
1. Element nigdy nie pęka: cegła, kamień, dachówka, deska, belka, kolumna, okucie spadają w całości.
2. Elementy jednej klasy związane ze sobą spadają razem (fragment muru około 60 cm, 1-3 dachówki); drewno i metal każdy element osobno.
3. Powłoka (tynk, farba, zaprawa) jest cienka w modelu i idzie z tym, na czym leży; w upadku liczy się jako mur pod nią.
4. Strzecha, płótno i duże płyty rwą się na płaty o postrzępionych brzegach; płótno rusza po swojej ramie i opada na nią.
5. Element, który model pokazuje jako samą powierzchnię, dostaje w upadku grubość swojego materiału (w głąb budynku).
6. Ciecz (woda, oliwa) w upadku znika; ziarno sypie się bez koziołkowania.
7. Masa kawałka: pudełko × wypełnienie klasy × gęstość materiału. Opór powietrza zależy od powierzchni do masy; w zderzeniu cięższy pcha lżejszego; bez skaczących kawałków (największy ruch w górę 5-8 cm na klatkę, `BO_RUIN_DEBUG=1`).
7a. Materiał nie rozpryskuje się, tylko opada luźno (uwaga właściciela 2026-11-28): bez pchnięcia na zewnątrz przy starcie (do 12 cm/s), powolny obrót, fragment muru tylko lekko przechyla się od podstawy, po uderzeniu prawie bez odbicia i toczenia (mur 2 % i 15 %, dachówka 4 % i 20 %), gruz pełznie po zboczu stosu (0,08 g), w tłoku kawałki rozsuwają się głównie w pionie (w poziomie 25 %). Rozrzut mierzy `BO_RUIN_DEBUG=1` (`SPREAD`): mediana przesunięcia w bok 2-14 cm, 90 % kawałków do 34 cm.
7b. Zawaleniu towarzyszy pył w kolorze materiału (mur piaskowy, po pożarze popiół), unoszący się z podstawy i rzednący (`boot.gd` `make_dust`).
8. Budowa: deska z drewna cieńsza niż jej materiał i płyta z muru cieńsza niż 75 % swojego materiału (parapet, gzyms, płyta schodka) dostają grubość materiału wokół tego samego środka; cegła mniejsza o spoinę zostaje (spoiny muszą być widać); powłoki zostają cienkie; pręty (dwa cienkie wymiary) zostają.
8a. Materiał wybieramy według tego, czym rzecz jest, nie według koloru (audyt 2026-11-29, B-036): żar to `embers`, a nie farba ani kwiat; drzwi i okiennice to malowana deska (`painted_wood`, `painted_wood_ochre`), a nie powłoka tynku bez muru pod nią; owoce i plony mają swój materiał żywności; wełna `wool`, sól `salt`, kosze plecione `thatch`, podściółka `hay`. Brak materiału w kolorze rzeczy to nowy wiersz tabeli (paleta mieści 128). Wyjątki przyjęte: ikra jeżowców w kolorze `orange_fruit` (ta sama klasa żywności), bloki widoku z daleka spichlerza i magazynu `grain` (przegroda pokazuje dowolny towar, kod 99).
8b. Co się rwie i przepala przy uszkodzeniu i pożarze, mówi kolumna `tears` w `bo_materials.py` (strzecha, płótna, skóry, siano, wełna); lista `soft` w `building.gdshader` jest jej kopią, pilnuje `check_models.py`.

| Materiał (część palety; wszystkie z `bo_materials.py`, pilnuje `check_models.py`) | Klasa | Grubość | Gęstość kg/m³ | Powłoka |
|---|---|---|---|---|
| `plaster` | mur | 10 cm | 1700 | tak |
| `ochre` | mur | 10 cm | 1700 | tak |
| `blue_paint` | mur | 10 cm | 1700 | tak |
| `mortar` | mur | 8 cm | 1800 | tak |
| `mudbrick` | mur | 10 cm | 1600 | nie |
| `stone` | mur | 14 cm | 2600 | nie |
| `stone_cool` | mur | 14 cm | 2650 | nie |
| `marble` | mur | 12 cm | 2700 | nie |
| `roof_tile` | dachówka | 1,2 cm | 1900 | nie |
| `roof_brown` | dachówka | 1,2 cm | 1900 | nie |
| `roof_slate` | dachówka | 1 cm | 2800 | nie |
| `roof_gold` | dachówka | 1,2 cm | 2000 | nie |
| `roof_patina` | dachówka | 1,2 cm | 2000 | nie |
| `thatch` | miękki | 12 cm | 250 | nie |
| `wood` | drewno | 7 cm | 650 | nie |
| `dark_wood` | drewno | 7 cm | 750 | nie |
| `bark` | drewno | 10 cm | 600 | nie |
| `end_grain` | drewno | 10 cm | 650 | nie |
| `cloth` | miękki | 0,4 cm | 500 | nie |
| `linen` | miękki | 0,4 cm | 500 | nie |
| `sky_cloth` | miękki | 0,4 cm | 500 | nie |
| `sage_cloth` | miękki | 0,4 cm | 500 | nie |
| `hide` | miękki | 0,8 cm | 900 | nie |
| `rope` | miękki | 2 cm | 600 | nie |
| `leaves` | miękki | 0,3 cm | 600 | nie |
| `grass` | miękki | 0,3 cm | 500 | nie |
| `flower_red` | miękki | 0,3 cm | 500 | nie |
| `flower_yellow` | miękki | 0,3 cm | 500 | nie |
| `flower_ochre` (środek żółtego kwiatu; kolor `ochre` jak przed B-036, 2026-11-30) | miękki | 0,3 cm | 500 | nie |
| `flower_white` | miękki | 0,3 cm | 500 | nie |
| `bronze` | metal | 0,8 cm | 8800 | nie |
| `iron` | metal | 0,8 cm | 7870 | nie |
| `metal_paint` (farba na metalu, 2026-11-29) | metal | 0,05 cm | 1500 | tak |
| `hay` (siano, 2026-11-29) | miękki | 0,3 cm | 80 | nie |
| `brick` (cegła wypalana, 2026-11-29) | mur | 6,5 cm | 1900 | nie |
| `sandstone` (piaskowiec, kamień szlifierski, 2026-11-29) | mur | 14 cm | 2300 | nie |
| `grain` | sypki | brak | 750 | nie |
| `water` | ciecz | brak | 1000 | nie |
| `oil` | ciecz | brak | 920 | nie |
| `milk` (mleko kozie w skopku i kotle, mleczarnia, 2026-11-30) | ciecz | brak | 1030 | nie |
| `goat_hair` (krótka ciemnobrązowa sierść kozy, właściciel 2026-11-30: koza wyglądała jak sarna) | miękki | 1 cm | 900 | nie |
| `cattle_brown` (krótka ruda sierść krowy, zagroda bydła, 2026-11-30) | miękki | 1 cm | 900 | nie |
| `cattle_black` (krótka czarna sierść krowy i byka) | miękki | 1 cm | 900 | nie |
| `cattle_fawn` (krótka płowa sierść krowy i cielęcia) | miękki | 1 cm | 900 | nie |
| `carrot` | żywność | 3 cm | 1000 | nie |
| `onion` | żywność | 6 cm | 950 | nie |
| `cheese` | żywność | 8 cm | 1100 | nie |
| `fish` | żywność | 4 cm | 1050 | nie |
| `urchin` | żywność | 6 cm | 1100 | nie |
| `pork` | żywność | 12 cm | 1050 | nie |
| `meat` | żywność | 10 cm | 1050 | nie |
| `orange_fruit` | żywność | 8 cm | 900 | nie |
| `olive` | żywność | 2 cm | 1000 | nie |
| `grape` | żywność | 2 cm | 1050 | nie |
| `orichalc` | metal | 4 cm | 8500 | nie |
| `black_marble` | mur | 14 cm | 2750 | nie |
| `porphyry` | mur | 14 cm | 2800 | nie |
| `rose_stone` | mur | 14 cm | 2650 | nie |
| `teal_stone` | mur | 14 cm | 2700 | nie |
| `green_stone` | mur | 14 cm | 2750 | nie |
| `saffron_cloth` | miękki | 0,4 cm | 500 | nie |
| `orange_clay` | dachówka | 1,2 cm | 1900 | nie |
| `purple_clay` | dachówka | 1,2 cm | 1900 | nie |
| `soil` | sypki | brak | 1300 | nie |
| `black_glaze` | dachówka | 0,2 cm | 1900 | tak |
| `purple_cloth` | miękki | 0,4 cm | 500 | nie |
| `wine` | ciecz | brak | 990 | nie |
| `embers` (żar, 2026-11-29) | sypki | brak | 250 | nie |
| `salt` (sól gruboziarnista, 2026-11-29) | sypki | brak | 1200 | nie |
| `painted_wood` (deska malowana na morsko, drzwi i okiennice, 2026-11-29) | drewno | 3 cm | 650 | nie |
| `painted_wood_ochre` (deska malowana ochrą, okiennice, 2026-11-29) | drewno | 3 cm | 650 | nie |
| `wool` (wełna surowa i jasne futro, 2026-11-29) | miękki | 3 cm | 250 [ZAŁOŻENIE] | nie |
| `dark_cloth` (ciemne płótno: wycinki szyldów; kolor `dark_wood` jak przed B-036, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `red_paint` (czerwona farba: fryz na ścianie, pasy na amforze, 2026-11-29) | mur | 10 cm | 1700 | tak |
| `sponge` (gąbka morska, suszona, 2026-11-29) | miękki | 5 cm | 100 | nie |
| `black_paint` (czarna farba: obrys oka na dziobie łodzi, 2026-11-29) | mur | 10 cm | 1500 | tak |
| `dark_flesh` (oko, nos i nozdrza zwierzęcia, 2026-11-29) | żywność | brak | 1050 | nie |
| `horn` (róg: kopyta, 2026-11-29) | drewno | 1 cm | 1300 | nie |
| `orange_unripe` (pomarańcza niedojrzała, zielona, 2026-11-30) | żywność | 6 cm | 950 | nie |
| `lath` (listwa, cienka deska: skrzynki, 2026-11-30) | drewno | 1,2 cm | 550 | nie |
| `olive_leaves` (liście oliwki, szarozielone, 2026-11-30) | miękki | 0,3 cm | 600 | nie |
| `black_cloth` (czarne włosie: grzebień hełmu; kolor `black_glaze`, agory jak przed B-036, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `bronze_cloth` (płótno barwione na brąz: hełm na szyldzie; kolor `bronze`, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `wheat_cloth` (płótno barwione na żółto: kłos na szyldzie; kolor `grain`, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `leaf_cloth` (płótno barwione na zielono: liść na szyldzie; kolor `leaves`, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `scarlet_cloth` (szkarłatne wstążki girlandy; kolor `flower_red`, 2026-11-30) | miękki | 0,4 cm | 500 | nie |
| `straw` (słoma młócona: podściółka pod serem i mięsem; kolor `grain`, 2026-11-30) | miękki | 0,3 cm | 80 | nie |
| `green_olive` (zielone oliwki na straganie; kolor `leaves`, 2026-11-30) | żywność | 2 cm | 1000 | nie |
| `olive_ripe` (dojrzała oliwka, czarnofioletowa, 2026-11-30) | żywność | 2 cm | 1000 | nie |
| `grape_unripe` (niedojrzałe winogrona, zielone, 2026-11-30) | żywność | 2 cm | 1050 | nie |

| Klasa | Wiązanie | Wypełnienie | Odbicie | Toczenie | Obrót | Przewracanie | Budowany do grubości |
|---|---|---|---|---|---|---|---|
| mur | 60 cm | 60 % | 2 % | 15 % | ×0,6 | tak | tak |
| dachówka | 14 cm | 15 % | 4 % | 20 % | ×1,2 | nie | nie |
| drewno | każdy osobno | 50 % | 4 % | 25 % | ×0,7 | częściowo | tak |
| miękki | 44 cm | 30 % | 0 % | 10 % | ×0,4 | nie | nie |
| metal | każdy osobno | 30 % | 5 % | 20 % | ×1,0 | nie | nie |
| sypki | 20 cm | 60 % | 0 % | 5 % | ×0,1 | nie | nie |
| ciecz | każdy osobno | 100 % | 0 % | 0 % | ×0,0 | nie | nie |

## 13. Stany budynku: budowa, wiek, uszkodzenie, pożar, zawalenie (dla każdego budynku, 2026-11-28)

Zasady wypracowane na domach; obowiązują każdy budynek. Stan liczy rdzeń, oprawa go pokazuje (`building.gdshader`, `boot.gd`).

**Budowa w kolejności z placu budowy** (uwaga właściciela: „budowa w realistycznej kolejności”): cokół, mury warstwa po warstwie, belki i więźba, zaprawa pod dachówki rząd po rzędzie, dachówki od okapu do kalenicy; stolarka (drzwi, okiennice) od 96,5 % budowy; wykończenie i dobytek (markizy, rośliny, pranie, naczynia, krosno, sągi, wieńce, kominy) w ostatnich 2,5 %, pod gotowym dachem (`finishing`). Rusztowanie: stojaki, rygle co metr, deski na każdym poziomie, zastrzały, drabina od frontu; znika po ukończeniu; schronienia z płótna bez rusztowania.

**Wiek**: kolory matowieją, brud od ziemi, smugi deszczu na murach, mech na tym, co patrzy w niebo.

**Uszkodzenie** (licznik ryzyka zawalenia: 40, 70, 90 % progu): 1 pęknięcia przez mury w dwóch skalach; 2 odpada tynk, zsuwa się 10 % dachówek, rwą się płótno i strzecha; 3 więcej tego (25 % dachówek) i budynek osiada krzywo (pochylenie 3,5 %, luźne części 25 %).

**Pożar** (32 dni w trzech fazach): 1 osmolenie i żar nisko; 2 płomienie po ścianach i dachu, mocniej na strzesze, płótnie i dachówkach; 3 zgliszcza: czerń, strzecha i płótno do szkieletu, połowa dachówek spadła, żar.

**Zawalenie i ruina** (uwagi właściciela: „realistyczna fizyka zawalania się, tak będą wyglądać ruiny, z animacją”; „kształt materiałów zachowany, nie wafelki”; „ciężar i kolizja, bez skaczących fragmentów”; „nie rozpryskuje się, tylko opada luźno”; „pył z zawalenia”):
1. Upadek liczony raz w Blenderze (`tools/blender/bo_collapse.py`), w grze odtwarzany shaderem z tekstury klatek (`<model>_ruin.glb` i `.bin`); bez fizyki w czasie gry. Powtarzalny (ziarno z nazwy modelu). 2,5 s, 24 klatki/s; ostatnia klatka to ruina.
2. Upadek według tabeli materiałów (rozdz. 12): elementy w całości, wiązania klasy, powłoki z podłożem, płaty tkanin i strzechy, masa z gęstości, opór powietrza, zderzenia w locie, ciecze znikają.
3. Mur ustępuje od dołu, wyższe części spadają później, na to, co już leży; kikuty muru (30 cm do 1,2 m nad cokołem) stoją; drewniane konstrukcje (żerdzie, słupy) przewracają się całe; płótno rusza 0,35 s po swojej ramie i opada na nią.
4. Opada luźno: bez pchnięcia na zewnątrz (do 12 cm/s), powolny obrót, lekkie przechylenie fragmentu muru od podstawy, prawie bez odbić i toczenia, gruz pełznie po zboczu stosu, w tłoku kawałki rozsuwają się głównie w pionie. Nic nie wychodzi poza działkę.
5. Bez skoków: kawałek, który wpadł w bok stosu, zatrzymuje się z boku; pod którym urósł gruz, unosi się najwyżej 8 mm na krok; obraca się wokół punktu styku; kładzie się na najszerszy bok płynnie.
6. Stos rośnie prawdziwym kształtem leżących kawałków, luźny gruz wchodzi w szczeliny (`PACK` 0,4).
7. Ruina według wyglądu: gdy warianty budynku różnią się bryłą (szałasy), każdy ma własną ruinę (`<model>_ruin`); inaczej ruina poziomu lub typu. Gra stawia ruinę w obrocie i skali budynku; po pożarze zwęglona; ruiny z zapisu leżą bez animacji i bez pyłu.
8. Pył: chmura kłębów rodzi się przy podstawie podczas upadku, unosi się, rośnie i rzednie (około 6 s), w kolorze materiału (mur piaskowy, po pożarze popiół); `boot.gd` `make_dust`, shader `dust.gdshader`.
9. Kontrola przy eksporcie: `BO_RUIN_DEBUG=1` drukuje wysokość stosu (`HM1`), największy skok w klatce (`JUMP`, cel do 8 cm), rozrzut w bok (`SPREAD`, mediana do 15 cm) i kawałki w ruchu na końcu; `check_models.py` sprawdza obrys ruiny i plik klatek.

## 14. Budynki magazynowe: towar widoczny z góry (zasada właściciela 2026-11-28)

Zasada: każda grupa towaru w budynku magazynowym jest dla gracza widoczna z góry, a stan zapełnienia da się ocenić jednym spojrzeniem. Obowiązuje spichlerz, magazyn i każdy przyszły budynek, który trzyma towar na polach.

Wzorzec z oryginału (S-008, `buildings/egranary.cpp` w eZeus, analiza bez kopiowania): spichlerz 4×4 pola, 18 pracowników, 8 pól w dwóch rzędach (3 i 5) na dachu budynku; pole trzyma jeden rodzaj żywności do 4 ładunków (ten sam rodzaj może zająć kilka pól, doc 19: 8 × 4 = 32 ładunki); pole z towarem pokazuje jeden obrazek tego towaru, bez stopnia zapełnienia; obok animacja pracy. My idziemy dalej: widać też, ile ładunków leży na polu.

Spichlerz (decyzje właściciela 2026-11-28: układ 2 rzędy po 4, stała kolejność towarów):
1. Plan 8 × 8 m: z tyłu hala z tynkowanej cegły pod dachem z patyny (magazyny, rozdz. 2), dwoje drzwi na dziedziniec; przed nią brukowany dziedziniec w niskim kamiennym murze, 8 przegród z kamiennymi krawężnikami w dwóch rzędach po 4 po obu stronach przejścia z bramą na każdym końcu. Przegrody otwarte do nieba: kamera widzi je z góry, dach hali ich nie zasłania.
2. Pola liczone od lewej: rząd przy hali 1-4, rząd przy murze 5-8.
3. Przegroda ma 4 pasy, od zachodu na wschód; jeden pas to jeden ładunek: ćwierć, pół, trzy czwarte albo cała przegroda w kolorze swojej żywności. Pod sztukami leży warstwa tej żywności, żeby pas czytał się z daleka.
4. Każda żywność ma swój kolor (paleta: `carrot`, `onion`, `cheese`, `fish`, `urchin`, `pork`, `meat`, `orange_fruit`, pszenica `grain`) i kształt: pszenica wał ziarna, marchew rozsypane korzenie, cebula i pomarańcze kopczyki kulek, jeżowce ciemne kule, ser krążki po dwa, ryby suszone w rzędzie, mięso i szynki na słomie. Materiały w tabeli R-019 (klasa `food`).
5. Kolejność stała: pszenica, marchew, cebula, ser, ryby, jeżowce, wieprzowina, mięso, pomarańcze (`data/goods.json`). Towar zajmuje tyle pól, ile potrzeba po 4 ładunki, ostatnie częściowo; co się nie mieści w 8 polach, nie jest widoczne (rdzeń i tak nie przyjmie więcej). Gracz uczy się, gdzie co leży; pola zmieniają się tylko, gdy towar zniknie albo zajmie kolejne pole. `boot.gd` `store_slots`, test w `test_ui.gd`.
6. Z daleka (LOD1) każdy pas to blok w kolorze tego, co leży na polu (shader barwi go według zawartości pola).
7. Budżet trójkątów budynku większego niż dom: 30 tys. na pole z bliska, 1250 z daleka (`check_models.py`, decyzje właściciela 2026-11-28); spichlerz 4×4: 173 tys. z bliska, do 4,8 tys. z daleka.
7a. Wysokość względem domów jak w oryginale (rozdz. 7: spichlerz 60 px przy 68 px najwyższego domu ludu, 0,88): hala ze ścianami 3,6 m, kalenica 6,3 m przy 7,3 m domu miejskiego (0,86). Zdobienia skromne jak przy magazynie (R-018 punkt 5a): malowany meander pod okapem, antefiksy, palmety na szczytach; życie przy budynku: bluszcz, dzban z wodą, donica, worki w przejściu.
7c. Historie (rozdz. 5): drewniany, kamienny, z żurawiem; przegrody i ich czytelność te same w każdej; historię wybiera id budynku (`boot.gd` `building_story`, `BUILDING_STORIES`), każda ma własną ruinę.
7b. Spichlerz się nie obraca (domy tak, R-018 punkt 8): dziedziniec z przegrodami zawsze od strony kamery, żeby było go widać z góry.
8. Mechanizm wspólny dla spichlerza i magazynu: rekwizyt pola oznaczony `b.store = (pole, towar, ładunek)` w modelu (towar 99: to, co leży na polu, w widoku z daleka), parametr instancji `store` (vec4, 8 pól po 8 bitów, dwa pola na liczbę; wartość pola (towar + 1) × 5 + ładunki) w `building.gdshader`. Kody towarów jak `boot.gd` `STORE_GOODS`: 9 rodzajów żywności spichlerza, potem 12 towarów magazynu (21 pozycji, tabela `FOOD_PART` w shaderze, `tools/blender/bo_goods.py`). Wyjątek od rozdz. 3 punkt 6 i 13: towary na polach nie rejestrują pudełka (`b.prop`) i nie są wykończeniem (`finishing`), bo w każdej ćwiartce leżą wszystkie rodzaje towaru naraz, a shader pokazuje tylko ten z pola; leżą na deskach przegrody, które leżą na zarejestrowanej płycie dziedzińca. Pozostałe rekwizyty (dzban, belka wagi, stela) są wykończeniem z pudełkiem.

Magazyn (przyjęty 2026-11-29; wzorzec S-008, `buildings/ewarehouse.cpp` w eZeus: 3×3 pola, 8 z 9 pól to miejsca na towar, dziewiąte to budynek, obok nakładka pracy; 12 pracowników, Z:68-69; 8 pól po 4 ładunki, rzeźba zajmuje całe pole, doc 19):
1. Plan 6 × 6 m: płyta dziedzińca na całym rzucie, na kaflu północno-zachodnim kantor (izba 1,6 × 1,4 m z tynkowanej cegły na kamiennym cokole 30 cm, pod dachem z patyny, rozdz. 2) z gankiem i hydrią; pozostałe 8 kafli to przegrody otwarte do nieba, każda z podłogą z desek i 4 ćwiartkami (jedna ćwiartka to jeden ładunek).
2. Pola w kolejności kafli od lewej z góry, z pominięciem kantoru. Kolejność towarów stała jak w `data/goods.json` (`boot.gd` `STOREHOUSE_ORDER`): pszenica (tylko dla koni, Z:68), oliwki, winogrona, runo, oliwa, wino, marmur, drewno, brąz, rzeźba, zbroje, orichalk, czarny marmur. Towar zajmuje tyle pól, ile potrzeba po 4 ładunki; rzeźba po jednej na pole.
3. Każdy towar ma kształt i kolor czytelny z góry, na podkładzie w swoim kolorze: worki pszenicy, kosze oliwek i winogron, bele runa po dwie w górę, amfory oliwy i wina (wino z pasem na barku), bloki marmuru i czarnego marmuru, sztaby brązu i orichalku w kształcie skóry wołu warstwami na krzyż, kłody w trójkącie, hełmy z grzebieniem i tarcze na desce, rzeźba w szacie na cokole z liną. Nowe kolory palety: `olive`, `grape`, `wine`, `orichalc`, `black_marble` (paleta ma 47 kolorów w 64 miejscach), wpisy w tabeli R-019.
3a. Zdobienia skromne jak przy spichlerzu (punkt 7a): malowany meander w ochrze pod okapem od strony kamery (od południa, od wschodu poza historią z żurawiem, gdzie przez mur przechodzi belka), antefiksy wzdłuż okapów w obu widokach, palmety na szczytach; życie przy budynku: bluszcz, dzban z wodą i donica z ziołami na ganku na zachód od drzwi, towary w przegrodach.
4. Z daleka każda ćwiartka to blok w kolorze tego, co leży na polu.
5. Budżet: 9 pól, 270 tys. trójkątów z bliska (wynik 182-189 tys.), 11,25 tys. z daleka.
6. Historie (rozdz. 5): drewniany (płoty z desek wokół przegród, belka wagi przy wschodnim płocie ganku, na wschód od drzwi, które zostają wolne od strony kamery), kamienny (krawężniki z ciosów, stela z miarami), z żurawiem (żuraw na murze kantoru podnosi skrzynię w pętli 10 s, gdy są pracownicy, R-020; belka wspornikowa przez mur pod okapem, z ogonem na murach wewnątrz, bez zastrzałów, bo pod belką są drzwi strychu z okiennicami, 2026-11-29). Każda ma ruinę. Magazyn się nie obraca, jak spichlerz.

## 15. Animacja pracy w pętli (R-020, przyjęta 2026-11-28)

Zasada właściciela: budynek, w którym widać pracę, wykonuje ją w animacji w pętli, gdy ma pracowników. Wzorzec z oryginału (S-008): budynki produkcji i magazyny mają nakładki z animacją pracy (`eGranary::getOverlays`: animowana nakładka przy spichlerzu; `docs/ASSETY.md`: „budynek + animacja pracy” przy warsztatach, przystaniach, zagrodach).

1. Dotyczy: budynków z pracą widoczną z zewnątrz (żurawie, kołowroty, prasy, koła garncarskie, krosna, miechy, tartaki, kamieniarze, młyny, przystanie, łowiska, warsztaty); nie dotyczy budynków bez pracy (domy, ozdoby, mury) poza ruchem stałym (woda w fontannie, obrót kopuły obserwatorium).
2. Pętla: 6-12 s, ruch z sensem pracy (podnieś, przenieś, oddaj, wróć), płynny (łagodne rozpędzanie i hamowanie), bez skoków; towar pojawia się i znika tam, gdzie go biorą i oddają.
3. Mechanizm: części ruchome w grupach (`b.loop = n` w modelu), funkcja czasu zwraca położenie każdej grupy (`b.loop_anim = (sekundy, pose)`), eksport wypieka klatki do `<model>_loop.bin` (`tools/blender/bo_loop.py`, 24 klatki/s, format jak ruina); `building.gdshader` odtwarza pętlę, gdy `working`, każdy budynek od innego miejsca (faza z położenia); bez pracowników części stoją w pozycji spoczynku; `boot.gd` `_model_material` daje budynkowi z pętlą własny materiał. Zrzuty: `loop_at` (sekunda pętli), `screenshot.gd build_view=12`.
4. Mechanizm ma wyglądać na działający: kołowrót kręci się, gdy lina się nawija, lina skraca się nad ładunkiem, ramię obraca się wokół masztu.
5. Pierwszy: spichlerz z żurawiem (10 s): worki z przejścia wjeżdżają na wysokość drzwi strychu (2,6 m), ramię obraca się o ćwierć obrotu do drzwi, worki znikają w drzwiach, ramię wraca, pusta lina opada; kołowrót z kołem szprychowym na kozłach kręci się z liną.
6. Kontrola: `check_models.py` (plik pętli: nagłówek, liczba klatek), test w `test_ui.gd` (własny materiał z pętlą).
7. Woda w pętli (2026-11-29, żuraw studzienny gospodarstwa): część `water` w grupie pętli dostaje rodzaj `LOOP_FLOW` (alfa 0,375 w `bo_asset.py`): porusza się z grupą jak `LOOP`, a shader rysuje ją jak płynącą wodę fontanny (struga w rzucie ukośnym `bo_fountain.flight`, krople piany `Builder.water(drop=True)`); jest tylko przy pracy. Grupa pętli zajmuje UV2, więc w pętli nie ma lustra wody z kręgami (pool), tylko strugi i krople. Struga i krople pojawiają się przez skalowanie grupy od zera w miejscu, z którego wylatują.
8. Drugi: żuraw studzienny starej zagrody (12 s, `bo_farm.well_sweep`): drąg na obrotowej głowicy słupa z kamieniem przeciwwagi, wiadro na linie zawsze w pionie. Wiadro opada do studni i nabiera wody, drąg unosi się stromo (64°, koniec drąga 0,5 m od słupa, wiadro w obrysie działki) i obraca o pół obrotu przez wschodnią stronę podwórza nad pole (właściciel 2026-11-29: od zachodu wiadro przechodziło przez stóg), opuszcza się nad pole (36°), wiadro przechyla się o 75° i wylewa strugę na grządki, z rozbryzgiem i kroplami odrywającymi się w locie, prostuje się, drąg wraca. Zrzut chwil pętli: `screenshot.gd ... build_view=19`.

## 16. Fontanna (przyjęta 2026-11-28)

Zasada właściciela: fontanna, która działa (jest przy drodze i ma pracowników), jest pełna, a jej woda płynie w pętli; bez tego basen stoi suchy. Mechanika bez zmian (`data/building_stats.json`: 2×2 pola, 4 pracowników, ryzyko zawalenia bez pożaru, Z:91). Wzorzec z oryginału (S-008, `buildings/efountain.cpp` w eZeus, analiza bez kopiowania): budynek 2×2 i 6 klatek nakładki z wodą w pętli; najwyższa klatka 34 px nad rzutem, ok. 1,9 m (rozdz. 7). Strona wiki podana przez właściciela jako inspiracja była niedostępna (płatny dostęp, kod 402).

1. Plan 4 × 4 m: brukowany kwadrat z płyt (12 cm, poniżej tego kamień byłby pogrubiany do 14 cm, R-019), okrągły basen o średnicy 3,2 m: warstwa giętych bloków z kamienia pod marmurową koroną na 0,55 m, spoiny korony między spoinami bloków. Dno z kamienia z pierścieniem mozaiki w błękicie i ochrze i ciemny pas, który zostawia woda; oba widać, gdy basen jest suchy.
2. Pośrodku słup ze stopniowaną stopą i lekką entazą, czasza na 1,75 m z 8 występami, z których woda spływa do basenu. Najwyższy punkt 2,1-2,3 m, z kamery czytelny jak w oryginale (fontanna w niskim tle miasta).
3. Historie (`fountain_<historia>`, `boot.gd` `BUILDING_STORIES`, każda z własną ruiną) z jednym dużym elementem czytelnym z kamery:
   - **misy** (od 2026-11-28 na razie zamiast lwich głów; rzeźbiona głowa lwa zostaje w kodzie, `_lion_head`): kwadratowy marmurowy filar, z każdej strony przechylona o 12° misa z brązu (8 cm głębokości) na marmurowej konsoli; rurka w murze nad nią napełnia ją strugą; tafla w misie zostaje pozioma (płaszczyzna przecięta z wnętrzem misy na wysokości najniższego brzegu, od frontu), woda przelewa się przez ten brzeg strugą do basenu; malowany pas pod gzymsem, szyszka z brązu na szczycie;
   - **delfin**: delfin z brązu wyskakujący z czaszy, wyrzeźbiony według zwierzęcia: ciało wyciągnięte po łuku kręgosłupa, w przekroju wyższe niż szersze, od wąskiej trzonu ogona z kilem przez pełny tułów do głowy z okrągłym melonem nad krótkim dziobem; sierpowata płetwa grzbietowa, płetwy piersiowe, płetwa ogonowa z wcięciem, oczy; ogon w wodzie, pysk do przodu i w dół, struga z pyska łukiem do czaszy;
   - **amfora**: duża terakotowa amfora z czarnymi pasami, przechylona na marmurowej podporze w czaszy, wylewa wodę.
   Figury o długim kształcie leżą po przekątnej z południowego zachodu na północny wschód, w poprzek kamery gry (patrzy z południowego wschodu), inaczej z kamery widać je od czoła i wyglądają jak kula.
4. Życie przy fontannie: dwie hydrie na bruku od frontu (tu kobiety czerpią wodę), donice z roślinami w narożnikach, trawa tylko tam, gdzie bruk zostawia ziemię.
5. Woda płynąca, realistyczna, z fizyką (właściciel 2026-11-28: „wodę zrób realistyczną z dobrą fizyką”; `Builder.water` w `bo_asset.py`, część `water` z rodzajem FLOW; tylko przy `working`, bez pracy basen suchy):
   - **Lot:** każda struga to rzut ukośny bez oporu powietrza (`bo_fountain.flight`, g = 9,81 m/s²). Strumień z wylewki dostaje prędkość z wysokości łuku (vz = √(2gh), poziomą z czasu lotu), przelew z występu czaszy 0,45 m/s, wylew z amfory 0,6 m/s. Przelew spada 1,3 m w 0,5 s i dochodzi do 4,9 m/s.
   - **Grubość:** ta sama woda przez mniejszy przekrój: promień maleje jak 1/√v (w granicach 0,45-1,6 promienia przy wylocie), więc struga grubieje w szczycie łuku i cienieje w spadku.
   - **Ruch:** każdy wierzchołek niesie czas lotu (UV.y), a wzór wody w shaderze zależy od chwili, w której ta woda opuściła wylewkę. Pasma płyną więc z wodą: wolno przy wylewce, rozciągają się, gdy woda przyspiesza. Im szybciej spada, tym więcej powietrza bierze (bielsza), a przy upadku się pieni.
   - **Tafla:** kręgi rozchodzą się od miejsc, gdzie strugi wpadają (zapisane przy budowie: liczba, promień, kąt). Fale kapilarne mają ok. 6,6 cm długości i biegną 0,25 m/s, słabną jak 1/√d i z tłumieniem; do tego wolna fala i drobna zmarszczka od wiatru. Kręgi przechylają normalną tafli. Kolor według Fresnela: z góry widać w głąb, pod małym kątem odbija się niebo. Piana przy upadku, ostry błysk słońca (`light()` w `building.gdshader`).
   - **Wyloty i spływy** (właściciel 2026-11-28): struga lwa wychodzi z wnętrza otwartej paszczy, a struga delfina z końca dzioba, obie w kierunku, w który patrzy pysk; prędkość dobrana tak, żeby przy tym kierunku trafiły w taflę (v² = g·D² / (2 cos²α (D tg α − Δz))). Czasza jest pełna po brzeg (tafla 3 mm nad krawędzią), woda przelewa się przez 8 występów: płynie po wierzchu krawędzi, odrywa się od zewnętrznej krawędzi z prędkością 0,35 m/s i spada. Amfora wylewa przez dolną wargę wylotu.
   - **Pryskanie:** w każdym miejscu, gdzie struga wpada do wody, lekko pryska 10-16 kropli (`Builder.spray`): każda kropla wylatuje w górę z prędkością 0,5-1,1 m/s i na boki z prędkością 0,15-0,45 m/s, opada w rzucie ukośnym i startuje od nowa (`building.gdshader`, rodzaj SPRAY). Tylko z bliska.
   - **Strugi:** cieniowane gładko, krawędzie odbijają niebo (Fresnel), środek ciemniejszy jak przez wodę, błysk słońca.
   - **Przeglądarka:** ten sam kod wody w shaderze przeglądarki modeli i przełącznik „pracuje”.
   Ten sam mechanizm dostaną sadzawki, łaźnie i akwedukty.
6. Z daleka (LOD1) ten sam basen jako jeden pierścień, te same strugi i figury w prostszej formie (1,6-1,9 tys. trójkątów); `check_lod_fit.py` obejmuje fontanny.
6a. Rzeźbione figury cieniowane gładko (`Builder.smooth`), reszta budynku płasko jak dotąd.
6b. Oczy zwierząt inkrustowane jak w antycznych brązach (`bo_sculpt.eye`): migdałowa gałka z białego kamienia, tęczówka (lew bursztynowa, delfin brązowa), ciemna źrenica, górna i dolna powieka z brązu. Oczy o ok. 40 % większe niż w naturze, żeby było je widać z kamery.
7. Zrzuty: `screenshot.gd ... build_view=14` (rząd pracujących, rząd suchych, rząd z daleka; zwykła, lew, delfin, amfora).
8. Obrośnięta (właściciel 2026-11-28: „każda fontanna obrośnięta różnymi krzewami i grządkami kwiatów po bokach”): cztery podniesione rabaty z ziemią w obrzeżu z małych kamieni dookoła basenu, każda z jednym narożnikiem działki, ścieżki 4° między nimi, front (od południa) wolny i brukowany, z hydriami. W narożniku krzew główny według miejsca względem kamery: z tyłu wysokie (cyprys, oleander), z przodu niskie (rozmaryn, bukszpan), obok mniejsze innego gatunku, między nimi kwiaty w dwóch kolorach na rabatę. Dobór z nazwy modelu (własny generator), ten sam w obu widokach; każda fontanna ma inny układ. Krzewy: bukszpan (strzyżona kula), mirt (luźne kule, białe kwiaty), oleander (kule na łodygach, czerwone kwiaty), cyprys (wąski płomień), rozmaryn (niska poducha, jasnoniebieskie kwiaty); `tools/blender/bo_garden.py`. Z daleka rabata to zieleń z plamami koloru kwiatów.
9. Posadzka: wysokiej jakości nieregularny bruk (`bo_garden.irregular_paving`): płyty z diagramu Woronoja o rozstawie 32 cm, 12 cm grubości, na podsypce z zaprawy, spoina 1,2 cm, każda płyta trochę wyżej lub niżej; wapień, co dziesiąta z niebiesko-szarego kamienia, co dziesiąta z marmuru. Ten sam bruk ma droga o atrakcyjności powyżej 3 (`docs/gameplay/20-atrakcyjnosc-i-budynki.md`, `ground.gdshader`); z daleka kamienie zlewają się w jeden kolor, bez migotania.

## 17. Blokada drogi (przyjęta 2026-11-29)

Mechanika bez zmian (Z:19-20, `docs/gameplay/01-podstawy.md`: spacerujący bez celu zawracają na blokadzie, idący do celu przechodzą; `data/building_stats.json`: 1×1, bez pracowników, bez ryzyka pożaru i zawalenia). W rdzeniu blokada jest cechą kafla drogi (`Tile.roadblock`), nie budynkiem. Wzorzec z oryginału (S-008, eZeus `buildings/eroad.cpp`, `spriteData/roadblock30.h`, analiza bez kopiowania): kafel drogi z blokadą dostaje jeden obrazek 58 × 30 px przy kaflu 30 px, czyli niską przeszkodę w obrysie kafla, bez animacji i bez nakładki pracy.

1. Plan 2 × 2 m: droga biegnie przez kafel dalej (w modelu z zachodu na wschód, pod modelem zwykła droga bez bruku), w połowie kafla w poprzek drogi przeszkoda między dwoma słupkami z ciosów (22 cm, z podstawą i daszkiem po 11 cm, R-019: płyta kamienna co najmniej 3/4 z 14 cm) na skrajach drogi. Wysokość pasa: żerdź na 0,85 m, najwyższy element (kamień przeciwwagi szlabanu) 1,13 m; czytelna z kamery, niższa niż dom.
2. Historie (`roadblock_<historia>`, `boot.gd` `roadblock_story` z numeru kafla, na stałe):
   - **szlaban**: belka malowana w ochrowe pasy na żelaznym czopie w daszku północnego słupka, leży na daszku południowego; na krótszym końcu kamień przeciwwagi przywiązany liną;
   - **kozły**: dwa kozły z desek o skrzyżowanych nogach między słupkami, czerwona chusta zawiązana tam, gdzie się stykają, jej końce zwisają od strony kamery;
   - herma Hermesa i miska oliwek przy drodze usunięte (decyzja właściciela 2026-11-29); zostają dwie historie.
3. Obrót (`boot.gd` `roadblock_turn`): droga biegnąca z północy na południe (więcej drogi na północ i południe od kafla niż na wschód i zachód) obraca model o ćwierć obrotu przeciwnie do wskazówek zegara patrząc z góry.
4. Zdobienia i życie (rozdz. 2, rozdz. 3 punkt 13a): ochrowe pasy na belce, czerwona chusta na kozłach. Wyjątki: bez trawy (kafel to droga), bez cokołu pod ścianą (bez ścian; słupki mają własne podstawy), bez rusztowania i faz budowy w grze (rdzeń stawia blokadę od razu), bez ruiny (bez ryzyka zawalenia i pożaru).
5. Materiały (R-019): słupki `stone`, belka i kozły `wood`, pasy `ochre`, czop i okucia `iron`, lina `rope`, chusta `cloth`.
6. Budżet: 1 kafel, 30 tys. trójkątów z bliska i 5 tys. z daleka (`check_models.py`); z daleka słupki, belka i kozły w prostszej formie.
7. Zrzut: `screenshot.gd ... build_view=16` (blokady demo u stóp dróg na wzgórze i na głównej drodze); przeglądarka: pozycja 11 „blokada drogi”.
8. Zawalenie (2026-11-29, właściciel: „brakuje zawalenia dla blokady”): blokada nie jest budynkiem rdzenia, tylko flagą kafla drogi bez ryzyk (Z:19-20), więc spada tylko wtedy, gdy gniew boga (trzęsienie ziemi, lawa, `wrath.cpp`) zamienia jej drogę w skałę: ruina jej historii (`roadblock_<historia>_ruin`) spada w jej miejscu i obrocie z pyłem (`boot.gd` `_fall_roadblock`) i leży, aż na kaflu znów będzie droga. Słupki przewracają się (bez kikutów murów: `ruin_stumps` 0 w `bo_collapse`), belka spada na drogę, płyty podstaw zostają. Zrzut ruin: `build_view=17 ruins=1`.

## 18. Agora i stoiska (przyjęte 2026-11-29)

Mechanika bez zmian (Z:69-73, `docs/gameplay/06-dystrybucja-handel.md`, `core/src/placement.cpp` `place_agora`): agora zwykła 3×6 z istniejącą drogą wzdłuż długiego boku i 3 miejscami 2×2 na stoiska na pozostałych dwóch pasach; wielka 5×6 z drogą przez środek i po 3 miejsca z obu stron; stoisko ma 4 pracowników, sprzedaje jeden rodzaj towaru (`data/buildings.json` `sells`), agora jest prywatna. Wzorzec z oryginału (S-008, eZeus `eagoraspace.cpp`, `efoodvendor.cpp` i pozostali sprzedawcy, analiza bez kopiowania): wolne pola agory brukowane, droga w agorze z własnym wzorem, stoisko to budynek 2×2 z obrazkiem i nakładką towaru; agora 41 px nad rzutem (rozdz. 7: 1,2 postaci, ok. 2,2 m, markizy stoisk).

1. Agora (`bo_market.agora`, `common_agora`, `grand_agora`): model ma pasy wzdłuż x (po 2 m, jak obrys 3×6) i długość wzdłuż y (12 m), pas drogi to trzeci pas (x 4-6 m). Pasy miejsc to plac z płyt wapienia 0,8 m (12 cm, R-019) z barwnym wzorem posadzek placów (rozdz. 2): w każdym miejscu obwódka 0,4 m z płyt różowych (`rose_stone`) i turkusowych (`teal_stone`) na przemian, narożniki fioletowe (`porphyry`), pośrodku zielony romb (`green_stone`) z fioletowym sercem. Wzór widać, gdy miejsce jest wolne; pas drogi zostaje drogą miasta, z krawężnikiem z niebieskiego kamienia od strony placu. `boot.gd` `agora_turn` kładzie pas drogi modelu na drodze.
2. Stoisko (`bo_market.stall`, `<rodzaj>_<historia>`, 2×2, 4×4 m, na płytach agory): lada z desek w środku, pod gołym niebem, ze zwisającą tkaniną w kolorze towaru; przed nią na deskach albo na ziemi kosze, dzbany i amfory; markiza w pasy koloru towaru i niebarwionego lnu (`linen`) tylko nad tylną trzecią częścią, nad zapasem, na czterech słupkach, z ząbkowaną lambrekiną; wysokość 2,25 m z tyłu, 2,0 m z przodu. Towar widać z góry z każdej strony (zasada z rozdz. 14).
3. Kolor markizy według towaru (rozdz. 2, „markiza w paski w kolorze towaru”): żywność zieleń (`sage_cloth`), wełna błękit (`sky_cloth`), oliwa szafran (`saffron_cloth`), wino purpura (`purple_cloth`), zbroja czerwień (`cloth`), konie skóra (`hide`).
4. Towaru dużo i nieregularnie (właściciel 2026-11-29: „trochę zgiełku i nieregularności towarów oraz dużej ilości towarów na stoiskach”, wzór S-013): stosy w strefach przed ladą, przy jej końcach i w zapasie pod markizą, każda rzecz tam, gdzie nic innego nie stoi (krążki bez nachodzenia, pudełko kolizji to kwadrat wpisany w krążek), naczynia różnej wysokości, część przechylona, część leżąca; rozkład z generatora z nazwy stoiska, jednakowy z bliska i z daleka. Towar według rodzaju, każdy widoczny tylko, gdy stoisko go ma (`boot.gd` `stall_goods` z `stall_units`, bity maski `goods` z `bo_asset.Builder.GOODS`; każda z 9 żywności ma własny bit); pozostałe stoiska w nieładzie, jakby w trakcie handlu (właściciel 2026-11-29: „trochę bardziej chaotycznie”): żywność piramidy pomarańczy i cebuli na tacach, krzywa wieża serów, tace pszenicy, marchwi i ryb, ścierka przewieszona przez ladę, szynki, warkocze cebuli i suszone ryby na sznurach pod przednią belką markizy, dwa przewrócone kosze z pomarańczami i cebulą rozsypanymi po płytach, otwarty worek ziarna z usypanym kopczykiem, skrzynki i worki wokół; wełna runa w nierównych, obróconych stosach na ladzie i zwisające z jej krawędzi, dwie krzywe wieże bel z tyłu (5 i 3), bela spadła i leży na boku, kosz motków barwionej wełny i drugi przewrócony z motkami i nitką ciągnącą się po płytach, kądziel z runem i wrzeciono przy końcu lady, motki na sznurze; zbroja hoplity (właściciel 2026-11-29): tarcze (aspis) z czarnym V o zakończeniach z ząbkiem i czarną obwódką przy krawędzi (`black_glaze`, malowane na brązie, dopasowane do wypukłości tarczy), hełmy korynckie (poprawione 2026-11-30: kopuła z listwą brwiową, osłona twarzy wykuta z nią w całości, otwarta tylko na oczy po obu stronach nosala i szczeliną między policzkami, policzki zwężone do podbródka, karkówka rozchylona, ciemna skórzana wyściółka w otworach) z wysokim grzebieniem z końskiego włosia na podpórce, od czoła do karku (czerwonym, białym, szafranowym, czarnym), manekin w pełnej zbroi na froncie (poprawiony 2026-11-30: pancerz anatomiczny z brązu, szeroki w piersi, wąski w pasie, nad piersią wcięty do wycięć na ręce z zawiniętym rantem, z nich luźne lniane rękawy chitonu do łokcia na drewnianych ramionach stelaża (właściciel 2026-11-30), krawędzie mięśni piersiowych i linia mostka, zawinięty rant w pasie, pod nim dwa rzędy lnianych pteryges z frędzlami; hełm koryncki na słupku nad pancerzem; nagolenniki, tarcza u stóp), 7 hełmów na ladzie, tarcze oparte o ladę i rozłożone wachlarzem w stosach (V na wierzchniej), sześć krótkich mieczy (ksyfos, grecki odpowiednik gladiusa, o liściastym ostrzu; część w pochwach ze skóry) wiszących na sznurach pod przednią belką markizy, dwa pęki po 6 włóczni w drewnianych stojakach (deska, dwa słupki, dwie poprzeczki) przy końcach lady, kupka hełmów i nagolenników z tyłu, kowadło na pniu z młotem; konie bez lady: derki przerzucone przez drąg nierówno, jarzmo i pętle wodzy, siano (poprawione 2026-11-29): nierówny kopiec ze źdźbłami leżącymi na nim i rozsypanymi wokół, bele przewiązane dwoma sznurami z postrzępionymi końcami, krzywo, część jedna na drugiej, garście luźnych źdźbeł na płytach, koryto, wiadra z wodą, jedno przewrócone w kałuży, worki jęczmienia, koło wozu oparte z tyłu; oliwa i wino jako wystawa (właściciel 2026-11-29: „dużo nastackowanych, trochę na ladzie, trochę przed, tak wystawowo”, S-013): na ladzie deska-podwyższenie z rzędem 8 amfor i przed nią rząd 9, przed ladą od zachodu piramida 10 leżących amfor na dwóch legarach (4, 3, 2, 1, wylotem do drogi), od wschodu stojak z trzech stopni z rzędem 4 stojących amfor na każdym, w zapasie pitosy i amfory; amfory oliwy pomarańczowe (`orange_clay`) z czarnym meandrem między dwoma pasami na barku (`black_glaze`), wina purpurowe (`purple_clay`), smuklejsze, z długą wąską szyjką pod kołnierzem wylewu; obie z dwoma uchami; przy oliwie kosz oliwek, przewrócony dzban i kałuża rozlanej oliwy, przy winie bukłaki ze skóry; zbroja 7 hełmów z grzebieniami na ladzie, 4 tarcze oparte o ladę, stosy tarcz przed nią, stojak z włóczniami, dwa pancerze na stojakach; konie bez lady: drąg z derkami, siano w kopcu i w belach (część jedna na drugiej), koryto z wodą, worki jęczmienia, uzdy na słupkach.
5. Obrót (`boot.gd` `stall_turn`): stoisko staje przodem do drogi swojej agory, gdy droga jest od strony kamery (południe, wschód). Gdy jest od drugiej strony (północ, zachód), stoisko staje przodem do kamery, a markizą do drogi: markiza 2,25 m zasłaniałaby kamerze ladę i cały towar.
5a. Chorągiew nad każdym stoiskiem (właściciel 2026-11-29: „oflagowanie, czym dane stoisko handluje”, wzór S-013): tyczka 3,3 m w przednim narożniku, poprzeczka, płótno 0,85 × 0,95 m w kolorze towaru z wyciętym językiem u dołu, na obu stronach znak towaru naszego rysunku: kłos pszenicy, owca, amfora, kiść winogron pod liściem, hełm z grzebieniem, głowa konia (poprawione 2026-11-30, właściciel: „flagę konia na bardziej realistyczną oraz flagę hełmu”: hełm koryncki z profilu, kopuła, nosal, policzek za szczeliną ust, karkówka za wcięciem, wycięcie oka, listwa brwiowa, pióropusz z pasmami włosia osadzony na kopule; koń z profilu, szyja, pochylona głowa z długą twarzą i zaokrąglonym pyskiem, dwoje uszu, grzywka i grzywa w kępkach, oko, nozdrze, linia warg, pasek uzdy; szczegóły naszyte warstwą wyżej; drugie podejście tego dnia, „popraw jeszcze konia, popracuj nad hełmem”: kontury gładkie (`_smooth`), dowolny kształt z wcięciami cięty na trójkąty przez `tessellate_polygon`, linie (uzda, listwa, pasma włosia) jako paski `_stroke`; znak 2 cm od płótna, bo pofalowanie modelu, `Builder._wonk`, chowało pod płótnem środek dużych trójkątów; koń z łukowatą szyją, kępkami grzywy, grzywką, uzdą z nachrapnikiem i podgardlem; hełm jednym arkuszem z nosalem, szczeliną ust, długim policzkiem o szpicu, wcięciem pod uchem i rozchyloną karkówką; tego samego dnia owca i żywność, „owcę w tym stylu oraz flagę na żywności, żeby była bardziej widoczna z daleka”: snop trzech dużych kłosów na rozchylonych źdźbłach z przewiązką, owca z kłębiastym runem, ciemną głową z uchem, nogami i ogonkiem; każdy kształt w ciemnym obrysie (`_grow`). Warstwy znaku: 0 obrys, 1 i 1,5 wypełnienia, 2 i wyżej drobne szczegóły; z daleka zostają obrys i wypełnienia; następnie oliwa i wino w tej stylistyce: amfora w kolorze brązu z dwoma uchami, czarnymi pasami i meandrem na barku, obok gałązka oliwna z wąskimi liśćmi i czarnymi oliwkami; kiść jasnych gron na szypułce pod pięcioklapowym liściem winorośli z nerwami i wąsem).
6. Historie (rozdz. 5, `boot.gd` `BUILDING_STORIES`): **rodzinny** donica z ziołami przy ladzie i stołek; **kupiec z daleka** trzy dywany zawieszone pod tylną belką markizy; **świąteczny** girlanda z liści wzdłuż przedniej belki z czerwonymi i szafranowymi wstęgami.
7. Wyjątki z rozdz. 3: bez cokołu i ścian (słupki, lada), bez trawy (plac), bez ruiny (bez ryzyka zawalenia i pożaru, `data/building_stats.json`), stoisko rodzinne bez ozdób poza donicą.
8. Materiały (R-019): płyty `stone` i cztery kamienie wzoru (`masonry`, 14 cm), krawężnik `stone_cool`, słupki, lada i deski `wood`/`dark_wood`, markizy i tkaniny `soft`, naczynia `roof_tile`, hełmy i tarcze `bronze`, czarne V i obwódka na tarczach `metal_paint` (farba na metalu), groty `iron`, siano `hay`, woda `water` (materiały siana i farby na metalu rozdzielone 2026-11-29).
9. Budżet: agora zwykła 9,5 tys. trójkątów z bliska (budżet 540 tys.), wielka 19 tys.; stoisko 2,4-54,6 tys. (najwięcej oliwa: meander na każdej amforze; budżet 120 tys.); z daleka agora 5,4 tys. i 10,8 tys. (22,5 tys. i 37,5 tys.), stoisko 0,9-4,6 tys. (5 tys.).
10. Zrzut: `screenshot.gd ... build_view=17` (wielka agora z 6 rodzajami stoisk, zwykła z 3 historiami stoiska z oliwą, pusta zwykła; cały towar widoczny); przeglądarka: pozycja 12 „agora”.
11. Zawalenie (2026-11-29, właściciel: „brakuje zawalenia dla agor”): agora ma ryzyko pożaru (`data/building_stats.json`), stoiska nie mają własnego, ale znikają razem z agorą (`city.cpp` `remove_building`). Ruina agory (`<agora>_ruin`) to spękana, osmalona posadzka: płyty leżą niżej niż 32 cm, więc zostają (`bo_collapse.GROUND`); pas drogi zostaje drogą. Każde stoisko ma swoją ruinę (`<stoisko>_<historia>_ruin`: markiza, słupki, lada i towar spadają), położoną w miejscu i obrocie stoiska pod węzłem ruiny agory i spadającą razem z nią (`boot.gd` `_add_stall_ruins`). Pusta agora po pożarze to sama posadzka. Zrzut: `build_view=17 ruins=1`.

## 19. Gospodarstwa (przyjęte 2026-11-29)

Mechanika bez zmian (Z:39-40, `docs/gameplay/04-zywnosc.md`, `data/production.json`): farma pszenicy, marchwi albo cebuli 3×3 na łące, 10 pracowników, przy drodze; uprawa rośnie przez rok i jest zbierana raz (marchew i cebula w kwietniu, pszenica w lipcu), pełny zbiór tylko przy pełnej obsadzie od roku. Wzorzec z oryginału (S-008, eZeus `buildings/efarmbase.cpp`, analiza bez kopiowania): dom gospodarza i 5 poletek, każde w jednej z 6 faz dojrzewania (0 goła ziemia, 5 dojrzałe), obsianych 1 + 4 × skuteczność, reszta goła.

1. Plan 6 × 6 m: z tyłu dom z cegły suszonej na kamiennym cokole pod strzechą (kolor dachu gospodarstw, rozdz. 2), drzwi i okno na pola, okno na wschód, bluszcz, motyka przy drzwiach, worek ziarna; obok podwórze z elementem historii; przed nimi, od strony kamery, pola (y 2,1-5,9 m) w 5 poletkach po 4 grzędy z ziemi uprawnej (`soil`, nowy kolor palety).
2. Fazy (`bo_farm.py`): każda roślina każdej fazy jest rekwizytem pola jak w przegrodach magazynów (rozdz. 14: `b.store = (poletko, faza, 1)`), widocznym, gdy `store` gry ma tę fazę na tym poletku; odłóg to kod 6 (rzadkie kępy trawy). Pszenica: kiełki, źdźbła 0,28 m, 0,55 m, 0,78 m z zielonymi i złotymi kłosami, dojrzała 0,86 m ze słomy i złotych kłosów; marchew: pierzasta nać coraz wyższa, dojrzała z pomarańczowymi główkami w ziemi; cebula: prosty szczypior coraz wyższy, cebule nabrzmiewają, dojrzała z liśćmi położonymi i pożółkłymi. Z daleka: na każdej grzędzie blok w wysokości i kolorze fazy.
3. Gra (`boot.gd` `farm_slots`): faza = zaokrąglone `growth` × 5, gdzie `growth` to postęp rdzenia od żniw podzielony przez rok pełnej obsady (`gdext`, nowe pole); obsianych poletek 1 + 4 × obsada (jak w oryginale), reszta odłogiem. Po żniwach pole wraca do fazy 0 (zaorana ziemia).
4. Historie (rozdz. 5, `boot.gd` `BUILDING_STORIES`): **stara zagroda** stóg siana na tyczce i studnia z żurawiem przy pracy (słup z obrotową głowicą, drąg z kamieniem przeciwwagi, wiadro na linie; pętla podlewania pola, rozdz. 15 punkt 8, obrót przez wschód); **młode gospodarstwo** nowy, jasny płot wokół pól i trzy przywiązane do palików sadzonki, donice z rozsadą; **zamożny gospodarz** wóz na dwóch kołach z workami plonu, brama z dwóch kamiennych filarów pod nadprożem z malowanym meandrem, dom pod dachówką z antefiksami, terakotowy komin z daszkiem na kalenicy i wieniec nad drzwiami (właściciel 2026-11-29: dachy z dachówki u zamożnych); niski murek z cegły wypalanej (`brick`, 0,6 m, 14 cm grubości, kamienny daszek) wokół pól z zachodu, południa i wschodu, wejście na pola przez bramę (właściciel 2026-11-29: „ceglany chyba bardziej pasuje do zamożności”).
5. Zdobienia i życie (rozdz. 2, rozdz. 3 punkt 13a; uzupełnione 2026-11-29): gospodarstwa proste (punkt 5a): bluszcz, motyka, worek ziarna, pranie na linie pod okapem wschodniej ściany, plon przy drzwiach (kosz marchwi albo cebuli, snopek pszenicy), donica z kwiatami na rogu domu, trawa; wszystko na zachód od drzwi albo obok domu, droga do drzwi wolna (punkt 13b); u zamożnego gospodarza zdobienia jak na domach miejskich poziomów 3-5 (właściciel 2026-11-29): antefiksy, akroteria (palmety) na szczytach dachu, malowany meander na wschodniej ścianie szczytowej pod dachem (front zasłania głęboki okap), terakotowy komin, wieniec nad drzwiami, skrzynka z kwiatami pod oknem od frontu, meander na nadprożu bramy. Wyjątek z rozdz. 3 punkt 6: rośliny nie mają pudełek kolizji (rosną gęsto na grzędach, jak towar w przegrodach).
6. Materiały (R-019): cokół i studnia `stone`, ściany `mudbrick`, dach `thatch` (zamożny: `roof_tile`), murek zamożnego `brick` z daszkiem `stone`, stóg `hay`, drewno `wood`/`dark_wood`/`bark`, ziemia `soil` (sypka), źdźbła i nać `grass`/`leaves`, dojrzała słoma i suche nacie `hay` (od 2026-11-29, B-036: wcześniej `thatch`), kłosy `grain`, marchew `carrot`, cebula `onion`, woda w studni i wiadrze `water`, struga i krople z wiadra `water` w pętli (`LOOP_FLOW`).
7. Budżet: 9 pól, z bliska 88-108 tys. trójkątów (270 tys.), z daleka 3,1-3,5 tys. (11,25 tys.).
8. Zrzut: `screenshot.gd ... build_view=18`, pętla żurawia i ruiny `build_view=19`; przeglądarka: pozycja 13 „gospodarstwo”.
9. Zawalenie i pożar (rozdz. 13, `data/building_stats.json`: gospodarstwa mają ryzyko pożaru i zawalenia): każde z 9 gospodarstw ma swoją ruinę (`<model>_ruin`, `bo_collapse.py`): dom, dach i rzeczy historii spadają, rośliny pola znikają z towarem, pole zostaje jako ziemia.

## 21. Biuro utrzymania (przyjęte 2026-11-29)

Mechanika bez zmian (Z:89-90, `docs/gameplay/07-higiena-bezpieczenstwo.md`, `data/building_stats.json`): 2×2 przy drodze, 5 pracowników, ryzyko pożaru (od poziomu trudności M), bez zawalenia; nadzorcy (superintendent, 44 klatki chodu, `docs/gameplay/17-czas-i-ruch.md`) obniżają ryzyko pożaru i zawalenia w mijanych budynkach. Wzorzec z oryginału (S-008, eZeus `buildings/emaintenanceoffice.cpp`, `spriteData/maintenanceOffice30.h`, analiza bez kopiowania): jeden obraz 118×93 px przy kaflu 30 px (niski dom, ok. 34 px nad rombem, jak fontanna) i nakładka 35×44 px w pętli 44 klatek, biuro przy pracy.

1. Plan 4 × 4 m (`tools/blender/bo_works.py`): z tyłu kantor 2,4 × 1,7 m z ciosów niebieskoszarego kamienia (`stone_cool`, budynki publiczne, rozdz. 2), mur 2,3 m na cokole 0,25 m, pod dachówką łupkową (`roof_slate`) z antefiksami, szczyty z kamienia, kalenica około 3,4 m; drzwi 0,8 × 1,6 m na 1,2 m od zachodniego narożnika (0,4 m muru do narożnika, B-034) z wieńcem nad nimi, okna na południe i wschód; meander na wschodniej ścianie szczytowej pod dachem. Mur 2,3 m (wcześniej 2,1 m) i drzwi 1,6 m (wcześniej 1,8 m), bo okap zasłania z kamery około 0,3 m muru pod sobą i wieniec był pod nim schowany (2026-11-29).
2. Przed drzwiami brukowana ścieżka z płyt 11 cm do drogi (południe), wolna (rozdz. 3 punkt 13b); w grze drzwi patrzą na najbliższą drogę jak w domu (`boot.gd` `DOOR_TO_ROAD`, `door_turns`).
3. Praca w pętli (R-020, rozdz. 15): na zachód od ścieżki ściernica, koło z piaskowca (`sandstone`, nowy materiał) na osi w ramie z kozłów nad korytem z wodą, korba, piasta z klinami (widać obrót); obraca się raz na 3 s, gdy biuro pracuje; z dzbana na słupku kapie na kamień woda (`FLOW`, tylko przy pracy). `b.loop_allow` = rama ściernicy.
4. Historie (rozdz. 5, `BUILDING_STORIES`): **strażacki** stojak z czterema skórzanymi wiadrami (`hide`) na kołkach, bosak oparty o belkę, całość poniżej parapetu okna wschodniego (belka 1,0 m, parapet 1,25 m), duży dzban wody; **budowlany** belki w trzech warstwach na legarach, drabina oparta o wschodnią ścianę na północ od okna, koryto z wapnem; **warsztatowy** stół ciesielski z piłą, ciosłem, pobijakiem i wiórami, beczka z narzędziami na długich trzonkach (szpadel, grabie, kilof). Wszystko przy wschodniej ścianie, z boku drzwi, okno wschodnie wolne.
5. Zdobienia i życie (rozdz. 2): wieniec nad drzwiami, antefiksy, akroteria (palmety na szczytach i narożnikach okapu, `bo_detail.acroteria`), meander, bluszcz na wschodniej ścianie na południe od okna, czarny pas na dzbanie nad ściernicą, donica z kwiatami na zachodnim rogu frontu, trawa. Bez prania, krosna i dóbr (`goods`): biuro nie ma zapasów, a pranie należy do domów.
6. Materiały (R-019): ściany i szczyty `stone_cool`, cokół i ścieżka `stone`, dach `roof_slate`, drewno `wood`/`dark_wood`, kamień szlifierski `sandstone`, okucia `iron`, wiadra `hide`, dzban na wodę `roof_tile` z pasem `black_glaze`, woda `water`, wapno `plaster`, palmety i meander `ochre`, wieniec i bluszcz `leaves`.
7. Budżet: z bliska 34-42 tys. trójkątów (limit 120 tys.), z daleka 2,1-2,4 tys. (limit 5 tys.); ruina 33-41 tys.
8. Zawalenie i pożar (rozdz. 13): każda historia ma ruinę (`maintenance_office_<historia>_ruin`).
9. Zrzut: `screenshot.gd ... build_view=20` (trzy historie w pracy, widoki z daleka, ruiny); przeglądarka: pozycja 14 „biuro utrzymania”.

## 22. Strażnica (przyjęte 2026-11-29)

Mechanika bez zmian (`docs/gameplay/07-higiena-bezpieczenstwo.md`, `data/building_stats.json`): 2×2 przy drodze, 6 pracowników, ryzyko zawalenia, bez ryzyka pożaru; strażnicy (watchman, 44 klatki chodu, `docs/gameplay/17-czas-i-ruch.md`) obniżają szansę wyjścia przestępcy z mijanego domu i jako jedyni obok szlachcica z domu elity zatrzymują przestępcę na ulicy. Wzorzec z oryginału (S-008, eZeus `buildings/ewatchpost.cpp`, `spriteData/watchpost30.h`, `watchPostOverlay30.h`, analiza bez kopiowania): obraz 118×108 px przy kaflu 30 px, o 15 px wyższy od biura utrzymania (93 px), czyli niska wieża; nakładka 57×92 px w pętli 54 klatek, wysoka i wąska: ruch wysoko nad budynkiem.

1. Plan 4 × 4 m (`tools/blender/bo_watch.py`): wieża 2,1 × 1,9 m z ciosów niebieskoszarego kamienia (`stone_cool`, budynki publiczne, rozdz. 2), mur 2,9 m na cokole 0,25 m, drzwi 0,75 × 1,6 m od południa z wieńcem nad nimi, okienka: nad drzwiami od zachodu, na wschód, na zachód. Na szczycie galeria obserwacyjna: legary wysunięte 0,15 m poza mur, podłoga z desek, zamknięta balustrada z desek 0,8 m z meandrem na południowym licu, cztery słupy 1,1 m, oczepy, dach z dachówki łupkowej (`roof_slate`) z antefiksami i akroteriami, szczyty z desek; kalenica około 5,1 m.
2. Przed drzwiami brukowana ścieżka z płyt 11 cm do drogi (południe), wolna (rozdz. 3 punkt 13b); w grze drzwi patrzą na najbliższą drogę (`boot.gd` `DOOR_TO_ROAD`).
3. Praca w pętli (R-020, rozdz. 15): maszt na kamiennej stopie w północno-wschodnim rogu (5,85 m, trzy odcinki spięte żelaznymi obręczami, żeby przy zawaleniu każdy położył się na gruzie), na szczycie czerwony proporzec z czterech odcinków lecący na zachód nad dachem; każdy odcinek obraca się na zawiasie poprzedniego z opóźnieniem (fala biegnąca ku końcowi, wychylenie 9-24°), pętla 2,25 s = 54 klatki jak nakładka wzorca; proporzec łopocze, gdy strażnica ma obsadę. `b.loop_allow` = maszt.
4. Historie (rozdz. 5, `BUILDING_STORIES`), wszystko na wschód od wieży, okno wschodnie (y 1,46-1,81 m, od 1,25 m) wolne: **zbrojny** stojak z pięcioma włóczniami na północ od okna i trzy tarcze z brązu z malowanym umbem oparte o wschodnią ścianę pod oknem (przechył 14°, każda o tę za nią; właściciel 2026-11-29); **ognisko straży** żelazny kosz z żarem na trójnogu na południe od okna, sąg drewna z pniakiem i siekierą na północ; **dyby** pręgierz na niskim pomoście na południowy wschód od wieży: dwa słupy, deska z dwóch połówek na wysokości 1,0 m (skazany klęczy; właściciel 2026-11-29: niżej) z otworem na głowę (r 10 cm) i dwoma na ręce (r 4,5 cm) o gładkiej krawędzi (właściciel 2026-11-29), i bielona tablica ogłoszeń na północ od okna, zwrócona na południe, z naszym napisem greckimi majuskułami „ΝΟΜΟΣ / ΤΗΣ ΠΟΛΕΩΣ / ΦΥΛΑΚΕΣ” (prawo miasta, strażnicy; `bo_watch.inscription`, litery z kresek).
5. Zdobienia i życie (rozdz. 2): wieniec nad drzwiami, antefiksy, akroteria, meander na balustradzie galerii, bluszcz na południowej ścianie na wschód od drzwi, kamienna ława przy drzwiach od zachodu, hydria, donica z kwiatami, trawa. Bez prania i dóbr (`goods`): strażnica nie ma zapasów.
6. Materiały (R-019): mur `stone_cool`, cokół, ścieżka, ława i stopa masztu `stone`, dach `roof_slate`, galeria i maszt `wood`/`dark_wood`, proporzec `cloth`, tarcze i głowica masztu `bronze`, groty, kosz i okucia `iron`, żar `flower_red`/`ochre`, sąg `bark`/`end_grain`, tablica `plaster` z napisami `black_glaze`, meander i palmety `ochre`, wieniec i bluszcz `leaves`.
7. Budżet: z bliska 44-45 tys. trójkątów (limit 120 tys.), z daleka 2,7-2,9 tys. (limit 5 tys.); ruina 45-46 tys.
8. Zawalenie (rozdz. 13): każda historia ma ruinę (`watchpost_<historia>_ruin`).
9. Zrzut: `screenshot.gd ... build_view=21` (trzy historie przy pracy, widoki z daleka, ruiny).

## 23. Lecznica (przyjęte 2026-11-29)

Mechanika bez zmian (Z:84-85, `docs/gameplay/07-higiena-bezpieczenstwo.md`, `data/building_stats.json`): 4×4 przy drodze, 11 pracowników, ryzyko pożaru i zawalenia; uzdrowiciele (healer, 27 klatek chodu, `docs/gameplay/17-czas-i-ruch.md`) dbają o higienę domów, która razem z jedzeniem chroni przed zarazą; ludzie chcą być w zasięgu uzdrowiciela, ale nie mieszkać obok (ujemna atrakcyjność). Wzorzec z oryginału (S-008, eZeus `buildings/ehospital.cpp`, `spriteData/hospital30.h`, analiza bez kopiowania): obraz 238×137 px przy kaflu 30 px, tylko około 18 px nad rombem, czyli niska, rozległa zabudowa wokół podwórza; nakładka 79×62 px w pętli 12 klatek z boku budynku: mała rzecz przy pracy.

1. Plan 8 × 8 m (`tools/blender/bo_infirmary.py`): z tyłu niska hala chorych 7 × 2,2 m z ciosów niebieskoszarego kamienia (`stone_cool`, budynki publiczne, rozdz. 2), mur 2,3 m na cokole 0,3 m, drzwi 0,9 × 1,75 m pośrodku z wieńcem nad nimi, okna na południe, wschód, zachód i małe od północy. Przed nią portyk: posadzka (stylobat), sześć kolumn doryckich, środkowe przęsło 1,3 m przed drzwiami, architraw z meandrem na licu i z powrotami do hali na obu końcach, jeden dach z dachówki łupkowej (`roof_slate`) nad halą i portykiem, z antefiksami i akroteriami, szczyty z kamienia; kalenica około 3,4 m.
2. Podwórze w niskim murze z ciosów (1 m, oba lica), brama od południa między dwoma filarami z donicami; ścieżka z płyt 11 cm od bramy do schodów portyku, wolna (rozdz. 3 punkt 13b); w grze brama patrzy na najbliższą drogę (`boot.gd` `DOOR_TO_ROAD`). Na podwórzu trawa.
3. Praca w pętli (R-020, rozdz. 15): na zachodzie podwórza kocioł z brązu na trzech kamieniach paleniska nad ogniem z polan i żaru, w nim woda, w wodzie mieszadło z łopatką obiegające kocioł raz na 4 s (96 klatek), gdy lecznica pracuje; `b.loop_allow` = kocioł. Na wschodzie źródło: stela z ciosów z palmetą i wylotem z brązu, z którego do okrągłego kamiennego basenu leci struga (`FLOW`, tylko przy pracy).
4. Znak lecznicy: przy bramie, na zachód od ścieżki, laska z wężem z brązu owiniętym wokół niej na marmurowym słupku. Przy zachodnim murze kamienna ława dla chorych.
5. Historie (rozdz. 5, `BUILDING_STORIES`), w południowo-wschodnim rogu podwórza (od frontu): **zielarski** trzy podwyższone grządki ziół i stojak z pękami ziół suszącymi się głowami w dół; **kąpielowy** kamienna wanna na czterech nóżkach: dno i ścianki z ciosów 12 cm, marmurowa krawędź, woda w środku 10 cm pod krawędzią (właściciel 2026-11-29: pierwsza wanna była pełnym blokiem), kamienny stopień od południa, hydria i ręczniki na sznurze; **wotywny** półki z glinianymi wotami uzdrowionych (figurki, tabliczki z reliefem, dzbanuszki), marmurowa stela z palmetą, przed półkami marmurowy stół ofiarny z koszem fig i glinianym talerzem miodowych placków oraz brązowa kadzielnica z żarem (właściciel 2026-11-29: zamiast donic).
6. Zdobienia i życie (rozdz. 2): wieniec nad drzwiami, antefiksy, akroteria, meander na architrawie, donice z laurem w portyku i na filarach bramy, bluszcz na wschodniej ścianie hali, trawa na całym podwórzu. Bez prania i dóbr (`goods`): lecznica nie ma zapasów (ręczniki należą do historii kąpielowej).
7. Materiały (R-019): mur hali `stone_cool`, cokół, posadzka, kolumny, architraw, mur podwórza, ścieżka, palenisko i basen `stone`, filary bramy i stela źródła `stone_cool`, dach `roof_slate`, kocioł, wylot i wąż `bronze`, słupek laski i stela wotywna `marble`, woda `water`, polana `dark_wood`, żar `flower_red`/`ochre`, grządki `wood`/`dark_wood`, pęki ziół `leaves`/`hay`/`flower_yellow`, wota `roof_tile`/`orange_clay`/`black_glaze`, krawędź wanny, stół ofiarny `marble`, kadzielnica `bronze`, placki `grain`, meander i palmety `ochre`.
8. Budżet (limit rośnie z działką: 30 tys. z bliska i 1,25 tys. z daleka na kafel, dla 4×4 kafli 480 tys. i 20 tys.): z bliska 114-118 tys., z daleka 4,6-5,1 tys.; ruina 115-123 tys.
9. Zawalenie i pożar (rozdz. 13): każda historia ma ruinę (`infirmary_<historia>_ruin`).
10. Zrzut: `screenshot.gd ... build_view=22` (trzy historie przy pracy, widoki z daleka, ruiny). W demo pierwsza lecznica staje 160. dnia, po chwili, w której działa `test_ui.gd`; test sprawdza więc model historii dla id i bramę do drogi tą samą drogą co biuro i strażnica.

## 24. Chata myśliwych (przyjęte 2026-11-29)

Mechanika bez zmian (Z:46, `docs/gameplay/04-zywnosc.md`, `data/building_stats.json` `boar_hunters_lodge`): 2×2 przy drodze, 8 pracowników, ryzyko pożaru i zawalenia; myśliwi chodzą do stada dzików, dziki mogą ich zabić; upolowany dzik po przygotowaniu pełnej porcji daje wieprzowinę do spichlerza albo na eksport. Wzorzec z oryginału (S-008, eZeus `buildings/ehuntinglodge.cpp`, `spriteData/huntingLodge30.h`, analiza bez kopiowania): obraz 118×95 px przy kaflu 30 px, niski dom jak biuro utrzymania; nakładka 54×52 px w pętli 16 klatek (praca) i osobna nakładka mięsa czekającego na wywiezienie.

1. Plan 4 × 4 m (`tools/blender/bo_hunt.py`): z tyłu chata 2,5 × 1,9 m z cegły suszonej pod tynkiem (jak dom gospodarstwa; deski ze spoinami czytały się z kamery jak cegła), mur 1,9 m na kamiennym cokole 0,25 m, strzecha czterospadowa (wiejska produkcja żywności, kolor dachu gospodarstw, rozdz. 2); drzwi 0,8 × 1,6 m we wschodniej części frontu, okna na południe i wschód.
2. Przed drzwiami ścieżka z kamieni 11 cm do drogi (południe), wolna (rozdz. 3 punkt 13b); w grze drzwi patrzą na najbliższą drogę (`boot.gd` `DOOR_TO_ROAD`).
3. Rzeźnia pod gołym niebem na zachód od ścieżki: szubienica z dwóch słupów i belki (2 m), na niej tusza dzika głową w dół, przywiązana za pęciny (właściciel 2026-11-29: lepsza tusza): tułów owalny, głębszy od grzbietu do brzucha niż szeroki, grube szynki do pęcin, racice, przednie nogi zwisające przy głowie, grzywa szczeciny wzdłuż grzbietu, zakręcony ogon; dwie szynki na końcach belki; głowa dzika na drewnianej tarczy przybita do zachodniego słupa (znak myśliwych, zamiast wieńca); pniak z kawałkami wieprzowiny i tasakiem. Głowa dzika (`bo_hunt.boar_head`, właściciel 2026-11-29: głowa zamiast gołej czaszki): klin zwężający się do ryja, głębszy niż szeroki (bryła obrotowa o owalnym przekroju, 24 boki), płaski ryj z nozdrzami, małe ciemne oczy, uszy położone do tyłu, uszy jak spiczaste, wklęsłe liście sterczące w górę i na boki, kły z boków dolnej szczęki grube u nasady i zwężające się, wygięte na zewnątrz, w górę i do tyłu (właściciel 2026-11-29: uszy czytały się jak rogi, poprawić kły), grzywa szczeciny na czubku; ta sama głowa na tablicy trofeów i przy tuszy.
4. Praca w pętli (R-020, rozdz. 15): tasak powoli się unosi nad pniak (55°, ostrze w górę; właściciel 2026-11-29: wcześniej schodził w pień) i spada z góry w pniak, dzik lekko kołysze się na linie (±4°); 3 s = 72 klatki, gdy chata ma obsadę. `b.loop_allow` = szubienica, pniak.
5. Historie (rozdz. 5, `BUILDING_STORIES`), przy wschodniej ścianie, okno wschodnie (y 1,1-1,5 m, od 1,25 m) wolne: **trofea** tablica z trzema głowami dzików na tarczach i skrzyżowanymi oszczepami na północ od okna, sieć na dziki na dwóch tyczkach na południe; **psiarnia** buda dla psów pod daszkiem z desek, miska z wodą, kość, tablica z kołkami i skórzanymi smyczami; **skóry** skóra rozpięta sznurkami w ramie z żerdzi, kadź garbarska z garbnikiem i skórą na krawędzi, skrobak.
6. Zdobienia i życie (rozdz. 2, gospodarstwa i wieś proste): głowa dzika na tarczy, donica przy ścieżce, trawa. Bez antefiksów i akroteriów (strzecha), bez prania i dóbr (`goods`). Mięso czekające na wywiezienie (właściciel 2026-11-29; we wzorcu osobna nakładka): dwukołowy wózek z desek w południowo-wschodnim rogu, dyszlem do ścieżki, na sianie po jednym połciu wieprzowiny (z warstwą chudego mięsa na wierzchu) na każdy gotowy ładunek w chacie, do 4 (`data/production.json` `storage_loads`); połcie to elementy przegrody 0 (`b.store`), `boot.gd` ustawia `store` z `output_loads` budynku (`store_slots`), test w `test_ui.gd`. Nikt go jeszcze nie ciągnie: nie ma modeli tragarzy. Szynki na szubienicy i kawałki na pniaku stoją zawsze.
7. Materiały (R-019): mur `mudbrick` pod `plaster`, cokół i ścieżka `stone`, strzecha `thatch`, szubienica, tyczki, buda i rama `wood`/`dark_wood`, dzik i skóry `hide`, szynki i kawałki `pork`, kły `marble`, ryj `pork`, wózek `wood` z sianem `hay`, połcie `pork` z chudym `meat`, oczy, nozdrza i szczecina `dark_wood`, tarcze pod głowami `dark_wood`, tasak i okucia `iron`, liny i sieć `rope`, kadź `wood` z garbnikiem `oil`.
8. Budżet: z bliska 24-27 tys. trójkątów (limit 120 tys.), z daleka 2,3-2,8 tys. (limit 5 tys.); ruina 46-53 tys.
9. Zawalenie i pożar (rozdz. 13): każda historia ma ruinę (`boar_hunters_lodge_<historia>_ruin`).
10. Zrzut: `screenshot.gd ... build_view=23` (trzy historie przy pracy z 4, 2 i 1 ładunkiem na wózku, widoki z daleka, ruiny).
11. Wariant dodatku: chata łowiecka (`hunting_lodge`, P:8; właściciel 2026-11-29: „wariant z łowcami jeleni”), ten sam model z `prey="deer"` (`hunting_lodge_<historia>`): poluje na jelenie i dziki, mięso i wieprzowinę trzyma osobno (`wildlife.cpp`, 100 jednostek na ładunek). Na szubienicy łania głową w dół: smuklejsza od dzika, długie nogi, rudobrązowa z jasnym brzuchem, białym lustrem i krótkim ogonem; na słupie i na tablicy trofeów głowy jeleni (`bo_hunt.deer_head`): dłuższa i węższa od dziczej, ciemny nos, duże oczy, duże uszy na boki i poroże byka: tyka z każdej strony korony w górę i do tyłu, trzy odnogi do przodu, zwężające się (`end_grain`); na belce udziec dziczyzny (`meat`) i szynka, na pniaku kawałek dziczyzny i wieprzowiny. Wózek w dwóch rzędach po 4 miejsca: dziczyzna od północy (przegroda 0), wieprzowina od południa (przegroda 1), każdy rząd według swojego zapasu (`boot.gd` `lodge_slots` z `fruit_units`; test w `test_ui.gd`). Historie te same (trofea z głowami jeleni). Budżet: z bliska 26-29 tys. trójkątów, z daleka 2,8-3,4 tys.; ruina 47-58 tys. Zrzut: `screenshot.gd ... build_view=24` (wózki 4+2, 2+0, 1+3).

## 25. Łowisko (przyjęte 2026-11-29)

Mechanika bez zmian (Z:46-47, `docs/gameplay/04-zywnosc.md`, `data/production.json`, `data/building_stats.json`): 2×2 na prostym odcinku wybrzeża (cały jeden bok przy wodzie, `placement.cpp` `place_on_coast`, kierunek wody zapisany jako `rotation`), droga, 10 pracowników, ryzyko pożaru i zawalenia; rybacy najpierw budują łódź (16 dni), potem łódź płynie na najbliższe łowisko, łowi i wraca; połów do spichlerza albo na eksport; budynek mieści jeden ładunek, nadmiar przepada. Wzorzec z oryginału (S-008, eZeus `buildings/efishery.cpp`, `spriteData/fishery30.h` i nakładki, analiza bez kopiowania): cztery obrazy 118×67-99 px, po jednym na każde ułożenie wody (niska chata nad brzegiem), nakładki trzech stanów: budowa łodzi, łódź czeka, rozładunek połowu.

1. Plan 4 × 4 m na lądzie, woda od północy (`tools/blender/bo_fishery.py`): `boot.gd` obraca model północą do strony wody znalezionej przez rdzeń (`COAST_MODELS`, `water_turn`: N 0, E 3, S 2, W 1 ćwierci obrotu). Kamienne nabrzeże wzdłuż brzegu (do 0,45 m w dół), pomost z desek na palach 1,45 m nad wodę, chata rybaków z cegły suszonej pod tynkiem i strzechą (wiejska produkcja żywności, rozdz. 2), drzwi od południa z kamieniami do krawędzi działki, okno na morze i na zachód; donica przy nabrzeżu.
2. Model sięga nad wodę na północ do 1,6 m i w dół do lustra wody (0,3 m pod gruntem, `boot.gd`: kafle wody 0,15 kafla niżej): wyjątek `check_models.py` `WATER_SIDE` (0,8 kafla na północ, 0,25 w dół) i `Builder.water_north` (rekwizyty i ręczne wybrzuszenie mogą tam sięgać). Ten rząd jest zawsze wodą (reguła brzegu), więc nic na nim nie stoi.
3. Stany (`boot.gd` `fishery_slots` z pól `boat`, `boat_progress` i `output_loads` budynku; pola dodane w `gdext/src/bo_simulation.cpp`: `boat` 0 łódź w budowie, 1 przy przystani, 2 na połowie, `boat_progress` 0-1 budowy), jako przegrody (`b.store` z kodem ryb, bez przemalowania): przegroda 0 łódź na pochylni w 4 etapach (właściciel 2026-11-29: widać postęp budowy): 1 kozły z klinami, kil, dziobnica i tylnica, 2 wręgi z podpórkami, 3 poszycie dna i większości burt, 4 górne pasy do nadburcia; przegroda 3 drewno przywiezione na łódź, deski i bale w 4 warstwach na legarach, ubywa go z każdym etapem (4 warstwy na początku, 1 na końcu); przegroda 1 łódź przycumowana przy pomoście (maszt, reja opuszczona wzdłuż kadłuba, żagiel zwinięty na niej i przewiązany; właściciel 2026-11-29), kil 10 cm pod wodą, połowa burty nad wodą (właściciel 2026-11-29: siedziała za nisko; kadłub z poszyciem z dwóch stron, 32 przekroje, niebieski pas pod burtą z obu stron, kil ze stewami, dwie ławki, para wioseł, malowane oczy na dziobie według zdjęcia właściciela 2026-11-29: migdał w czarnym obrysie, ostry z tyłu, z ostrogą w dół od przodu, białko, morska tęczówka w czarnym pierścieniu ku dziobowi, czarna źrenica w jej górnej połowie, każda warstwa położona na krzywiźnie burty (`boat_eye`), zwój liny, cuma do pachołka), przegroda 2 trzy kosze ryb na pomoście, gdy czeka ładunek: każdy pełny, ryby w czterech warstwach, każda inaczej obrócona, wierzch ponad krawędzią (właściciel 2026-11-29: prawdziwe ryby, bezładnie); ryba (`real_fish`): tułów spłaszczony z boków, najgłębszy za głową, widlasta płetwa ogonowa, płetwa grzbietowa i odbytowa, ciemne oko z każdej strony, w koszu leży na boku, na ruszcie wisi głową w dół; łódź na połowie nie pokazuje żadnej z nich: płynie jako spacerujący rybak z własnym modelem (`fishery_boat`, `bo_fishery.fishing_boat`, `boot.gd` `BOAT_WALKERS`): kadłub dziobem w kierunku ruchu (`boat_heading`), maszt, szeroki żagiel na jednej rei (właściciel 2026-11-29), wybrzuszony wiatrem, z czerwonym pasem, szoty do rufy; żagiel rozwija się po wypłynięciu, pięć pasów od rei w dół w 2,5 s (etapy 0,91-0,99, `build` od 0,9 do 1, `sail_build`), potem pasy pełnieją i wiotczeją w porywach (pętla 3 s, grupy 1-5).
4. Praca w pętli (R-020, rozdz. 15): sieć z korkami suszona na trzech tyczkach wzdłuż wschodniej krawędzi kołysze się na wietrze (±7°, 4 s = 96 klatek). `b.loop_allow` = tyczki.
5. Historie (rozdz. 5, `BUILDING_STORIES`), na wschód od chaty: **wędzarnia** ruszt z rybami w dwóch rzędach nad żarem; **ołtarzyk Posejdona** (właściciel 2026-11-29: lepszy ołtarz i ryba, zwrócony do wody) ołtarz na północy podwórza, przy wodzie, licem na północ (po obrocie modelu do wody gracz widzi od strony wody meander i trójząb), na kamiennym schodku: cokół, trzon i gzyms z niebieskoszarego kamienia, marmurowa płyta, rogi w narożnikach, niebieski meander i namalowany trójząb na licu, żar na palenisku, ryba na brązowej misie, prążkowane muszle, hydria na libację, obok brązowy trójząb z poprzeczką i zadziorami na zębach (Posejdon uświęca łowisko, Z:153); **solarnia** (właściciel 2026-11-29: więcej detalu) dwie kamienne kadzie z dnem i ściankami, w solance ryby w różnych ułożeniach pod skorupą grubej soli; stół do patroszenia z trzema rybami, nożem i koszykiem wnętrzności; trzy amfory sosu rybnego oparte w drewnianym stojaku; kopiec soli z czerpakiem, worek soli.
6. Zdobienia i życie (rozdz. 2, wieś prosta): malowane oczy łodzi, donica, trawa; bez antefiksów (strzecha) i dóbr (`goods`).
7. Materiały (R-019): nabrzeże i kadzie `stone`, ołtarz `stone_cool` z `marble`, pomost, łodzie, tyczki, ruszt `wood`/`dark_wood`, pas na burcie `blue_paint`, oczy `plaster`, sieć i liny `rope`, korki `ochre`, ryby `fish`, kosze `hay`, solanka `oil`, sól `linen`, trójząb `bronze`, żar `flower_red`/`ochre`.
8. Budżet: z bliska 54-70 tys. trójkątów (limit 120 tys.), z daleka 3,4-4,5 tys. (limit 5 tys.); ruina 52-70 tys.
9. Zawalenie i pożar (rozdz. 13): każda historia ma ruinę (`fishery_<historia>_ruin`).
10. Zrzut: `screenshot.gd ... build_view=25` (trzy historie: łódź na pochylni, przy pomoście z koszami ryb, na połowie; na pokazowej łące bez wody łódź przycumowana leży pod trawą, w mieście na wodzie). W demo łowiska przy morzu (rzędy 48-49, woda od południa); test w `test_ui.gd`: model historii, północ do wody, stan łodzi z gry.
11. Kod przegród: element pokazywany według przegrody ma kod swojego towaru; kod 99 („dowolny”) przemalowuje element na kolor towaru w przegrodzie (widok z daleka spichlerza) i był błędem w koszach i łodzi łowiska (srebrnoniebieskie jak ryby) oraz w chudym mięsie na wózkach chat myśliwych; poprawione 2026-11-29.

## 26. Nabrzeże jeżowców (przyjęte 2026-11-29)

Mechanika bez zmian (Z:47-48, `docs/gameplay/04-zywnosc.md`, `data/production.json`, `data/building_stats.json`): 2×2 na prostym odcinku wybrzeża, na tym samym brzegu co ławice jeżowców (zbieracze brodzą, bez łodzi), droga, 10 pracowników, ryzyko pożaru i zawalenia; zbiór, oczyszczenie, spichlerz albo eksport; budynek mieści 5 ładunków. Wzorzec z oryginału (S-008, eZeus `spriteData/urchinQuay30.h` i nakładka rozładunku, analiza bez kopiowania): cztery obrazy 118×73-99 px, po jednym na ułożenie wody, nakładka rozładunku jeżowców.

1. Plan i obrót jak łowiska (rozdz. 25, pkt 1-2, ten sam moduł `tools/blender/bo_fishery.py`, `build_urchin`): ta sama chata i kamienne nabrzeże (`shore(jetty=False)`), zamiast pomostu kamienne schody w 4 stopniach do wody (x 3,0-3,7, do 0,95 m nad wodę) i tyczka z wiechą wskazująca drogę do ławic; `boot.gd` `COAST_MODELS`. Wyjątek nad wodą `WATER_SIDE` 0,5 kafla na północ, 0,25 w dół; `water_north` 1 m.
2. Stany (`boot.gd` `urchin_slots` z `output_loads`): po jednym koszu jeżowców na każdy czekający ładunek, do 5 (przegroda 0 ładunki 1-4, przegroda 1 piąty, kod jeżowców bez przemalowania). Kosze bez szyku (właściciel 2026-11-29: nagromadzenie w jednym miejscu, jak przy prawdziwej pracy): dwa pierwsze przy żurawiku, trzeci postawiony na nich i przechylony ku niższemu, czwarty obok, piąty dalej na nabrzeżu; kosz płytki z sitowia, jeżowce w 2-4 warstwach, każdy inaczej pełny.
3. Jeżowiec (`urchin`): spłaszczona kula z 5 żebrami, ciemnofioletowa, 18 kolców w trzech pierścieniach (cienkie trójboczne rurki, widoczne z każdej strony).
4. Podwórze: stół do otwierania jeżowców (4 połówki z pomarańczową ikrą, dwie misy ikry, nóż), balia wody morskiej, donica.
5. Praca w pętli (R-020, rozdz. 15): żurawik na nabrzeżu, ramię nad wodę; kosz jeżowców na kabłąku opuszcza się w 1,3 s, aż brzeg kosza jest 30 cm pod wodą (właściciel 2026-11-29: głębiej), przez 0,9 s jest szarpany w górę i w dół (płukanie, nakładka rozładunku z oryginału), wraca w 1,3 s; 4 s = 96 klatek. Kosz z kabłąkiem w grupie 1 (przesunięcie), lina w grupie 2: wydłuża się od ramienia w dół (skala wzdłuż osi względem ramienia), więc łączy ramię z koszem na całej drodze (właściciel 2026-11-29). `b.loop_allow` = słup żurawika, nabrzeże.
6. Historie (rozdz. 5, `BUILDING_STORIES`), na wschód od chaty: **ołtarzyk Posejdona** ten sam co w łowisku (Posejdon uświęca nabrzeże, Z:48); **skorupy** kopiec pokruszonych skorup z 48 wyczyszczonymi skorupami na wierzchu i trzy amfory ikry w soli; **gąbki** dziewięć gąbek (`sponge`) suszonych na sznurze między dwiema tyczkami i kosz gąbek z trzciny.
7. Zdobienia i życie (rozdz. 2, wieś prosta): donica, trawa; bez antefiksów i dóbr.
8. Materiały (R-019): nabrzeże i schody `stone`, żurawik i stół `wood`/`dark_wood`, kosze `thatch` (trzcina), jeżowce i skorupy `urchin`, ikra `orange_fruit`, misy `roof_tile`, nóż `iron`, gąbki `sponge`, liny `rope`, woda `water`, wiecha `cloth`.
9. Budżet: z bliska 45-67 tys. trójkątów (limit 120 tys.), z daleka 3,3-4,4 tys. (limit 5 tys.); ruina 48-70 tys. Każda historia ma ruinę (`urchin_quay_<historia>_ruin`).
10. Zrzut: `screenshot.gd ... build_view=26` (trzy historie z 1, 3 i 5 koszami, z daleka, ruiny). Demo stawia nabrzeże dopiero w dzielnicy przemysłowej (dzień `INDUSTRY`), po chwili testu, więc `test_ui.gd` sprawdza modele, pętlę, przegrody i wybór historii po id bez demo.

## 20. Kolizje i spis materiałów: jak dodać (przyjęte 2026-11-29)

Zasada właściciela: każdy budynek ma kolizje wszystkich swoich elementów i każdy materiał jest spisany. Pilnują tego kontrole eksportu (`tools/blender/models.py`) i `check_models.py`. Ten rozdział mówi, co zrobić przy budowie, żeby przeszły.

### Kolizje

Każdy spójny kawałek siatki musi dotykać (z tolerancją 4 cm) jednego z trzech rodzajów kolizji. Inaczej eksport przerywa się z listą części bez kolizji (`Builder.uncovered`).

| Co budujesz | Kolizja | Jak |
|---|---|---|
| Ściana, cokół, podłoga, płyta, na której coś stoi (balkon, portyk, wóz z workami) | bryła | `b.solid(nazwa, x0, y0, z0, x1, y1, z1, block=część)`; bryła stoi na ziemi albo na innej bryle (kontrola podparcia) |
| Rzecz przy budynku: dzban, worek, płot z desek, koło, snopek, donica, słupek | pudełko rekwizytu | `b.prop(nazwa, ...)` przed geometrią; pudełka rekwizytów nie nachodzą na siebie ani na bryły i każde dotyka czegoś, co stoi |
| Rzeczy gęste i drobne (kwiaty w rabacie, rośliny pola) | pudełko tam, gdzie się mieści | kępa bez miejsca na własne pudełko stoi w zasięgu pudełka sąsiada (`bo_garden.flower_bed`); rośliny pola i towar w przegrodach nie mają pudełek (rozdz. 14, 19) |
| Dach (dachówka, strzecha, gąsior, antefiksy) | punkty na połaciach | `tiled_roof`, `shed_roof` i `thatch_roof` rejestrują je same (`b.roof_points`); nie przebija ich ściana innej części ani rekwizyt; to, co stoi na dachu, dostaje własne punkty (komin: `_pot_points`) |
| Rzeźba, czasza, figura toczona albo lepiona (bez prostego pudełka) | bryła z własnych wierzchołków | `m = b.mark()` przed budową, `b.solid_since(nazwa, m, block=...)` po niej (fontanny) |
| Część ruchoma pętli pracy (rozdz. 15) | sprawdzana w ruchu | `bo_loop.check` co 1/8 s wobec pudełek i brył; własne podparcie (słup, studnia, belka z bloczkiem) w `b.loop_allow` |

Kolejność przy nowym elemencie:
1. Zarejestruj kolizję razem z geometrią, w tej samej funkcji (płot: `_fence` dodaje swoją bryłę; wóz: bryła skrzyni, pudełka kół i dyszla).
2. Wyeksportuj model: `blender -b --factory-startup --python tools/blender/models.py -- game/models <model>`.
3. Jeśli eksport zgłosi „pieces with no collision box”, uruchom `BO_AUDIT=2 ... -- <katalog> <model>`. Wypisze części bez kolizji z położeniem (x, y, z w metrach i wysokość), więc wiadomo, który element dodać.
4. Jeśli zgłosi „goes into” (rekwizyt w bryle, w innym rekwizycie albo w dachu; grupa pętli w czymś), to elementy nachodzą na siebie naprawdę. Przesuń element albo go zmniejsz; nie pomniejszaj pudełka poniżej geometrii. Tak znalazły się słupki pergoli w okapach i skrzynia w ścianie (B-032).
5. Dozwolone wyjątki: rusztowanie, towar i dobra (pokazuje je stan gry), woda, części pętli (mają własną kontrolę). Każdy inny wyjątek wymaga wpisu w tym przewodniku z uzasadnieniem.

### Materiał według rzeczy: dwie kontrole eksportu (B-036)

| Kontrola | Co sprawdza | Co zrobić, gdy pada |
|---|---|---|
| powłoka na czymś (`Builder.unlaid_coats`) | co najmniej połowa wierzchołków elementu z powłoki (`plaster`, `ochre`, `blue_paint`, `mortar`, `black_glaze`, `metal_paint`) leży do 4 cm od gruntu, elementu litego albo podpartej powłoki | element jest rzeczą, nie farbą: daj mu materiał rzeczy (deska `painted_wood`, terakota `roof_tile`, żar `embers`); jeśli to farba, przysuń ją do tego, na czym leży (oczy łodzi leżały 8 cm od burty) |
| materiał rzeczy na miejscu (`Builder._tag`, `only` w `bo_materials.py`) | każdy materiał rzeczy ma swój rodzaj: roślina (`flower_*`, `leaves`, `grass`), żywność, tkanina (`cloth`, `linen` i barwione), wełna, skóra, słoma (`hay`), trzcina (`thatch`), woda, wino, oliwa, ziarno, sól, ogień (`embers`), ziemia, gąbka; wolno go położyć tylko w funkcji z `@makes(<rodzaj>)`, w `with b.making(<rodzaj>)` albo w towarze, który z niego jest (`GOOD_DOMAINS` w `bo_materials.py`: runo to wełna, szynka na stoisku to żywność na słomie); wykrywa też tę samą klasę (sól z lnu, kosz z siana, runo z lnu) | jeśli funkcja naprawdę robi tę rzecz, oznacz ją `@makes(...)` (kilka linii w większej funkcji: `with b.making(...)`); jeśli nie, daj elementowi materiał tego, czym jest; `@makes` nad `@finishing` rejestruje funkcję właściwą, nie wspólne opakowanie |
| farba z drewna (`Builder.solid_paint`) | cienki element z drewna (otwarta powierzchnia albo cieńszy niż 3 mm), którego 90 % wierzchołków leży do 3 mm od innego elementu z innego materiału, to farba albo drobny detal | daj mu materiał powłoki albo materiał rzeczy (oczy zwierząt `dark_flesh`, nie drewno); cienka blacha z metalu jest prawdziwa (brązowa powieka) i nie jest sprawdzana |
| kontrakty funkcji (`paint_only`, `made_of`) | `_painted_band` przyjmuje tylko powłokę, `meander` powłokę albo kamień (płaskorzeźba), pas na amforze powłokę albo glinkę, wycinki szyldu stoiska tylko tkaninę | daj materiał powłoki (`black_glaze`, `red_paint`, `ochre`, `blue_paint`, `plaster`, `black_paint`) albo tkaniny; nowa funkcja, która maluje albo szyje, woła `A.paint_only` / `A.made_of` na początku |

`BO_AUDIT=1` wypisuje wyniki dla każdego modelu (`COATS`, `DOMAIN`, `FILMS`) bez zatrzymywania; `BO_AUDIT=2` z położeniem i odległością od podparcia. Dowód: `test_checks.py` (deska z farby bez podparcia, farba na murze, wzór na pasie tynku, zaprawa na gruncie; kwiat poza rośliną, kwiat w roślinie, placek w `making`, ryba w przegrodzie; drewniana drobina 1 mm na dzbanie, deska oparta o dzban; fryz z drewna w `_painted_band`). Próba na kodzie z przywróconymi błędami B-036 (71 z 73 złapanych): `docs/BLEDY.md` B-036. Audyt sprawdza oba widoki (z bliska i z daleka: `DOMAIN <model>_lod1`).

### Spis materiałów

Materiał to kolor palety z fizyką (R-019). Nowy materiał dodajemy w pięciu miejscach naraz; `check_models.py` zatrzymuje się, gdy któregoś brakuje albo coś się nie zgadza:
1. `tools/blender/bo_asset.py`, `PALETTE`: nazwa i kolor (sRGB), na końcu listy; paleta mieści 128 kolorów (`PALETTE_SIZE`, do 2026-11-29: 64).
2. `game/shaders/building.gdshader`, `PALETTE[n]`: ten sam kolor w tym samym miejscu, długość tablicy o 1 większa. Materiał, który się rwie i przepala (strzecha, płótno, siano, wełna), dostaje w `bo_materials.py` `tears=True`, a jego numer idzie do listy `soft` (pożar, zniszczenie; `check_models.py` porównuje obie).
3. Przeglądarka modeli (`scratchpad/hv3/index.html`): `PALETTE`, `uPalette[n]`, pętla i ograniczenie numeru koloru (B-029), lista `soft`.
4. `tools/blender/bo_materials.py`, `MATERIALS`: klasa, grubość w metrach, gęstość w kg/m³, czy jest powłoką, kształt słowami; wartości z tablic inżynierskich, `[ZAŁOŻENIE]` tam, gdzie wybieramy.
5. Spis materiałów w rozdz. 12 (tabela „Materiał, Klasa, Grubość, Gęstość, Powłoka”): wiersz z tymi samymi wartościami. Nowa klasa dostaje też wiersz w tabeli klas.

Potem zmiana palety w `docs/STYL-BUDOWLI.md` rozdz. 1 („Paleta: N kolorów”) i krótki wpis w `docs/DECYZJE.md`, jeśli materiał wprowadził właściciel.

## 28. Sad pomarańczy: chata sadowników i drzewo (przyjęte 2026-11-30)

Mechanika bez zmian (P:8, `docs/gameplay/04-zywnosc.md` „Pomarańcze”, `data/production.json`, `data/building_stats.json`): chata 2×2 przy drodze, 12 pracowników, ryzyko pożaru (bez zawalenia); sadownicy chodzą do drzew pomarańczowych (1×1 na łące, bez drogi), drzewo dojrzewa od ich wizyt (rdzeń `husbandry.cpp`, `OrchardState`, 0-100 %), zbiór w miesiącach 7-9 (L-132), chata mieści 5 ładunków. Wzorzec z oryginału (S-008, eZeus `buildings/egrowerslodge.cpp`, `eresourcebuilding.cpp`, `spriteData/orangeTendersLodge30.h`, analiza bez kopiowania): chata jeden obraz, nakładka pracy w pętli i obrazy czekających pomarańczy według liczby; drzewo sześć obrazów od nagiego do pełnego owoców (dojrzałość 0-5).

1. Chata (`tools/blender/bo_orchard.py`, `build`): plan 4 × 4 m, dom z cegły suszonej pod tynkiem i strzechą z tyłu (wiejska produkcja, rozdz. 2, jak chata myśliwych i łowisko), drzwi od południa do drogi (`boot.gd` `DOOR_TO_ROAD`), kamienie do krawędzi działki, okna na południe i wschód (wschodnie na środku ściany; południowe na środku odcinka między narożnikiem a drzwiami, dlatego drzwi przesunięte na wschód, x 1,5-2,3 m; właściciel 2026-11-30), bezmian i kosze winogron na wschód od ścieżki, drabina oparta o dom na zachód od drzwi (do drzew).
2. Stany (`boot.gd` `crate_slots("oranges", output_loads)`): skrzynia pomarańczy na każdy czekający ładunek, do 5, na zachód od ścieżki: dwie na ziemi, dwie postawione na nich lekko przesunięte, piąta dalej (przegroda 0 ładunki 1-4, przegroda 1 piąty). Skrzynia z listew (`lath`, nowy materiał: cienka deska 1,2 cm, bo `wood` pogrubia deski do 7 cm), słupki w narożach, dwie warstwy pomarańczy do krawędzi.
3. Praca w pętli (R-020, rozdz. 15): bezmian na słupie z ramieniem na wschód od ścieżki: belka na krótkiej linie, na krótszym ramieniu kosz pomarańczy na trzech linkach, na dłuższym kamień; belka kołysze się i uspokaja (4 s = 96 klatek, grupa 1 z linką). `b.loop_allow` = słup i ramię.
4. Historie (rozdz. 5, `BUILDING_STORIES`), na wschód od domu: **ołtarzyk Hery** (jej sad, P:21) kamienny ołtarz z marmurową płytą, brązowa misa z pomarańczami, wieniec z liści, żar; obok młode drzewko pomarańczowe w dużej donicy; **szkółka** ława z czterema sadzonkami w doniczkach, pęk palików, dzban wody, stołek z nożem do szczepienia; **wózek** ten sam dwukołowy wózek z burtami co u myśliwych (`bo_hunt.handcart`, właściciel 2026-11-30: „reużyć istniejące”), ustawiony z północy na południe, dyszle na południe (od zachodu stoi dom), na nim dwie skrzynie pomarańczy; stos trzech pustych skrzyń przy domu.
5. Drzewo (`orange_tree`, 1×1 kafel = 2 × 2 m): krótki pień z kory rozwidlony w trzy konary, niska gęsta korona z siedmiu brył liści (ciemniejszy odcień), wokół pnia okrągła misa wzruszonej ziemi, trawa. Owoce według dojrzałości (`boot.gd` `tree_slots(ripeness)`; `ripeness` nowe pole gdext z `OrchardState`): faza = zaokrąglona dojrzałość × 5; 0 bez owoców, 1 biały kwiat (70 kwiatków), 2 małe zielone (`orange_unripe`, nowy materiał), 3 zielone i pomarańczowe, 4 pomarańczowe, 5 dojrzałe (84 owoce) i pięć opadłych w trawie; owoce wysunięte z liści, żeby było je widać.
6. Zdobienia i życie (rozdz. 2, wieś prosta): drabina, donica przy ścieżce, trawa; bez antefiksów i dóbr.
7. Materiały (R-019): cokół i ścieżka `stone`, ściany `mudbrick` pod `plaster`, dach `thatch`, drzwi i okiennice `painted_wood`, skrzynie `lath`, pomarańcze `orange_fruit` i `orange_unripe`, kwiat `flower_white`, korona `leaves`, pień `bark`, bezmian `wood` z kamieniem `stone` i podziałką `iron`, kosz `thatch` (trzcina), ołtarz `stone`/`stone_cool`/`marble`, misa `bronze`, żar `embers`, doniczki `roof_tile` z ziemią `soil`, wózek `wood`/`dark_wood`; pełny spis w rozdz. 27.
8. Budżet: chata z bliska 47-56 tys. trójkątów (limit 120 tys.), z daleka 1,5-2,1 tys.; ruina 50-75 tys. Drzewo z bliska 27 tys., z daleka 2,5 tys. (chata obsługuje do około 28 drzew: owoce na drzewie mają 8 ścian, w skrzyniach 12).
9. Zawalenie i pożar (rozdz. 13): chata ma ruinę każdej historii (`orange_tenders_lodge_<historia>_ruin`); drzewo nie płonie i nie wali się (`data/building_stats.json`), więc nie ma ruiny.
10. Zrzut: `screenshot.gd ... build_view=27` (trzy historie z 1, 3 i 5 skrzyniami, z daleka, ruiny; rząd sześciu drzew w fazach 0-5). W demo Atlantydy chata i drzewa od dnia 1450; `test_ui.gd` sprawdza modele, pętlę, przegrody skrzyń i faz drzewa, drzwi do drogi.

## 29. Chata ogrodników, drzewo oliwne i winorośl (przyjęte 2026-11-30)

Mechanika bez zmian (Z:41-43, `docs/gameplay/04-zywnosc.md` „Sady”, `data/production.json`, `data/buildings.json`): chata 2×2 przy drodze, 12 pracowników, ryzyko pożaru; ogrodnik chodzi do drzew oliwnych i winorośli na łące (1×1, bez drogi), roślina dojrzewa od jego wizyt (`OrchardState`), zbiór oliwek w miesiącach 1-3, winogron w 10-12, chata mieści po 5 ładunków każdego (100 jednostek na ładunek). Wzorzec z oryginału (S-008, eZeus `buildings/egrowerslodge.cpp`, `eresourcebuilding.cpp`, analiza bez kopiowania): chata jeden obraz, nakładka pracy w pętli, czekające winogrona i oliwki osobno według liczby; drzewo oliwne i winorośl po sześć obrazów dojrzałości.

1. Chata (`tools/blender/bo_growers.py`): ten sam dom co chata sadowników (`bo_orchard.house`: cegła suszona pod tynkiem, strzecha, drzwi do drogi, drabina).
2. Stany (`boot.gd` `growers_slots(fruit_units)`): kosz z trzciny na każdy czekający ładunek, do 5 każdego: oliwki na zachód od ścieżki (kopiec czarnych oliwek z luźnymi na wierzchu; przegroda 0 ładunki 1-4, przegroda 1 piąty), winogrona na wschód (cztery kiście w koszu; przegrody 2 i 3), bez szyku.
3. Praca w pętli (R-020, rozdz. 15): w południowo-wschodnim rogu trójnóg z żerdzi, pod jego wierzchołkiem na trzech linkach sito z oliwkami i kilkoma liśćmi; sito zatacza mały krąg, potrząsane przy przesiewaniu (4 s = 96 klatek). `b.loop_allow` = trójnóg.
4. Historie (rozdz. 5), na północ od sita: **ołtarzyk Ateny** (oliwki, Z:120) kamienny ołtarz z marmurową płytą, brązowa sowa-statuetka (pójdźka jak na monetach ateńskich, bez pęczków na uszach; poprawiona 2026-11-30): okrągły cokolik, tułów jak jajo, złożone skrzydła nad krótkim ogonem, szeroka głowa wrośnięta w tułów, obwódki tarcz twarzowych, wykładane oczy patrzące przed siebie (biały marmur, czarna źrenica), surowe brwi, haczykowaty dziób, łuski piór na piersi, szpony na cokoliku, wieniec z liści oliwnych, amfora oliwy; **ołtarzyk Dionizosa** (winorośl, Z:122) ołtarz z brązowym kantarosem z winem, dwie kiście, bluszcz, tyrs z szyszką oparty o ołtarz, hydria wody do mieszania wina; **przycinanie** wieszak z trzema sierpami do przycinania, trzy wiązki pędów winorośli, stos polan oliwnych.
5. Drzewo oliwne (`olive_tree`, 1×1): dwa pnie skręcone wokół siebie, cztery konary, otwarta korona z dziesięciu poszarpanych kęp (`olive_leaves`, nowy materiał, szarozielone), misa ziemi. Oliwki według dojrzałości (`tree_slots(ripeness)`, jak drzewo pomarańczowe): 0 bez owoców, 1 kwiat, 2 małe zielone (`olive`), 3 zielone, 4 zielone i czarne, 5 czarne (`olive_ripe`, nowy materiał) i kilka opadłych.
6. Winorośl (`grapevine`, 1×1): kratownica z dwóch słupków i dwóch sznurów wzdłuż x, sękaty pień, dwa ramiona wzdłuż dolnego sznura, pędy do górnego, liście wzdłuż nich, pas wzruszonej ziemi. Kiście pod ramionami według dojrzałości: 0 bez, 1 kwiat, 2 małe zielone (`grape_unripe`, nowy materiał), 3 zielone, 4 zielone i fioletowe, 5 fioletowe (`grape`).
7. Materiały (R-019): jak chata sadowników (rozdz. 28 pkt 7), kosze i sito `thatch`, oliwki `olive`/`olive_ripe`, winogrona `grape`/`grape_unripe`, liście oliwki `olive_leaves`, winorośli `leaves`, sowa i kantaros `bronze`, oczy sowy `marble` i `black_marble`, wino `wine`, tyrs `wood` z szyszką `bark`, sierpy `iron`, pędy `bark`, kratownica `wood` i `rope`; pełny spis w rozdz. 27.
8. Budżet: chata z bliska 42-48 tys. trójkątów, z daleka 3,4-3,7 tys.; drzewo oliwne 23 tys. (z daleka 2,9 tys.), winorośl 24 tys. (2,1 tys.). Kiście z pojedynczych jagód w pierścieniach (z daleka jeden stożek); na winorośli 6 kiści.
9. Zawalenie i pożar: chata ma ruinę każdej historii; drzewo i winorośl nie płoną i nie walą się, bez ruiny.
10. Zrzut: `screenshot.gd ... build_view=28` (trzy historie z 1, 3 i 5 koszami każdego, z daleka, ruiny; rzędy drzew oliwnych i winorośli w fazach 0-5). W demo chata ogrodników i drzewa oliwne od dnia 48; `test_ui.gd` sprawdza modele, pętlę, przegrody, drzwi do drogi.

## 30. Tłocznia oliwy (przyjęte 2026-11-30)

Mechanika bez zmian (Z:55-56, `docs/gameplay/05-przemysl-praca.md`, `docs/gameplay/19-produkcja-i-logistyka-liczby.md`, `data/production.json`): budynek 2×2 przy drodze, 1 ładunek oliwek na 1 ładunek oliwy, 6 ładunków rocznie, mieści 3 ładunki oliwek; oliwa do eksportu lub magazynu; uświęca Atena. Wzorzec z oryginału (S-008, eZeus `buildings/eolivepress.cpp`, `eprocessingbuilding.cpp`, analiza bez kopiowania): budynek jeden obraz, nakładka pracy w pętli, czekający surowiec i wyrób osobno według liczby. Wzorzec rzeczywisty: tłocznia z kamiennym kołem (trapetum) i prasą belkową z obciążnikiem, worki z plecionki ułożone w stos.

1. Budynek (`tools/blender/bo_press.py`): hala z cegły suszonej pod tynkiem z dachówką brązową, drzwi do drogi, ścieżka z płyt; od wschodu wiata na słupach z dachem jednospadowym nad prasą; jej wysoka krawędź (1,88 m) chowa się pod okapem szczytu hali, który na narożnikach opada do ok. 2 m (właściciel 2026-11-30: „wiata wcina się w dach”).
2. Prasa pod wiatą: kamienny filar z kotwą belki, łoże prasy z rowkiem pełnym wyciśniętej oliwy, wylewka na wschód do kadzi pełnej oliwy (od strony kamery), stos worków z plecionki (`thatch`) z miazgą oliwek między nimi, deska i klocek; belka z kłody leży na klocku (wciśnięta 2 cm, styk liczy `_beam_drop`), na końcu lina i kamienny obciążnik.
3. Stany (`boot.gd` `press_slots(input_loads, output_loads)`): kosz oliwek na każdy czekający ładunek (do 3, `input_capacity`, przegroda 0) na zachód od ścieżki; amfora oliwy na każdy ładunek czekający na wozaka (przegroda 1, do 4). Rdzeń nie ogranicza wyrobów tłoczni (`storage_loads` 0); ponad 4 obraz zostaje przy 4 [ZAŁOŻENIE].
4. Praca w pętli (R-020, rozdz. 15; właściciel 2026-11-30: „niech obciążone drewno wyraźnie i mocno go naciska”): w kamiennej misie młyna oś z dwoma kamiennymi walcami (promień 0,2 m, szerokość 0,16 m, fazowane krawędzie) obiega słup raz na pętlę 8 s = 192 klatki; walce toczą się bez poślizgu, każdy obraca się na osi (grupy 5 i 6), żelazny krzyż na zewnętrznej ścianie pokazuje obrót. Pełny obrót na pętlę, bo shader wygładza ruch między ostatnią i pierwszą klatką: przy pół obrocie walce przeskakiwały o 180° (właściciel 2026-11-30: „animacja przerywa”). Prasa (`press_pose`, `press_matrices`, dwa cykle po 4 s w pętli): podniesiona belka spada na stos (0-0,2 pętli), obciążnik ściska go do 70% wysokości, worki rozpłaszczają się na boki (0,2-0,7, coraz wolniej), belkę nawija się w górę i układa stos od nowa (0,7-1). Grupy: 1 oś młyna, 5 i 6 walce, 2 belka, 3 stos z deską i klockiem, 4 lina z obciążnikiem wisząca pionowo z końca belki. `b.loop_allow` = młyn, belka, obciążnik, stos, filar.
5. Historie (rozdz. 5), w północno-wschodnim rogu: **kadzie** trzy okrągłe kamienne kadzie z oliwą i chochla (oliwa odstaje od wody); **pitosy** dwa pitosy i czerpak; **wytłoki** kopiec wytłoków, placki z wytłoków, pusty worek prasy.
6. Materiały (R-019): hala `mudbrick`, `plaster`, `roof_brown`; wiata, belka i słupy `wood`; filar, łoże, misa i kamienie młyna, kadzie `stone`; worki `thatch`; miazga i wytłoki `olive_ripe`, oliwki `olive`/`olive_ripe`; oliwa `oil`; lina `rope`; amfory i pitosy jak w spichlerzu; pełny spis w rozdz. 27.
7. Budżet: z bliska 69-84 tys. trójkątów, z daleka 3,6-4,1 tys., ruiny 38-52 tys.
8. Zawalenie i pożar: ruina każdej historii.
9. Zrzut: `screenshot.gd ... build_view=29` (trzy historie z 1/1, 2/3 i 3/4 oliwek i oliwy w trzech chwilach prasy: spadanie, docisk, nawijanie; z daleka, ruiny). W demo tłocznie od dnia 48; `test_ui.gd` sprawdza modele, pętlę, przegrody, drzwi do drogi.

## 31. Winiarnia (przyjęte 2026-11-30)

Mechanika bez zmian (Z:57, `docs/gameplay/05-przemysl-praca.md`, `docs/gameplay/19-produkcja-i-logistyka-liczby.md`, `data/production.json`): budynek 2×2 przy drodze, 12 pracowników, 1 ładunek winogron na 1 ładunek wina, 6 ładunków rocznie, mieści 3 ładunki winogron; wino do eksportu lub magazynu; uświęca Dionizos. Wzorzec z oryginału (S-008, eZeus `buildings/ewinery.cpp`, `eprocessingbuilding.cpp`, analiza bez kopiowania): budynek jeden obraz, nakładka pracy w pętli, czekający surowiec i wyrób osobno według liczby. Wzorzec rzeczywisty: winogrona deptane w podwyższonym kamiennym basenie (lenos), deptacze trzymają się lin z drążka nad nim, moszcz spływa rynną do kadzi w ziemi, fermentuje w dużych otwartych dzbanach mieszanych wiosłem.

1. Budynek (`tools/blender/bo_winery.py`): ta sama hala i wiata co w tłoczni oliwy (`bo_press.hall`, `lean_to`): cegła suszona pod tynkiem, brązowa dachówka, drzwi do drogi, okno na środku zachodniej ściany, wiata na wschód.
2. Pod wiatą: kamienny basen do deptania 1,1 × 0,9 m, rant 0,5 m, ściany 14 cm, wypełniony miazgą winogron z kiśćmi; nad nim drążek od ściany hali do słupa, z niego dwie liny z węzłami do trzymania; rynna przez południową ścianę basenu do okrągłej kadzi na moszcz zagłębionej w ziemi, moszcz na rynnie i w kadzi.
3. Przed halą: duży otwarty dzban fermentującego moszczu (0,72 m, trzy pierścienie na brzuścu) z wiosłem.
4. Stany (`boot.gd` `press_slots(input, output, "grapes", "wine")`, ta sama funkcja co w tłoczni): kosz winogron na każdy czekający ładunek (do 3, przegroda 0) na zachód od ścieżki; purpurowo malowana amfora wina na każdy ładunek czekający na wozaka (przegroda 1, do 4; rdzeń nie ogranicza wyrobów, powyżej 4 obraz zostaje przy 4 [ZAŁOŻENIE]).
5. Praca w pętli (R-020, rozdz. 15; 8 s = 192 klatki, pełne obroty, bez przeskoku na złączeniu): wiosło obiega dzban raz na pętlę (grupa 1); dwa ślady stóp z moszczem zapadają się w miazgę na przemian, dwa razy w pętli (grupy 2 i 3); liny kołyszą się na drążku (grupa 4). `b.loop_allow` = dzban, basen, miazga, drążek.
6. Historie (rozdz. 5), w południowo-wschodnim rogu: **dolia** cztery dzbany zakopane po bark z zapieczętowanymi pokrywami, czerpak; **rodzynki** kiście suszące się na trzcinowej macie na kozłach; **ołtarzyk Dionizosa** ołtarz z kantarosem i kiścią, bluszcz u stóp, dzban wina.
7. Materiały (R-019): hala jak w tłoczni; basen, rynna, kadź `stone`; miazga, kiście i rodzynki `grape`; moszcz i wino `wine`; dzbany i amfory `roof_tile` (terakota), pas amfor wina `purple_clay`; drążek, słup, wiosło `wood`; liny `rope`; mata `thatch`; pełny spis w rozdz. 27.
8. Budżet: z bliska 52-61 tys. trójkątów, z daleka 3,5 tys., ruiny ok. 38 tys.
9. Zawalenie i pożar: ruina każdej historii.
10. Zrzut: `screenshot.gd ... build_view=30` (trzy historie z 1/1, 2/3 i 3/4 winogron i wina w trzech chwilach pętli, z daleka, ruiny). `test_ui.gd` sprawdza modele, pętlę, przegrody, drzwi do drogi.

## 32. Zgrzeblarnia i owca (przyjęte 2026-11-30)

Mechanika bez zmian (Z:45, `docs/gameplay/04-zywnosc.md` „Owce i Carding Shed”, `docs/gameplay/19-produkcja-i-logistyka-liczby.md`, `data/production.json`, `data/buildings.json`): zgrzeblarnia 2×2 przy drodze, 8 pracowników, ryzyko pożaru; owce (do 8) stawiane na łące po zgrzeblarni, każda daje ładunek runa raz w roku (pierwszy po 6 miesiącach); pasterz idzie do gotowej owcy i ją strzyże; zgrzeblarnia mieści 5 ładunków, wóz wiezie je do magazynu; uświęca Atena. Wzorzec z oryginału (S-008, eZeus `buildings/ecardingshed.cpp`, `eresourcebuilding.cpp`, `characters/esheep.cpp`, analiza bez kopiowania): zgrzeblarnia jeden obraz z nakładką pracy, runo czekające według liczby; owca ostrzyżona albo w pełnym runie. Wzorzec rzeczywisty: strzyżenie żelaznymi nożycami sprężynowymi, mycie, czesanie runa dwiema deskami z zębami (zgrzebłami), przędzenie, farbowanie, tkanie.

1. Zgrzeblarnia (`tools/blender/bo_carding.py`): z tyłu niski magazyn wełny z cegły suszonej pod tynkiem i strzechą (rolnictwo i hodowla, rozdz. 2), drzwi do drogi, okno na środku zachodniej ściany, ścieżka z płyt.
2. Na wschód zagroda z plecionek (kołki co 0,3 m, siedem rzędów prętów przeplatanych, przerwa na podwórze); w niej owca przywiązana do słupka, w połowie ostrzyżona, kupka ostrzyżonego runa; przy jej boku nożyce sprężynowe (łuk z tyłu, dwa ostrza).
3. Z przodu, na wschód od ścieżki, ława do czesania: kupka umytego runa, dolne zgrzebło z kosmykiem na zębach, górne zgrzebło na nim, kosz z rolkami wyczesanej wełny.
4. Stany (`boot.gd` `crate_slots("fleece", output_loads)`, jak skrzynie w sadzie): bela runa na każdy ładunek czekający na wóz, do 5 (przegroda 0 ładunki 1-4, przegroda 1 piąty, położony na czterech), na zachód od ścieżki.
5. Praca w pętli (R-020, rozdz. 15; 4 s = 96 klatek): ostrze nożyc zamyka się dwa razy (grupa 1), górne zgrzebło jeździ tam i z powrotem po dolnym (grupa 2). `b.loop_allow` = nożyce, owca, ława.
6. Historie (rozdz. 5), w południowo-wschodnim rogu: **farbiarnia** dwie kadzie barwnika (czerwony i niebieski) i motki farbowanej wełny na drągu na dwóch słupkach; **krosno** krosno pionowe z ciężarkami i zaczętą tkaniną (`D.loom`; dostało widok z daleka: słupy, wał, tkanina, dotąd z daleka nie miało żadnej bryły); **ołtarzyk Ateny** ołtarz z brązową sową (`GR.owl`).
7. Owca (`sheep`, osobny obiekt na jednym kafelku łąki; rozmiar „m” w `data/building_stats.json` czytany jako 1×1, `bo_asset.footprint`, `check_models.py`): tułów z runa jak beczka, płaski grzbiet, głęboki brzuch, w drobnych lokach coraz pełniejszych w miarę wzrostu; smukłe brązowe nogi (`hide`), przednie proste z kolanem, tylne zgięte w stawie skokowym, na rozdwojonych ciemnych racicach (`horn`); wełniana szyja do długiej brązowej twarzy (`hide`) z garbatym nosem, ciemnym pyskiem (`dark_flesh`) i czubem wełny na czole, uszy odstające na boki, ciemne oczy (`dark_flesh`); długi wełniany ogon zwisający w dół (właściciel 2026-11-30: „popraw model owcy”; wcześniej nogi jak kłody z korą). Runo w trzech stanach według wzrostu od strzyżenia (nowe pole gdext `fleece` 0-1 z `AnimalState.days_to_ready`, rok 192 dni; `boot.gd` `sheep_slots`: poniżej 1/3 ostrzyżona, poniżej 3/4 podrośnięta, potem pełna; przegroda 0, stan liczony od zera jak faza drzewa). Pętla 4 s: owca skubie trawę, głowa w dół, kęs, w górę (grupa 1). Część pętli nie może mieć przegrody stanu (obie siedzą w UV2.x): od stanu zależą tylko tułów i ogonek, nogi i głowa są wspólne. Spacer i obrót (właściciel 2026-11-30: „losowy obrót oraz spacer owcy po identyfikatorze”; `boot.gd` `sheep_pose`, tylko obraz, bez wpływu na symulację): z identyfikatora dwa miejsca skubania do 0,35 kafla od środka kafla i cykl 18-30 s; owca skubie w jednym (40 % cyklu), przechodzi do drugiego (10 %), skubie, wraca; głowa w stronę ostatniego przejścia. `test_ui.gd` sprawdza powtarzalność, zasięg, różne kierunki i przejście.
8. Materiały (R-019): magazyn jak chata sadowników; plecionki, ława, zgrzebła, słupki `wood`; runo, bele, rolki, tułów owcy `wool`; twarz i uszy `hide`; racice `horn`; oczy `dark_flesh`; nożyce `iron`; liny `rope`; kosz i mata `thatch`; kadzie `roof_tile` z barwnikiem; tkanina `cloth`; pełny spis w rozdz. 27.
9. Budżet: zgrzeblarnia z bliska 31-32 tys. trójkątów, z daleka 2,1 tys., ruiny ok. 36 tys.; owca 3,4 tys. (z daleka 0,9 tys.).
10. Zawalenie i pożar: ruina każdej historii zgrzeblarni; owca nie płonie i się nie wali, bez ruiny.
11. Zrzut: `screenshot.gd ... build_view=31` (trzy historie z 1, 3 i 5 belami, z daleka, ruiny; owce ostrzyżona, podrośnięta, pełna z bliska i z daleka). `test_ui.gd` sprawdza modele, pętle, `sheep_slots`, drzwi do drogi.

## 33. Mleczarnia i koza (przyjęte 2026-11-30)

Mechanika bez zmian (Z:44, `docs/gameplay/04-zywnosc.md` „Kozy i Dairy”, `data/production.json`, `data/buildings.json`): mleczarnia 2×2 przy drodze, 8 pracowników, ryzyko pożaru; kozy (do 8) stawiane na łące po mleczarni, każda daje ładunek sera raz w roku (pierwszy po 6 miesiącach); kozopas idzie do gotowej kozy i ją doi; mleczarnia mieści 5 ładunków, wóz wiezie je do spichlerza; brak boga uświęcającego. Wzorzec z oryginału (S-008, eZeus `buildings/edairy.cpp`, `eresourcebuilding.cpp`, `characters/egoat.cpp`, analiza bez kopiowania): mleczarnia jeden obraz z nakładką pracy, ser czekający według liczby; koza pasąca się. Wzorzec rzeczywisty: dojenie do skopka, mleko grzane w kotle i ścinane sokiem figowym lub podpuszczką, skrzep w wiklinowych koszykach do odcieknięcia, sery solone i suszone na regałach w chłodnej izbie.

1. Mleczarnia (`tools/blender/bo_dairy.py`): z tyłu niska chłodna izba serowni z kamienia polnego (`_room` z `part="stone"`) pod strzechą (rolnictwo i hodowla, rozdz. 2), drzwi do drogi, okno na środku zachodniej ściany, ścieżka z płyt.
2. Na wschód zagroda z plecionek (`bo_carding.hurdles`, wspólne ze zgrzeblarnią); w niej koza przywiązana do drabinki z sianem, pod jej wymieniem skopek z klepek z dwiema obręczami i mlekiem, za nią trójnożny stołek dojarza.
3. Z przodu, na wschód od ścieżki, kocioł z brązu na trzech kamieniach nad ogniem (żar, polana), w nim mleko i mieszadło; obok stół spadający ku wylewce z czterema wiklinowymi koszykami skrzepu, pod wylewką misa na serwatkę.
4. Stany (`boot.gd` `crate_slots("cheese", output_loads)`, jak bele w zgrzeblarni): na zachód od ścieżki regał z dwiema półkami, para krążków sera na słomie na każdy ładunek czekający na wóz, do 5 (przegroda 0 ładunki 1-4 na dolnej półce, przegroda 1 piąty na górnej).
5. Praca w pętli (R-020, rozdz. 15; 4 s = 96 klatek): koza w zagrodzie skubie siano z drabinki, głowa dwa razy w dół (grupa 1), mieszadło obiega kocioł raz (grupa 2). `b.loop_allow` = koza, drabinka, kocioł.
6. Historie (rozdz. 5), w południowo-wschodnim rogu: **twaróg** trzy płócienne worki ze skrzepem na drągu na dwóch słupkach nad cebrem z serwatką; **ołtarzyk Pana** ołtarz (`GR._altar`) z fletnią z siedmiu trzcin, miską mleka i gałęzią sosny u stóp; **koźlęta** niska zagroda z plecionek (0,6 m) z dwojgiem koźląt (koza w skali 0,6) przy korycie z sianem.
7. Koza (`goat`, osobny obiekt na jednym kafelku łąki, rozmiar „m” jak owca): krępy tułów jak beczka z krótkiej ciemnobrązowej sierści (`goat_hair`, odcień według sztuki), głęboki w piersi, kłąb wyżej od zadu; krótkie nogi (grzbiet na 0,6 m), ciemniejsze poniżej kolana, tylne zgięte w stawie skokowym, na rozdwojonych racicach (`horn`); gruba szyja w górę, głowa z prostym nosem i ciemnym pyskiem (`dark_flesh`), rogi z ciemienia łukiem w górę i do tyłu nad szyję (`horn`, z daleka dwie proste), czarna bródka pod brodą, uszy na boki, ciemne oczy (`dark_flesh`), krótki ogonek zadarty (właściciel 2026-11-30: „popraw jeszcze kozę”; wcześniej jasna i smukła jak sarna, nogi jak kłody z korą, siatka tułowia za rzadka, przez co światło kładło się pasami). Wymię w dwóch stanach według czasu od dojenia (pole gdext `fleece`, to samo `AnimalState.days_to_ready` co u owcy; `boot.gd` `goat_slots`: poniżej połowy roku wydojona, potem pełne wymię; przegroda 0). Pętla 4 s: głowa w dół do trawy, kęs, w górę (grupa 1). Od stanu zależy tylko wymię (przegroda i pętla siedzą w UV2.x). Spacer i obrót jak owca (`boot.gd` `sheep_pose`, z identyfikatora, tylko obraz).
8. Materiały (R-019): izba `stone` pod `thatch`; plecionki, drabinka, stołek, stół, regał, mieszadło, słupki `wood`; siano `hay`; mleko `milk` (nowy materiał: mleko kozie w skopku, kotle, misce i cebrze; ciecz, 1030 kg/m³); kocioł `bronze` na kamieniach `stone` nad `embers`; skopek `wood` z obręczami `iron`; koszyki `thatch`; skrzep i krążki `cheese` na `straw`; worki `linen`; misa serwatki `roof_tile`; fletnia `thatch` z wiązaniem `rope`; gałąź sosny `leaves`; koza `hide`, `horn`, `dark_flesh`; pełny spis w rozdz. 27.
9. Budżet i kontrole: `check_models.py` i `check_lod_fit.py` bez naruszeń (367 modeli).
10. Zawalenie i pożar: ruina każdej historii mleczarni; koza nie płonie i się nie wali, bez ruiny.
11. Zrzut: `screenshot.gd ... build_view=32` (trzy historie z 1, 3 i 5 parami serów, z daleka, ruiny; kozy wydojona i pełna z bliska i z daleka). `test_ui.gd` sprawdza modele, pętle, `goat_slots`, drzwi do drogi.

## 34. Zagroda bydła i bydło (przyjęte 2026-11-30)

Mechanika bez zmian (dodatek, P:7, P:22; `data/production.json`, `data/building_stats.json`, `data/buildings.json`): zagroda 4×4 przy drodze, 25 pracowników, ryzyko pożaru i zawalenia; bydło (do 8: siedem krów i byk) stawiane na łące po zagrodzie; sztuka daje 2 ładunki mięsa w wieku roku, na jej miejsce rodzi się cielę; pierwsza sztuka zagrody (najniższy id) to byk, nie idzie na ubój i odpędza wilki (`husbandry.cpp`, `wolves.cpp`); zagroda mieści 5 ładunków, wóz wiezie je do spichlerza; uświęca Hera. Wzorzec z oryginału (S-008, eZeus `buildings/ecorral.cpp`, `characters/ecattle.cpp`, analiza bez kopiowania): zagroda jeden obraz z oborą i wybiegiem, mięso czekające według liczby; bydło pasące się, byk wśród krów. Wzorzec rzeczywisty: drobne bydło bez garbu, 1,1-1,2 m w kłębie, obora z cegły mułowej pod strzechą, wybieg z żerdzi, siano w żłobie, kamienne koryto, mięso w cieniu, radło i jarzmo dla wołów.

1. Zagroda (`tools/blender/bo_corral.py`, 8 × 8 m): z tyłu obora z cegły mułowej (`_room`) pod strzechą (rolnictwo i hodowla, rozdz. 2), szerokie drzwi (1,4 m) do drogi, okno na środku zachodniej ściany, ścieżka z dwóch rzędów płyt.
2. Na wschód wybieg z żerdzi (`rails`: słupy co 1,1 m, dwie żerdzie na 0,55 i 1,05 m, przerwa na bramę od frontu); w nim ruda krowa przy żłobie z sianem na wschodnich żerdziach (skrzynia na czterech nogach, drabinka z listew nad nią) i kamienne koryto z wodą przy południowych żerdziach.
3. Przed wybiegiem, na wschód od ścieżki, stóg siana na tyczce (stożek na szerokiej podstawie, wierzch przewiązany liną, koniec tyczki nad nim).
4. Stany (`boot.gd` `crate_slots("meat", output_loads)`, jak sery w mleczarni): na zachód od ścieżki wiata z dachówki na czterech słupach, belka między tylnymi słupami, pod nią udziec wołowiny na sznurze na każdy ładunek czekający na wóz, do 5 (przegroda 0 ładunki 1-4, przegroda 1 piąty).
5. Praca w pętli (R-020, rozdz. 15; 4 s = 96 klatek): krowa wyciąga siano z drabinki, szyja w dół (grupa 1), głowa odgięta w potylicy (grupa 3), dwa razy na pętlę; ogon macha (grupa 2). `b.loop_allow` = krowa, żłób.
6. Historie (rozdz. 5), w południowo-wschodnim rogu: **ołtarzyk Hery** ołtarz (`GR._altar`) z glinianą krówką (`orange_clay`), misą i trzema granatami u stóp; **cielę** krowa płowa z cielęciem (bydło w skali 0,55, bez rogów) przy boku; **jarzmo** radło z żelaznym lemieszem na boku i jarzmo z dwoma łukami na dwóch kamieniach, zwój liny.
7. Bydło (`cattle`, osobny obiekt na jednym kafelku łąki, rozmiar „m” jak owca; `cattle_<maść>`: `brown`, `black`, `fawn`, `bull`): krępy, głęboki tułów jak beczka z krótkiej sierści, kłąb ok. 1,1 m, prosty grzbiet; nogi jedną gładką rurą przez stawy (przednie z kolanem, tylne zgięte w stawie skokowym, grube u góry, smukłe nadpęcie), na rozdwojonych racicach (`horn`); szyja w górę do potylicy, podgardle; długa głowa z szerokim czołem, szeroki ciemny pysk (`dark_flesh`), ciemne oczy, uszy na boki; rogi gładko zwężające się: u krowy na boki i łukiem w górę, u byka krótkie i grube; długi ogon do stawu skokowego z ciemnym chwostem; u krowy wymię z czterema strzykami (`hide`). Byk: szerszy, kłąb mięśni nad łopatkami, krótsza i grubsza szyja, maść czarna, bez wymienia. Maść krowy z identyfikatora (`BUILDING_STORIES["cattle"]`), byk z pola gdext `bull` (pierwsza sztuka swojej zagrody według id, jak w `husbandry.cpp`; `boot.gd` `_model_name(..., bull)`). Wnioski z owcy i kozy: nogi bez `b.log` (to belka z korą), gęsta siatka tułowia (20 × 30), kolor sierści osobnym materiałem palety (`cattle_brown`, `cattle_black`, `cattle_fawn`; odcień zmienia jasność tylko o ±16 %). Pętla 4 s: szyja w dół (grupa 1), głowa odgięta w potylicy tak, że pysk sięga trawy (grupa 3), kęs, w górę; ogon macha (grupa 2). Bez stanów. Spacer i obrót jak owca (`boot.gd` `sheep_pose`, z identyfikatora, tylko obraz).
8. Materiały (R-019): obora `mudbrick` pod `thatch`; żerdzie, słupy, żłób, wiata, belka, radło, jarzmo `wood`; siano `hay`; koryto `stone` z `water`; udźce `meat` na sznurach `rope`; dach wiaty `roof_tile`; krówka `orange_clay`; misa `roof_tile`; granaty `flower_red`; lemiesz `iron`; bydło `cattle_brown`, `cattle_black`, `cattle_fawn` (nowe materiały: krótka sierść, miękki, 900 kg/m³), wymię `hide`, racice i rogi `horn`, pysk i oczy `dark_flesh`; pełny spis w rozdz. 27.
9. Budżet i kontrole: `check_models.py` i `check_lod_fit.py` bez naruszeń; widok z daleka żerdzi ma obie żerdzie (z jedną brakowało ok. 1 m² obrysu).
10. Zawalenie i pożar: ruina każdej historii zagrody; bydło nie płonie i się nie wali, bez ruiny.
11. Zrzut: `screenshot.gd ... build_view=33` (trzy historie z 1, 3 i 5 udźcami, z daleka, ruiny; bydło w trzech maściach i byk z bliska i z daleka). `test_ui.gd` sprawdza modele, pętle, maści z identyfikatora, model byka, drzwi do drogi.

## 27. Spis materiałów budynków (przyjęte 2026-11-29)

Zasada właściciela: każdy budynek ma spisane materiały. Tabela poniżej ma wiersz na budynek z każdym materiałem, którego używają jego modele z bliska (wszystkie historie), odczytanym z palety w plikach `game/models/*.glb`. `check_models.py` porównuje ją z modelami i pada przy różnicy; po zmianie modelu tabelę odświeża `python3 tools/checks/check_models.py . --write-materials`. Rozdziały kategorii opisują, z czego są poszczególne elementy; ta tabela jest pełnym spisem.

<!-- materials:begin -->
| Budynek | Materiały (z modeli z bliska, wszystkie historie) |
|---|---|
| `arms_vendor_stall` | `bark`, `black_cloth`, `bronze`, `bronze_cloth`, `cloth`, `dark_cloth`, `dark_wood`, `end_grain`, `flower_red`, `flower_yellow`, `hide`, `iron`, `leaves`, `linen`, `metal_paint`, `purple_cloth`, `roof_tile`, `rope`, `saffron_cloth`, `scarlet_cloth`, `sky_cloth`, `wood` |
| `boar_hunters_lodge` | `bark`, `dark_flesh`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hay`, `hide`, `horn`, `iron`, `leaves`, `marble`, `meat`, `mortar`, `mudbrick`, `painted_wood`, `painted_wood_ochre`, `plaster`, `pork`, `roof_tile`, `rope`, `stone`, `thatch`, `water`, `wood` |
| `carding_shed` | `bark`, `black_marble`, `bronze`, `cloth`, `dark_flesh`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hide`, `horn`, `iron`, `leaves`, `linen`, `marble`, `mortar`, `mudbrick`, `painted_wood`, `plaster`, `purple_cloth`, `roof_tile`, `rope`, `saffron_cloth`, `sage_cloth`, `sky_cloth`, `stone`, `stone_cool`, `thatch`, `water`, `wine`, `wood`, `wool` |
| `carrot_farm` | `bark`, `brick`, `carrot`, `cloth`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hay`, `iron`, `leaves`, `linen`, `mortar`, `mudbrick`, `ochre`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `sky_cloth`, `soil`, `stone`, `thatch`, `water`, `wood` |
| `cattle` | `cattle_black`, `cattle_brown`, `cattle_fawn`, `dark_flesh`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hide`, `horn`, `leaves` |
| `common_agora` | `green_stone`, `porphyry`, `rose_stone`, `stone`, `stone_cool`, `teal_stone` |
| `common_housing` | `bark`, `black_glaze`, `blue_paint`, `bronze`, `carrot`, `cloth`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grape`, `grass`, `hide`, `iron`, `leaves`, `linen`, `mortar`, `mudbrick`, `ochre`, `oil`, `olive`, `onion`, `painted_wood`, `painted_wood_ochre`, `plaster`, `purple_cloth`, `red_paint`, `roof_tile`, `rope`, `saffron_cloth`, `sage_cloth`, `sky_cloth`, `soil`, `stone`, `thatch`, `water`, `wine`, `wood`, `wool` |
| `corral` | `bark`, `cattle_black`, `cattle_brown`, `cattle_fawn`, `dark_flesh`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hay`, `hide`, `horn`, `iron`, `leaves`, `marble`, `meat`, `mortar`, `mudbrick`, `orange_clay`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `stone`, `stone_cool`, `water`, `wood` |
| `dairy` | `bark`, `bronze`, `cheese`, `dark_flesh`, `dark_wood`, `embers`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `goat_hair`, `grass`, `hay`, `hide`, `horn`, `iron`, `leaves`, `linen`, `marble`, `milk`, `mortar`, `painted_wood`, `painted_wood_ochre`, `roof_tile`, `rope`, `stone`, `stone_cool`, `straw`, `thatch`, `wood` |
| `fishery` | `bark`, `black_glaze`, `black_paint`, `blue_paint`, `bronze`, `cloth`, `dark_flesh`, `dark_wood`, `embers`, `end_grain`, `fish`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `iron`, `leaves`, `linen`, `marble`, `meat`, `mortar`, `mudbrick`, `ochre`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `salt`, `stone`, `stone_cool`, `thatch`, `water`, `wood` |
| `fleece_vendor_stall` | `cloth`, `dark_cloth`, `dark_wood`, `flower_red`, `flower_yellow`, `leaves`, `linen`, `purple_cloth`, `roof_tile`, `rope`, `saffron_cloth`, `sage_cloth`, `scarlet_cloth`, `sky_cloth`, `wood`, `wool` |
| `food_vendor_stall` | `carrot`, `cheese`, `cloth`, `dark_cloth`, `dark_wood`, `fish`, `flower_ochre`, `flower_yellow`, `grain`, `leaves`, `linen`, `meat`, `onion`, `orange_fruit`, `pork`, `purple_cloth`, `roof_tile`, `rope`, `saffron_cloth`, `sage_cloth`, `scarlet_cloth`, `sky_cloth`, `straw`, `wheat_cloth`, `wood` |
| `fountain` | `bark`, `black_glaze`, `black_marble`, `blue_paint`, `bronze`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `leaves`, `marble`, `mortar`, `ochre`, `roof_tile`, `rose_stone`, `stone`, `stone_cool`, `teal_stone`, `water`, `wood` |
| `goat` | `dark_flesh`, `flower_white`, `flower_yellow`, `goat_hair`, `grass`, `hide`, `horn`, `leaves` |
| `granary` | `bark`, `black_glaze`, `carrot`, `cheese`, `dark_wood`, `end_grain`, `fish`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grain`, `grass`, `iron`, `leaves`, `linen`, `meat`, `mortar`, `mudbrick`, `ochre`, `onion`, `orange_fruit`, `painted_wood`, `painted_wood_ochre`, `plaster`, `pork`, `roof_patina`, `roof_tile`, `rope`, `stone`, `straw`, `urchin`, `water`, `wood` |
| `grand_agora` | `green_stone`, `porphyry`, `rose_stone`, `stone`, `stone_cool`, `teal_stone` |
| `grapevine` | `bark`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grape`, `grape_unripe`, `grass`, `leaves`, `rope`, `soil`, `wood` |
| `growers_lodge` | `bark`, `black_glaze`, `black_marble`, `bronze`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grape`, `grass`, `iron`, `leaves`, `marble`, `mortar`, `mudbrick`, `ochre`, `oil`, `olive`, `olive_leaves`, `olive_ripe`, `painted_wood`, `painted_wood_ochre`, `plaster`, `red_paint`, `roof_tile`, `rope`, `stone`, `stone_cool`, `thatch`, `water`, `wine`, `wood` |
| `horse_trainer_stall` | `cloth`, `dark_cloth`, `dark_wood`, `flower_white`, `flower_yellow`, `hay`, `hide`, `leaves`, `linen`, `purple_cloth`, `roof_tile`, `rope`, `saffron_cloth`, `scarlet_cloth`, `sky_cloth`, `water`, `wood` |
| `hunting_lodge` | `bark`, `dark_flesh`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hay`, `hide`, `horn`, `iron`, `leaves`, `meat`, `mortar`, `mudbrick`, `painted_wood`, `painted_wood_ochre`, `plaster`, `pork`, `roof_tile`, `rope`, `stone`, `thatch`, `water`, `wood`, `wool` |
| `infirmary` | `bark`, `black_glaze`, `bronze`, `cheese`, `cloth`, `dark_wood`, `embers`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grape`, `grass`, `hay`, `iron`, `leaves`, `linen`, `marble`, `mortar`, `ochre`, `orange_clay`, `painted_wood`, `painted_wood_ochre`, `roof_slate`, `roof_tile`, `rope`, `sky_cloth`, `stone`, `stone_cool`, `water`, `wood` |
| `maintenance_office` | `bark`, `black_glaze`, `cloth`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hide`, `iron`, `leaves`, `mortar`, `ochre`, `oil`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_slate`, `roof_tile`, `rope`, `sandstone`, `stone`, `stone_cool`, `water`, `wood` |
| `observatory` | `bark`, `bronze`, `dark_wood`, `end_grain`, `marble`, `stone`, `wood` |
| `oil_vendor_stall` | `black_cloth`, `black_glaze`, `bronze_cloth`, `cloth`, `dark_cloth`, `dark_wood`, `flower_white`, `flower_yellow`, `green_olive`, `leaf_cloth`, `leaves`, `linen`, `oil`, `orange_clay`, `purple_cloth`, `roof_tile`, `saffron_cloth`, `scarlet_cloth`, `sky_cloth`, `wood` |
| `olive_press` | `bark`, `black_glaze`, `bronze`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `iron`, `leaves`, `mortar`, `mudbrick`, `oil`, `olive`, `olive_ripe`, `painted_wood`, `plaster`, `red_paint`, `roof_brown`, `roof_tile`, `rope`, `stone`, `thatch`, `wood` |
| `olive_tree` | `bark`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `leaves`, `olive`, `olive_leaves`, `olive_ripe`, `soil`, `wood` |
| `onion_farm` | `bark`, `brick`, `cloth`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hay`, `iron`, `leaves`, `linen`, `mortar`, `mudbrick`, `ochre`, `onion`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `sky_cloth`, `soil`, `stone`, `thatch`, `water`, `wood` |
| `orange_tenders_lodge` | `bark`, `black_glaze`, `bronze`, `dark_wood`, `embers`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `iron`, `lath`, `leaves`, `marble`, `mortar`, `mudbrick`, `ochre`, `orange_fruit`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `soil`, `stone`, `stone_cool`, `thatch`, `water`, `wood` |
| `orange_tree` | `bark`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `leaves`, `orange_fruit`, `orange_unripe`, `soil`, `wood` |
| `roadblock` | `bark`, `cloth`, `end_grain`, `iron`, `ochre`, `rope`, `stone`, `wood` |
| `sheep` | `dark_flesh`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `hide`, `horn`, `leaves`, `wool` |
| `storehouse` | `bark`, `black_glaze`, `black_marble`, `bronze`, `cloth`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grain`, `grape`, `grass`, `iron`, `leaves`, `linen`, `marble`, `mortar`, `mudbrick`, `ochre`, `oil`, `olive`, `orichalc`, `painted_wood`, `painted_wood_ochre`, `plaster`, `purple_clay`, `roof_patina`, `roof_tile`, `rope`, `stone`, `water`, `wine`, `wood`, `wool` |
| `urchin_quay` | `bark`, `black_glaze`, `blue_paint`, `bronze`, `cloth`, `dark_flesh`, `dark_wood`, `embers`, `end_grain`, `fish`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `iron`, `leaves`, `marble`, `mortar`, `mudbrick`, `ochre`, `oil`, `orange_fruit`, `painted_wood`, `painted_wood_ochre`, `plaster`, `red_paint`, `roof_tile`, `rope`, `sponge`, `stone`, `stone_cool`, `thatch`, `urchin`, `water`, `wood` |
| `watchpost` | `bark`, `black_glaze`, `bronze`, `cloth`, `dark_wood`, `embers`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grass`, `iron`, `leaves`, `mortar`, `ochre`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_slate`, `roof_tile`, `stone`, `stone_cool`, `water`, `wood` |
| `wheat_farm` | `bark`, `brick`, `cloth`, `dark_wood`, `end_grain`, `flower_red`, `flower_white`, `flower_yellow`, `grain`, `grass`, `hay`, `iron`, `leaves`, `linen`, `mortar`, `mudbrick`, `ochre`, `painted_wood`, `painted_wood_ochre`, `plaster`, `roof_tile`, `rope`, `sky_cloth`, `soil`, `stone`, `thatch`, `water`, `wood` |
| `wine_vendor_stall` | `cloth`, `dark_cloth`, `dark_wood`, `flower_red`, `flower_yellow`, `hide`, `leaf_cloth`, `leaves`, `linen`, `purple_clay`, `purple_cloth`, `roof_tile`, `saffron_cloth`, `scarlet_cloth`, `sky_cloth`, `wine`, `wood` |
| `winery` | `bark`, `black_glaze`, `bronze`, `dark_wood`, `end_grain`, `flower_ochre`, `flower_red`, `flower_white`, `flower_yellow`, `grape`, `grass`, `iron`, `leaves`, `marble`, `mortar`, `mudbrick`, `oil`, `painted_wood`, `painted_wood_ochre`, `plaster`, `purple_clay`, `red_paint`, `roof_brown`, `roof_tile`, `rope`, `stone`, `stone_cool`, `thatch`, `wine`, `wood` |
<!-- materials:end -->
