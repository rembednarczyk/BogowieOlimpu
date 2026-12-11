# Dziennik decyzji

Pamięć projektu między sesjami. Nowe wpisy na górze sekcji. Nieaktualne oznaczamy dopiskiem **[NIEAKTUALNE: powód, data]**, nigdy nie usuwamy. Wpis: data, decyzja, powód, gdzie wdrożone, cytat właściciela (jeśli jest), odrzucone warianty, czego nie sprawdzono.

## Produkt i zakres

### 2026-12-11: Dłoń postaci ustawiana według zadania
- Decyzja: generator postaci ustawia dłoń według tego, co ma zrobić z rzeczą: `wield` (chwyt siłowy, trzonek w poprzek dłoni), `carry` (chwyt hakowy, ciężar wisi na zgiętych palcach pod barkiem), `steady` (dłoń leży na rzeczy niesionej przez inną kość, palce według jej krzywizny, staw dłoni trzymany na tej kości przez dogięcie ręki), `present` (otwarta dłoń pod rzeczą), `free` (rozluźniona). Zadanie wybiera chwyt, chwyt zgięcie palców i miejsce rzeczy w dłoni (`tools/blender/bo_hands.py`, tabela `bo_person.HANDS`, `STEADY_ON`).
- Powód: właściciel „Do generatora modeli dodaj jeszcze prawidłową fizjonomię człowieka - jak poprawnie trzyma przedmioty” i „Zastanów się jak człowiek opiera dłoń i trzyma dzban, po co człowiekowi dłoń - to również trafia do generatora”. Wzorzec: chwyt siłowy i precyzyjny (Napier 1956), podział chwytów według zadania (Cutkosky 1989), S-018.
- Odrzucone: pięść siłowa dopasowana do promienia trzonka (12 i 20 mm dały 125° i 90° objęcia), więc jedna pięść r 16 mm i trzonki dopasowane do niej.
- Wdrożone: `bo_hands.py`, `bo_people._curl`, `_reach` i `reach_ref` dla dowolnej kości, `bo_person.HANDS`, `STEADY_ON`, `grips.py` (dłoń przy rekwizycie bez zadania to błąd, baza 0/1/0/0), STYL-POSTACI rozdz. 6 pkt 10 i rozdz. 9 pkt 6; 98 osób wyeksportowanych ponownie.

### 2026-12-10: Kaplica Atlantydy tylko dla boga posiadanego sanktuarium
- Decyzja: kaplicę każdego rozmiaru gracz stawia dla boga wybranego spośród bogów, których sanktuarium ma miasto (R-024). Przy stawianiu przycisk boga obok „Obróć” przełącza bogów; bez sanktuarium potwierdzenie jest wyłączone, a podpowiedź mówi dlaczego.
- Powód: odpowiedź na pytanie 28: „Pytanie 28: kaplice można wybrać i postawić tylko dla bogów z posiadanych świątyń”.
- Wdrożone: bóg w komendzie `PlaceBuilding` (zapis v53, złoty hash zmieniony ręcznie), bóg w `Building.monument` (zapisywany od v52), kontrola w `apply_place`, gdext, `build_ui.gd`, testy rdzenia i interfejsu; `data_gods.h` wydzielony z `data.h` (limit 500 linii).
- Założenia: sanktuarium w budowie się liczy; kaplica zostaje po utracie sanktuarium. Do potwierdzenia przez właściciela.
- Niesprawdzone: zrzut w grze.

### 2026-12-10: Posąg kaplicy według boga
- Decyzja: posąg na kaplicy pokazuje wybranego boga. Kaplica i bóg to dwa modele w jednym miejscu; bóg to kolos jego sanktuarium w skali kaplicy (STYL-BUDOWLI rozdz. 79 pkt 5).
- Powód: odpowiedź właściciela „Tak zrób tak” na rekomendację z raportu o R-024.
- Odrzucone: pełny model kaplicy na każdego boga (14 × 3 modele po 9-30 MB, kilkaset MB); osobne posągi rzeźbione od nowa (dwa wyglądy tego samego boga w grze).
- Wdrożone: `bo_shrine.statue_model`, `models.py`, gdext `dedication`, `boot.gd` `_put_statue`, test w `test_ui.gd`.

### 2026-11-27: Modele budynków: stylizowany realizm, potem tekstury CC0; animacje z Mixamo; wiek i stan budynku
- Decyzja: modele budujemy skryptami Blendera w stylizowanym realizmie (proporcje z architektury greckiej, kolor według części), tekstury CC0 jako drugi krok; tylko licencje z R-017; animacje postaci z Mixamo od właściciela w etapie 2, spis czynności z kodu eZeus i instrukcji; każdy budynek ma parametry wieku, budowy, uszkodzenia, pożaru i pracy (`ASSETY.md`), część budynków ruchome elementy (obserwatorium).
- Powód: odpowiedzi właściciela „1a i później b, 2 tak CC0, 3 tak” i uwagi o animacjach Mixamo, budowlach interaktywnych i parametryzacji wieku i stanu. Assety oryginału nie są w repozytorium i nie powstaną z nich przeróbki (R-002).
- Wdrożone: R-017, `ASSETY.md` (parametry, maski, animacje), rdzeń: dzień postawienia budynku (zapis v51).

### 2026-11-27: Cienie słońca w grze na stałe
- Decyzja: cienie słońca włączone w grze (budynki i postacie); LOD tłumu dopiero dla słabszych telefonów.
- Powód: pomiar właściciela na Xiaomi 15T Pro (APK 0.0.44): 6 000 postaci z animacją i 2 000 budynków, GPU średnio 4,42 ms, najgorzej 6,76 ms; cienie dodają setne części milisekundy, są widoczne na budynkach i postaciach („Myślę, że mogą wejść”).
- Wdrożone: `game/scenes/boot.gd` `_build_environment` (cień słońca), zakres głębi kamery ortogonalnej według widoku (`_place_camera`), `07-TECHNOLOGIA.md`.
- Niesprawdzone: wygląd cieni w samej grze na telefonie (w kontenerze Vulkan programowy rysuje je źle); kąt słońca do strojenia przy modelach z Blendera.

### 2026-11-27: Skala interfejsu w dp, 48 dp, panel po prawej, tylko poziomo
- Decyzja: interfejs w dp (dpi/160 na telefonie i tablecie, skala systemowa na PC), cel dotyku 48 dp, suwak skali 75-150 %, tylko orientacja pozioma (obie strony), panel kategorii po prawej jak w oryginale; najmniejszy ekran 640 x 360 dp, nadmiar przewijany.
- Powód: odpowiedzi właściciela na pytania 1-5 o skalowanie (podejście 2 z trzech). Dotychczasowe rozciąganie 1280 x 720 dawało 5,3-6,1 mm przycisku na telefonach i 25 mm na PC 24"; na Xiaomi lista Widok i kolumna budynków wychodziły poza ekran.
- Wdrożone: `game/scenes/ui/ui_scale.gd`, `build_ui.gd`, `army_world_ui.gd`, `boot.gd` (`apply_ui_scale`), `project.godot` (orientacja sensor_landscape), `06-MOBILE-UX.md`. Bramka `game/tests/test_layout.gd` w CI.
- Odrzucone: większa skala bazowa (podejście 1, przyciski na PC ok. 30 mm), dwa układy z progami (podejście 3, czeka na ikony kategorii).

### 2026-11-27: Położenie miast na mapie świata w scenariuszu
- Decyzja: miasto scenariusza ma pole `"map": [x, y]` (0-100 od zachodu i od północy); miasto gracza w środku mapy. Razem z nim panel miasta z historią interakcji (Z:171): każda zmiana opinii z powodem, osiem najnowszych. Zapis v50.
- Powód: odpowiedź właściciela "tak" na pytanie o pole położenia (L-135); położenia są cechą naszych map (R-002).
- Wdrożone: `core/src/scenario.cpp`, `core/src/world.cpp` (`change_opinion` z powodem), `core/src/serialize_atlas.cpp`, `gdext` `get_cities`, `game/scenes/ui/world_map.gd`, `army_world_ui.gd`; położenia w generatorach siedmiu dem. Testy `core/tests/test_world_map.cpp`, `game/tests/test_ui.gd`.

### 2026-11-29: Biuro utrzymania: kantor, ściernica w pętli pracy, trzy historie
- Polecenie właściciela: "Wszystko super, robimy następny budynek"; wybór: "Biuro utrzymania (Rekomendacja)".
- Decyzja wykonawcza: kantor publiczny (kamień niebieskoszary, dachówka łupkowa, rozdz. 2) z drzwiami do drogi jak dom; animowaną nakładkę oryginału (S-008) zastępuje ściernica obracająca się w pętli z kapiącą wodą (R-020); historie strażacka, budowlana, warsztatowa (praca nadzorców: gaszenie i naprawy, Z:89-90). Nowy materiał `sandstone`. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 21.
- Odrzucone: postać przy ściernicy (budynki nie mają postaci; nadzorcy chodzą ulicami); stojak na narzędzia na ścianie wschodniej (zasłaniał okno).

### 2026-11-29: Zdobienia zamożnego gospodarstwa; cała przeglądarka odświeżona
- Polecenie właściciela: "aktualizuj całą przeglądarkę domów", "dodaj zdobienia na zamożnych gospodarstwach jak na innych budynkach".
- Decyzja wykonawcza: zdobienia jak na domach poziomów 3-5 (rozdz. 2 punkt 3): akroteria na szczytach, meander na wschodniej ścianie szczytowej, skrzynka z kwiatami pod oknem, obok już istniejących antefiksów, komina i wieńca. Przeglądarka: wszystkie modele z `game/models` po B-033.
- Odrzucone: meander i gzyms pod okapem od frontu (zasłania je okap, z kamery niewidoczne); skrzynka pod oknem wschodnim (kolizja z praniem).

### 2026-11-29: Ceglany murek zamożnego gospodarza; materiał cegła wypalana
- Polecenie właściciela: "Proponuję, żeby zamożny gospodarz też miał drewniany lub ceglany murek. Ceglany chyba bardziej pasuje do zamożności".
- Decyzja wykonawcza: murek z cegły wypalanej wokół pól (zachód, południe, wschód), 0,6 m, kamienny daszek, wejście przez istniejącą bramę. Nowy materiał `brick` (mur, 6,5 cm, 1900 kg/m³ [ZAŁOŻENIE: rząd wielkości z tablic], ciemniejszy od dachówki), dodany w pięciu miejscach według rozdz. 20 przewodnika; paleta 60 kolorów.
- Odrzucone: murek z suszonej cegły (`mudbrick`, ściany domu), bo nie odróżniałby zamożnego gospodarza; płot drewniany, bo ma go już młode gospodarstwo.

### 2026-11-29: Mapa demo wydłużona na południe; zrzuty pokazowe na drugim brzegu; jak dodać kolizje i materiały
- Polecenie właściciela: "Chyba kończy się miejsce na mapie demo z tego co widzę, może zwiększ mapę? To przy okazji pomoże na te przykłady na wodzie", "Dodawanie kolizji oraz dodawanie spisu materiałów dodaj do przewodnika budowli".
- Decyzja wykonawcza: mapa demo 120×60 → 120×100; rzędy 60-99 to pusta łąka za cieśniną. Zrzuty pokazowe modeli (`build_view` 6-8, 10-15, 17-19) stoją tam, przesunięte o (8, 33) kafle. Demo gra kafel w kafel jak przedtem: dziennik bramki identyczny, 355 testów rdzenia przechodzi. Przewodnik: rozdz. 20 (kolizje i spis materiałów, krok po kroku), odnośniki w rozdz. 3 i w `CLAUDE.md`.
- Odrzucone: poszerzenie na wschód (160×60). Rdzeń daje każdemu kaflowi losowy bajt po kolei (`generate_random_bytes`), więc każda nowa kolumna przesuwa bajty całego miasta: przy 121 kolumnach rok 1 kończy się 549 mieszkańcami zamiast 524, przy 160 bramka pada (jeden dom elity zamiast dwóch). Nowe rzędy na końcu bajtów nie ruszają. Dzielnicę miasta da się w przyszłości rozbudować na nowy brzeg (most, przystań), ale to już zmiana gry demo i osobna praca.

### 2026-11-29: Zawalenie blokady, agor i stoisk; żuraw przez wschód; kolizje każdego elementu; materiały spisane
- Polecenie właściciela: "brakuje zawalenia dla blokady i dla agor", "sprawdź, czy dźwig może się obracać w drugą stronę, bo teraz przechodzi przez stóg siana", "przy okazji upewnij się, że wszystkie materiały są spisane", "sprawdź czy budynki mają wszystkie kolizje".
- Decyzja wykonawcza: ruiny dla obu agor, 18 stoisk i blokad. Blokada spada tylko przy gniewie boga, bo w rdzeniu nie ma ryzyk (dane Z:19-20). Stoiska spadają razem ze swoją agorą. Żuraw obraca się przez wschód z drągiem uniesionym do 64°, bo przy 45° koniec drąga wychodził 0,25 m poza działkę. Kolizje: nowa kontrola każdego elementu (`Builder.uncovered`), rekwizytów wobec dachu i części pętli (`bo_loop.check`), wszystkie w eksporcie. Materiały: 23 brakujące wiersze w rozdz. 12 i klasa „żywność”; `check_models` pilnuje zgodności tabeli z `bo_materials.py`.
- Odrzucone: upadek blokady przy rozbiórce drogi przez gracza (rozbiórka usuwa ją od razu, jak inne budynki); bryła dachu jako jedno pudełko (zajęłaby powietrze pod okapem, gdzie wisi pranie).

### 2026-11-29: Żuraw studzienny przy pracy, dachówka u zamożnych, ruiny gospodarstw, siano i farba na metalu
- Polecenie właściciela: "dodaj osobne materiały", "tak, kształt miecza jest ok", "zamożnym gospodarzom daj dachy z płytki w gospodarstwie", "dźwig zrób animowany, zastosuj efekty wody z fontanny: dźwig ma się okręcać i polewać wodą pole przechylając wiadro i chlapiąc wodą. Proponuję wzorować się na dźwigu z magazynu", "dodaj szczegółów do budynków bazując na przewodniku budowania", "dodaj zawalenie do gospodarstw".
- Decyzja wykonawcza: "dźwig" gospodarstwa to żuraw studzienny starej zagrody; pętla pracy 12 s jak żuraw spichlerza (R-020, `STYL-BUDOWLI.md` rozdz. 15 punkty 7-8): zanurzenie wiadra, obrót o pół obrotu nad pole, przechył i wylanie strugi z rozbryzgiem. Woda w pętli to nowy rodzaj części `LOOP_FLOW` (shader i przeglądarka). Zamożny gospodarz pod `roof_tile` z antefiksami, kominem i wieńcem (wyjątek od strzechy gospodarstw w rozdz. 2). Szczegóły według rozdz. 2 i 19 punkt 5: pranie, plon przy drzwiach, donica. 9 ruin gospodarstw. Nowe materiały `hay` (stóg, siano stoiska z końmi) i `metal_paint` (V i obwódka tarcz hoplitów), paleta 59 kolorów. Miecz zostaje ksyfosem.
- Odrzucone: obrót drąga przez wschód (koniec drąga wychodzi 0,25 m poza działkę).

### 2026-11-29: Gospodarstwa: 5 poletek w 6 fazach, faza z rdzenia
- Polecenie właściciela: "Wszystko super, robimy następny budynek"; wybór: "Gospodarstwo (Rekomendacja)".
- Decyzja wykonawcza: dom pod strzechą, 5 poletek w 6 fazach jak w oryginale (S-008), faza z postępu rdzenia od żniw (nowe pole `growth` w `gdext`, sama prezentacja), obsiane poletka według obsady; historie z rozdz. 5. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 19.

### 2026-11-29: Zbroja hoplity, poprawione siano; materiały agor sprawdzone
- Polecenie właściciela: "Sprawdź, czy wszystkie agory mają zdefiniowane materiały. Konie: Popraw siano w stoisku z końmi. Zbroje: na tarczach dodaj czarne zdobione V dla hoplitów. Hełmom daj wysoki irokez hoplitów. Dodaj wiszące gladiusy oraz pęki włóczni w drewnianych uchwytach".
- Decyzja: tarcze z czarnym V i obwódką, hełmy z wysokim grzebieniem, miecze wiszące pod markizą jako ksyfos (grecki odpowiednik gladiusa), włócznie w drewnianych stojakach zamiast beczki; siano z luźnych źdźbeł. Materiały: 42 części 2 agor i 18 stoisk mają wpis w tabeli R-019 (żadnej brakującej). Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 18 punkt 4.

### 2026-11-29: Pozostałe stoiska w nieładzie
- Polecenie właściciela: "daj jeszcze propozycje urozmaicenia pozostałych stoisk, trochę bardziej chaotycznie", po propozycji: "Rób".
- Decyzja: żywność, wełna, zbroja i konie według propozycji (wszystkie cztery główne pomysły i część drobnych); konie bez modeli zwierząt (etap postaci). Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 18 punkt 4.

### 2026-11-29: Oliwa i wino jako wystawa; amfory pomarańczowe z meandrem i purpurowe z szyjką
- Polecenie właściciela: "Wina i oliwę skoncentruj jak na screenach referencyjnych, dużo nastackowanych trochę na ladzie, trochę przed tak wystawowo jakbyś chciał je reklamować i sprzedać. Zmieniamy kolor amfor oliwy na pomarańczowy z greckim szlaczkiem, a wina na fioletowe z wyraźną szyjką".
- Decyzja: podwyższenie z rzędami amfor na ladzie, piramida leżących amfor i stojak ze stopniami przed ladą; trzy nowe kolory palety (`orange_clay`, `purple_clay`, `black_glaze`, paleta 56). Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 18 punkt 4.

### 2026-11-29: Stoiska: dużo towaru, nieregularnie, chorągwie ze znakiem towaru; obrót do kamery zostaje
- Polecenie właściciela: "Zostawmy tę zasadę. Proponuję wprowadzić trochę zgiełku i nieregularności towarów - oraz dużej ilości towarów na stoiskach. [...] Dałbym jakieś oflagowanie czym dane stoisko handluje - bardzo fajny klimat w oryginale ma stoisko z oliwą - jest jej dużo, nawet trochę rozlanej" (zrzuty S-013).
- Decyzja: stoisko staje przodem do kamery, gdy droga jego agory leży za nim (przyjęte); stosy towaru w strefach wokół lady, nieregularne, naczynia przechylone i leżące; chorągiew w kolorze towaru z naszym znakiem; stoisko z oliwą najbogatsze, z kałużą rozlanej oliwy. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 18 punkty 4 i 5a.

### 2026-11-29: Agora i stoiska; barwne płyty posadzek placów
- Polecenie właściciela: "Teraz kolejny budynek"; wybór: "Agora (Rekomendacja)".
- Decyzje wykonawcze: plac agory z barwnym wzorem posadzki w kolorach z rozdz. 2 (fiolet, róż, turkus, zieleń; cztery nowe kamienie palety); stoiska 6 rodzajów (żywność, wełna, oliwa, wino, zbroja, konie) w historiach rodzinny, kupiec z daleka, świąteczny; markiza nad zapasem, lada i towar pod gołym niebem; stoisko staje przodem do kamery, gdy droga jego agory leży za nim (inaczej markiza zasłania towar); towar według `stall_units`. Stoisko z rydwanami (Atlantyda) później. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 18.

### 2026-11-29: Blokada drogi bez hermy i oliwek
- Polecenie właściciela: "Usuwamy hermę i oliwki całkowicie" (po próbie przerobienia hermy na posąg Hermesa według zdjęcia figurki, S-012, przerwanej przez właściciela).
- Decyzja: blokada ma dwie historie, szlaban i kozły; herma, posąg, cokół i miska oliwek usunięte z modelu, gry, przeglądarki i dokumentów; kolor palety dodany dla posągu wycofany przed commitem.

### 2026-11-29: Blokada drogi: model w poprzek drogi, trzy historie
- Polecenie właściciela: "Teraz budujemy blokadę drogi".
- Decyzja wykonawcza: niska przeszkoda między dwoma kamiennymi słupkami w połowie kafla, wysokość pasa, jak obrazek oryginału (S-008, eZeus `eroad.cpp`, 58 × 30 px przy kaflu 30 px); historie szlaban, kozły (herma usunięta tego samego dnia); obrót w poprzek drogi i historia z numeru kafla w `boot.gd`, bo w rdzeniu blokada to cecha kafla. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 17.

### 2026-11-29: Łowisko: chata nad nabrzeżem, pomost, stany łodzi
Właściciel wybrał łowisko jako następny budynek (rekomendacja: domyka łańcuch żywności). Wzorzec (S-008): cztery ułożenia wobec wody i nakładki budowy łodzi, czekania i rozładunku. Nasz model ma wodę od północy i obraca się do wody (`rotation` z rdzenia), sięga nad wodę (wyjątek `WATER_SIDE`), pokazuje łódź na pochylni, przy pomoście albo jej brak (nowe pole `boat` w GDExtension) i kosze ryb przy czekającym ładunku; sieć kołysze się w pętli; historie: wędzarnia, ołtarzyk Posejdona, solarnia. `docs/STYL-BUDOWLI.md` rozdz. 25.

### 2026-11-29: Chata łowiecka dodatku: wariant z jeleniami
Właściciel poprosił o wariant z łowcami jeleni (`hunting_lodge`, P:8). Ten sam model chaty myśliwych z łanią na szubienicy, głowami jeleni z porożem i wózkiem w dwóch rzędach (dziczyzna i wieprzowina osobno, jak w rdzeniu). Wcześniej tego dnia: wózek z mięsem czekającym na wywiezienie (właściciel; we wzorcu osobna nakładka), poprawione kły i uszy dzika. `docs/STYL-BUDOWLI.md` rozdz. 24.

### 2026-11-29: Chata myśliwych: chata pod strzechą, rzeźnia, tasak w pętli
Właściciel wybrał chatę myśliwych jako następny budynek (rekomendacja: łańcuch żywności z gospodarstwami i spichlerzem). Wzorzec (S-008): niski dom, nakładka pracy w pętli i nakładka mięsa; nasza chata pod strzechą, szubienica z dzikiem i pniak z tasakiem (3 s), trzy historie: trofea, psiarnia, skóry. `docs/STYL-BUDOWLI.md` rozdz. 24. Przy okazji w lecznicy wanna z prawdziwym wnętrzem i stół ofiarny z kadzielnicą zamiast donic (właściciel).

### 2026-11-29: Lecznica: hala z portykiem, podwórze, kocioł w pętli
Właściciel wybrał lecznicę jako następny budynek (rekomendacja: ostatni budynek higieny i bezpieczeństwa). Wzorzec (S-008): niska, rozległa zabudowa wokół podwórza i mała nakładka w pętli; nasza hala chorych z portykiem doryckim, podwórze w murku, kocioł z mieszadłem (4 s), źródło z wylotem z brązu, laska z wężem; trzy historie: zielarski, kąpielowy, wotywny. `docs/STYL-BUDOWLI.md` rozdz. 23. Przy okazji pręgierz strażnicy obniżony (deska na 1,0 m, właściciel).

### 2026-11-29: Strażnica: wieża z galerią i proporzec w pętli
Właściciel wybrał strażnicę jako następny budynek (rekomendacja: domyka trójkę bezpieczeństwa z fontanną i biurem utrzymania). Wzorzec (S-008): niska wieża i wysoka nakładka w pętli 54 klatek; nasza wieża z galerią obserwacyjną, proporzec na maszcie (2,25 s = 54 klatki), trzy historie: zbrojny, ognisko straży, dyby. `docs/STYL-BUDOWLI.md` rozdz. 22.

### 2026-11-29: Blokady u stóp dróg na wzgórze w demo
- Polecenie właściciela: "Blokady postawić" (rekomendacja po sprawdzeniu, czy spacerujący wchodzą na wzgórze: wchodzili od 6. roku).
- Decyzja: blokady drogowe na kaflach (82, 10) i (90, 10), u stóp obu dróg na puste wzgórze (Z:19-20: blokada zatrzymuje spacerujących bez celu, przepuszcza idących do celu). Bramka demo sprawdza raz dziennie, że żaden spacerujący nie stoi na drogach wzgórza (wiersze 4-9); bez blokad pada (456 dni).

### 2026-11-30: Hermes w locie, posąg w pełnym detalu
- Polecenie właściciela (ze zdjęciem brązowej kopii Hermesa w locie): „Jeden posąg w detalu, będziesz iterował aż do skutku”.
- Decyzja: posąg Hermesa w pozie ze zdjęcia jako arcydzieło pracowni rzeźbiarskiej, w rogu najbliżej kamery (STYL-BUDOWLI rozdz. 39 pkt 2, `tools/blender/bo_hermes.py`); ciało z metakul (mięśnie jako osobne bryły), głowa z funkcji promienia z rysami twarzy i lokami, ok. 55 tys. trójkątów. Poza jest naszą rekonstrukcją typu „latający Hermes”; zdjęcie służy tylko do analizy (poza repozytorium).
- Iteracje (zrzuty z Blendera: przód, bok, tył, trzy czwarte jak na zdjęciu, zbliżenie twarzy): 1 tułów z rur i węże z drutu; 2 cięższe ramiona i głowa wiatru; 3 skrzydła z jednej płyty, czupryna, łopatki i kręgosłup; 4 gładsze kończyny, większe skrzydła kapelusza; 5 twarz z funkcji promienia; 6 kapelusz odsunięty na tył głowy, krótsza broda; 7 mocniejsze nogi, uniesiony bark; 8 zgięta noga jak na zdjęciu, węże z głowami. Dalsze poprawki według uwag właściciela.

### 2026-11-30: Pracownia rzeźbiarska
- Polecenie właściciela: „Ok, następny budynek” (pierwszy warsztat przetwórczy brązu: Sculpture Studio, Z:58).
- Decyzja: wiata pod brązową dachówką na murze z kamienia, posąg z brązu w pracy na cokole bez prawego ramienia, ramię cyzelowane na ławie w pętli, stół z glinianymi modelami i formą, sztaby brązu na pracę (do 4), gotowe posągi na wóz (do 2), trzy historie (STYL-BUDOWLI rozdz. 39). Stan z `input_loads` i `output_loads`, gdext bez zmian.

### 2026-12-04: Fasada stadionu z rzeźbami
- Polecenie właściciela (ze zrzutem z gry referencyjnej): „dodaj efektowne zdobienia na brzegach stadionu jak na załączonym screenshocie - tam jedną z fasady podtrzymywały wyżłobione rzeźby - możesz dodać siłaczy, filozofów, rydwany, kolumny”.
- Decyzja: fasada przed murem tylnym na południowej prostej i wokół zachodniego półkola: telamony (siłacze dźwigający architraw) na przemian z kolumnami doryckimi, fryz z płaskorzeźbą wyścigu dwukonnych rydwanów, gzyms z filozofami nad telamonami, dwaj filozofowie na bramie; północna prosta tylko z kolumnami i belkowaniem (STYL-BUDOWLI rozdz. 60 pkt 13-14). `bo_sculptor.figure` dostał pozę `lift` (domyślnie wyłączona; pracownia rzeźbiarska bez zmian, porównanie bajtowe).
- Odrzucone: płaskorzeźby z pełną anatomią koni (578 tys. trójkątów z bliska zamiast 175 tys.); figury na północnej prostej (kamera jej nie widzi w żadnej z dwóch orientacji); kariatydy (właściciel wskazał siłaczy).
- Nie sprawdzono: wyglądu na telefonie i wydajności przy 175 tys. trójkątów (stadion jest jeden w mieście, pałac ma 388 tys.).

### 2026-12-04: Kolory stadionu

Właściciel: „daj temu stadionowi więcej kolorów jak na grafice referencyjnej, ale zgodnie z naszym przewodnikiem”. Barwy wyłącznie z palety przewodnika (STYL-BUDOWLI rozdz. 2): malowane tło fryzu (`blue_paint`) i czerwony pas architrawu, meander `ochre` na niebieskim pasie murku areny, czerwony pas pod koroną muru tylnego, szachownica `teal_stone`/`rose_stone` na tarasie i `porphyry` na ścieżce, proporce purpurowe i szafranowe na kolumnadzie, poduszki na tronach, donice z kwiatami. Z grafiki referencyjnej tylko pomysł barwnych pasów (R-002). Szczegóły: STYL-BUDOWLI rozdz. 60 pkt 15a.

### 2026-12-04: Uniwersytet

Uniwersytet Atlantydy (3×3) jako sala uczonych pod turkusową dachówką z krużgankami po bokach dziedzińca, wzorzec Muzejonu aleksandryjskiego. Praca w pętli: model nieba (wzorzec sfery Archimedesa), w którym Księżyc, Wenus, Słońce i Mars krążą wokół Ziemi, każde we własnym tempie (12 s). Wschodni krużganek otwarty z obu stron, bo mur zasłaniał kamerze dziedziniec. Historie: dioptra, kolekcja, ogród roślin. Szczegóły: STYL-BUDOWLI rozdz. 62.

### 2026-12-04: Biblioteka

Biblioteka Atlantydy (2×2) jako marmurowa sala pod turkusową dachówką ze szczytem do drogi, portyk z dwiema kolumnami atlantydzkimi, fale na belce, muszla z orichalku w szczycie. Praca w pętli: drążki rozwiniętego zwoju na pulpicie obracają się i przewijają go. Uwagi właściciela przy pierwszej wersji: zwoje za kolumnami (pulpit przeniesiony przed portyk, bo zasłaniała go kolumna), basen w narożniku zamieniony na ławę czytelników ze stelą katalogu (wybór z czterech propozycji), brązowa mapa czytała się jako czerwona tarcza (teraz malowana deska), paski zamiast pisma zastąpione prawdziwym tekstem. Właściciel zaproponował hasła z gry referencyjnej; użyliśmy własnych tekstów greckich (początki Odysei i Iliady, imiona autorów), bo teksty z gry referencyjnej wyklucza R-002. Szczegóły: STYL-BUDOWLI rozdz. 61.

### 2026-12-04: Stadion jako owalna arena
- Polecenie właściciela (ze zrzutem stadionu z gry referencyjnej): „przerób stadion na taki”, z pytaniem „chyba, że źle zrozumiałem i ten stadion który zbudowałeś to część hipodromu?”. Odpowiedź: nie, model to stadion (Z:108-109); hipodrom Atlantydy to osobny budynek, zamknięta pętla z odcinków 4×4 na rydwany (P:13-15).
- Decyzja: arena w kształcie stadionu (prosta 8 m, półkola 2,4 m) zamknięta murem 0,5 m, cztery rzędy trybun wokół obu prostych i zachodniego półkola, trybuna sędziów na północnej prostej, na wschodzie taras z półkolem siedmiu kolumn doryckich pod łukową belką, brama z napisem jako przejście przez południową trybunę (od kamery), hysplex na zachodnim progu, historie w południowo-wschodnim narożniku (STYL-BUDOWLI rozdz. 60). Ze zrzutu tylko układ (R-002): kolory, kształty kolumnady i detale nasze.
- Odrzucone: turkusowe wykończenie i girlandy z oryginału (R-002); trybuny także na wschodzie (kolumnada daje czytelny koniec od kamery, jak na zrzucie); kanały z wodą z pierwszej wersji (na łuku areny nie ma na nie miejsca, mur areny pełni ich rolę granicy); postacie widzów w modelu (widzowie i zawodnicy to sprawa spacerujących i animacji pracy, etap 2).
- Nie sprawdzono: stadionu postawionego przez gracza w mieście demo i orientacji 5×10 na zrzucie; wyglądu na telefonie.

### 2026-12-04: Stadion
- Polecenie właściciela: „Ok, następny budynek” (po teatrze); wybór Claude: stadion (Stadium, Z:108-109), ostatni budynek kultury z wiersza inwentarza (ASSETY.md), 10×5, obracany, jeden w mieście.
- Decyzja: działka 20 × 10 m z bramą na południe: bieżnia z piasku z pięcioma torami i marmurowymi progami startowymi, kamienne kanały z wodą i baseny, pięć rzędów siedzisk z trybuną sędziów i czterema tronami, brama z napisem ΣΤΑΔΙΟΝ, trawnik z cyprysami, laurami i bukszpanem; hysplex przy wschodnim progu z pięcioma belkami opadającymi w pętli 8 s; historie: ołtarz Apollina, stół nagród, baldachim sędziów (STYL-BUDOWLI rozdz. 60). W grze dwie orientacje jak pałac (`palace_turn`).
- Odrzucone: pełny stadion z dwoma nasypami (na 10 m głębokości bieżnia zniknęłaby za trybunami z kamery z południowego wschodu); mirt i oleander na trawniku (ich widok z daleka ma mniej kul, `check_lod_fit` 0,48 m² przy limicie 0,45).
- Nie sprawdzono: stadionu postawionego przez gracza w mieście demo i orientacji 5×10 na zrzucie; wyglądu na telefonie.

### 2026-12-03: Gimnazjon
- Polecenie właściciela: „Ok, następny” (po podium); wybór Claude: gimnazjon (Gymnasium, Z:85-86), następny budynek kultury w wierszu inwentarza (`docs/ASSETY.md`), w grze był tylko kolorowy klocek. Rekomendacja z raportu podium (najpierw B-042) czeka na decyzję właściciela.
- Decyzja: palestra: przebieralnia z portykiem doryckim pod dachówką łupkową, plac zapaśniczy z piasku w kamiennym krawężniku, rama z workiem treningowym, który w pętli waha się jak wahadło tłumione (L = 0,99 m, okres 2 s, cztery wahnięcia na pętlę 8 s); drzwi do drogi; trzy historie: louterion, dysk, oliwa (STYL-BUDOWLI rozdz. 57).
- Odrzucone: bieżnia (dromos ma ok. 180 m, na 6 m nie ma czytelnej skali); herma Hermesa lub Heraklesa (głowa wymaga osobnej rzeźby).
- Nie sprawdzono: gimnazjon postawiony przez gracza w mieście demo; wygląd na telefonie.

### 2026-12-04: Widok z daleka porównywany z wykończeniem (B-042)
- Polecenie właściciela: „Zrób: B-042 ... Rekomenduję naprawę w osobnej gałęzi: włączyć wykończenie do check_lod_fit i poprawić modele po kolei.”
- Decyzja: `check_lod_fit.py` pomija tylko rusztowanie (faza od 0,999), dziką trawę i dobra warunkowe; historie i rekwizyty (wykończenie) są porównywane. Dzika trawa i kwiaty (`D.grass`) dostają własną fazę `GROUND_COVER` 0,997: są tylko z bliska, jak dotąd, bo kępka ma 10-18 cm i z kamery dalekiej to piksel. Zapadka `lod_fit_baseline.json` na widoki ponad limitem (po poprawce pusta). Gałąź `claude/b042-lod-fit-finishing`.
- Odrzucone: dodanie trawy do widoku z daleka (150 kępek na budynek w modelu dalekim, bez widocznego zysku); wyłączenie trawy po materiale `grass` (ten sam materiał mają nacie, trzcina w historii i liście).
- Nie sprawdzono: wygląd przełączenia widoku w grze na telefonie.

### 2026-12-04: Maski teatralne w szkole dramatu i teatrze
- Polecenie właściciela: „Popraw jeszcze maski na typowo teatralne dla szkoły i teatru”, potem zdjęcie klasycznych masek: „maski popraw na któreś z tych”.
- Decyzja: wspólna funkcja `bo_drama.mask` rysuje maski w stylu zdjęcia: jeden kolor kości słoniowej, rysy w reliefie, otwarte oczy i usta, loki z kulek. Trzy rodzaje: tragiczna (młoda twarz pod czapą loków, smutna), komiczna (brodaty starzec ze śmiechem), satyr (łysy sylen z wieńcem, uszami i brodą). Kolizja z `mask_box` (STYL-BUDOWLI rozdz. 58 pkt 13).
- Odrzucone: pierwsza wersja z malowanymi czarnymi brwiami, czerwonymi ustami i wysokim onkosem (właściciel wskazał zdjęcie).
- Nie sprawdzono: wygląd na telefonie (maska ma 0,26 × 0,41 m, z kamery gry to kilka pikseli).

### 2026-12-03: Gimnazjon jako arena z eksedrą
- Polecenie właściciela: „Chciałbym, żebyś go przerobił bardziej na arenę walk w okręgu a obok właśnie budynek w półokręgu i wszelkie akcesoria które już utworzyłeś”.
- Decyzja: okrągła arena z piasku w kamiennym krawężniku pośrodku działki, od północy eksedra (półpierścień z kolumnadą dorycką, ławą wzdłuż łukowej ściany i dachem z łupka) współśrodkowa z areną i otwarta na nią; worek treningowy, kilof, cyprys, laury, bluszcz i trzy historie przeniesione (STYL-BUDOWLI rozdz. 57).
- Odrzucone: eksedra jako pełny półkrąg przed areną (pierwsza próba): wschodnia ściana zasłaniała z kamery wnętrze i kolumny.
- Nie sprawdzono: gimnazjon postawiony przez gracza w mieście demo; wygląd na telefonie.

### 2026-12-03: Szkoła dramatu wraca do pierwszej wersji
- Polecenie właściciela: „szkole przywrócić ten poprzedni wygląd” (z decyzją o teatrze, wpis niżej).
- Decyzja: `bo_drama.py`, modele `drama_school*`, ich wpisy w `provenance.json` i rozdz. 58 wracają do commita f7c9ef8 (sala na cokole, scena z desek, dwa periakty, historie: ołtarz Dionizosa, maski, pomnik chorega); amfiteatr żyje dalej jako teatr. `bo_theater.py` bierze ze szkoły tylko funkcję maski.
- Nie sprawdzono: wygląd na telefonie (jak przy pierwszej wersji).

### 2026-12-03: Teatr z amfiteatru szkoły dramatu
- Polecenie właściciela: „Model szkoły jest idealny - zastanawiam się, czy nie przenieść jej w całości na teatr, a szkole przywrócić ten poprzedni wygląd”; po rekomendacji Claude: „Tak, rób w tej kolejności i tak jak napisałeś”.
- Decyzja: teatr (5×5, `bo_theater.py`) to amfiteatr szkoły powiększony do 10 × 10 m: skene 6,5 m z trojgiem drzwi, proskenion z 15 kolumienkami, orchestra o promieniu 1,6 m, widownia w dwóch piętrach z obejściem (4 + 3 rzędy, 3 i 4 przejścia), dwa cyprysy; te same historie (ołtarz, maski, żuraw z hakiem na aktora). Szkoła dramatu wraca do wersji z commita f7c9ef8 (osobna zmiana) (STYL-BUDOWLI rozdz. 59).
- Odrzucone: więcej niż 7 rzędów (widownia wyższa niż 1,3 m zasłoniłaby orchestrę); pełna siła ręcznego wybrzuszenia (mur widowni wychodził poza widok z daleka).
- Nie sprawdzono: teatr postawiony przez gracza w mieście demo; wygląd na telefonie; zawieszenie postaci.

### 2026-12-03: Szkoła dramatu jako amfiteatr
- Polecenie właściciela: „zmniejsz w skali budynek i niech stanie się skene i proskenion a reszta to widownia w półokręgu i Orchestra w środku (czyli amfiteatr). Periakty w wariantach zostają. W jednym wariancie na wysięgniku jest lina gdzie będzie przyczepiony aktor jak dodamy postacie”.
- Decyzja: skene 4,0 × 1,1 m na cokole 0,9 m, proskenion z kolumienkami i tablicami, logejon z periaktami (mniejsze, promień 0,3 m), okrągła orchestra z piasku, widownia z pięciu rzędów w południowym półokręgu z trzema przejściami, mur tylny i boczne; ścieżka od drogi do parodosu zachodniego. Historie: ołtarz Dionizosa w orchestrze, maski w parodosie wschodnim, żuraw (mechane) z liną i hakiem nad logejonem; punkt zaczepienia aktora zapisany w STYL-BUDOWLI rozdz. 58 pkt 9 (STYL-BUDOWLI rozdz. 58).
- Odrzucone: pomnik chorega (zastąpiony żurawiem, trzy historie zostają); widownia wyższa niż 1,0 m (zasłoniłaby orchestrę z kamery); ścieżka przez środkowe przejście (tylny mur widowni stoi przy drodze, nie ma miejsca na schody w dół).
- Nie sprawdzono: szkoła postawiona przez gracza w mieście demo; wygląd na telefonie; zawieszenie postaci (postaci jeszcze nie ma).

### 2026-12-03: Szkoła dramatu
- Polecenie właściciela: „PR i merge. Następnie kolejny budynek”; wybór Claude: szkoła dramatu (Drama School, Z:107-108), następna w wierszu kultury inwentarza (`docs/ASSETY.md`), w grze był kolorowy klocek.
- Decyzja: sala na cokole wysokim jak scena, drzwi na scenę, maski nad drzwiami, malowane tablice; przed nią drewniana scena; na jej końcach dwa periakty z trzema dekoracjami, które w pętli obracają się razem o 120° trzy razy na 8 s; trzy historie: ołtarz Dionizosa, maski, pomnik chorega (STYL-BUDOWLI rozdz. 58).
- Odrzucone: żuraw sceniczny (mechane) z zawieszoną postacią (budynki nie mają postaci); ekkyklemat, wózek wytaczany z drzwi (zasłaniałby drzwi, rozdz. 3 pkt 13b); półokrągła orkiestra (powtórzyłaby układ gimnazjonu i należy do teatru).
- Nie sprawdzono: szkoła postawiona przez gracza w mieście demo; wygląd na telefonie.

### 2026-12-03: Podium
- Polecenie właściciela: „Ok, teraz następny” (po zegarze wodnym kolegium); wybór Claude: podium (Podium, Z:85-86), para kolegium (filozofowie idą z kolegium na podium), w grze był tylko kolorowy klocek; zapisane jako brak przy kolegium.
- Decyzja: kamienna mównica z trzech stopni bez dachu (bema), murek z meandrem i napisem ΛΟΓΟΣ, marmurowy pulpit ze zwojem; w pętli pracy zegar wypływowy, jakim mierzono czas mowy (dzban 6,4 l opróżnia się w 6 minut, strumień skraca się z opadaniem wody, hydria napełnia dzban, misa spływa do garnka); ława słuchaczy; trzy historie: święta oliwka, nauczyciel, trójnóg (STYL-BUDOWLI rozdz. 56). Front do drogi.
- Odrzucone: dach nad mównicą (bema stała pod gołym niebem; urok +3 daje zieleń i marmur); postać mówcy (budynki nie mają postaci, filozof to spacerujący); drugi zegar jak w kolegium (tu zegar wypływowy, o innej fizyce: poziom opada nierówno).
- Nie sprawdzono: podium postawione przez gracza w mieście demo; wygląd na telefonie.

### 2026-12-03: Zegar wodny kolegium
- Polecenie właściciela: „Popraw zegar wodny, niech będzie animowany i miał sens od strony fizyki. Niech będzie też ładniejszy”.
- Decyzja: historia `klepsydra` jako zegar wpływowy Ktesibiosa (Witruwiusz IX.8, kształty nasze): zbiornik ze stałym poziomem dzięki rurce przelewowej, stały strumień z dyszy po paraboli rzutu, naczynie pomiarowe z pływakiem i wskazówką przy kolumnie godzin, lewar opróżniający naczynie do misy. Poziomy liczone z fizyki (`clock_levels`: wypływ a·√(2gH), opróżnianie lewarem z wypływem Torricellego), pętla 8 s pokazuje cykl ok. 13 min z zachowanym udziałem napełniania i opróżniania (STYL-BUDOWLI rozdz. 55 pkt 6). Naczynia z czarnego marmuru i alabastru ze złotymi obręczami (brąz w palecie wyglądał jak drewniana beczka).
- Odrzucone: klepsydra wypływowa sądów ateńskich (dzban z otworem): poziom w niej opada nierówno, a bez pływaka i wskazówki pętla pokazuje mniej.
- Nie sprawdzono: wyglądu na telefonie.

### 2026-12-03: Kolegium
- Polecenie właściciela: „zostawiamy, kolejny budynek” (po faktorii lądowej); wybór Claude: kolegium (College, Z:85-86), pierwszy budynek kultury z kolejnego wiersza inwentarza (`docs/ASSETY.md`), w grze był tylko kolorowy klocek.
- Decyzja: sala z niebieskoszarego ciosu pod dachówką łupkową, portyk z czterema kolumnami jońskimi między antami; na dziedzińcu eksedra i taca z piaskiem, w której brązowy cyrkiel kreśli okrąg w pętli (8 s); drzwi do drogi; trzy historie w narożniku od kamery: ołtarzyk Ateny, zwoje, klepsydra (STYL-BUDOWLI rozdz. 55). Dwa nowe materiały: `papyrus` i `sand` (materiał według rzeczy, rozdz. 3 pkt 12a).
- Odrzucone: zegar słoneczny i globus (są w obserwatorium); herma filozofa (głowa wymaga osobnej rzeźby jak fundator pałacu, za dużo na jeden krok); figury nauczyciela i uczniów (budynki nie mają postaci; filozofowie to spacerujący).
- Nie sprawdzono: kolegium postawionego przez gracza w mieście demo; podium (para kolegium) jeszcze bez modelu; wyglądu na telefonie.

### 2026-12-03: Faktoria lądowa
- Polecenie właściciela: „zostawiamy, kolejny budynek” (po statku handlowym); wybór Claude: faktoria lądowa (Trading Post, Z:76-79), lądowa para molo handlowego, w grze był tylko kolorowy klocek.
- Decyzja: brukowany plac z długim składem jak w molo, osiem przegród molo z każdą żywnością i towarem, na placu wózek ze skrzynią i wielki bezmian na ramie ważący ją w pętli (10 s: przesuwnik wysuwa się, belka przechyla się i unosi skrzynię, kołysze się, wraca); bez obrotu, jak magazyn; trzy historie od strony kamery: koń przy poidle, kobierce, ołtarz Hermesa z kerykejonem (STYL-BUDOWLI rozdz. 54).
- Odrzucone: żuraw jak w molo (powtórzenie i bez sensu bez statku); waga szalkowa (mało czytelna z kamery, jest już w urzędzie podatkowym i mennicy); juczny osioł zamiast wózka (nie ma jeszcze modelu osła; koń z ranczo jest w historii); posąg Hermesa jak w molo (ta sama historia w dwóch budynkach handlowych).
- Nie sprawdzono: faktorii postawionej przez gracza w mieście demo; karawany przy faktorii (spacerujący karawany nie ma jeszcze modelu); wyglądu na telefonie.

### 2026-12-03: Statek handlowy
- Polecenie właściciela: „tak zrobić” (na rekomendację modelu statku handlowego przypływającego do molo).
- Decyzja: krągły statek handlowy 4,4 × 1,6 m bez taranu, smołowany pod linią wody, z czerwoną listwą i oczami na dziobie, tylnicą wygiętą do przodu, dwoma wiosłami sterowymi, ładownią z amforami i skrzyniami i jednym szerokim żaglem z czerwonym pasem; przypływa cały z postawionym żaglem, który pracuje w podmuchach (STYL-BUDOWLI rozdz. 53a). `bo_fishery.rig` dostał parametr skali (łódź rybacka bez zmian, plik identyczny bajt w bajt).
- Odrzucone: głębokie zanurzenie ładownego statku (0,55 m pod wodą; kontrola `WATER_SIDE` pozwala na 0,5 m, a pod wodą i tak niewidoczne); wiosła jak w trierze (statki handlowe pływały pod żaglem); rozwijanie żagla pasami jak w łodzi rybackiej (statek przypływa z morza już pod żaglem).
- Nie sprawdzono: statku płynącego w grze do doku molo (zrzut z widoku pokazowego; miasto demo nie ma partnera handlowego przez morze); zgrania żurawia molo z pokładem zacumowanego statku; wyglądu na telefonie.

### 2026-12-03: Molo handlowe
- Polecenie właściciela: „zostawiamy, kolejny budynek” (po moście Atlantydy); wybór Claude: molo handlowe (Pier, Z:76-79), dalszy ciąg budowli nad wodą, w grze był tylko kolorowy klocek.
- Decyzja: kamienne nabrzeże i molo z ciosów na doku 2 × 2 z pachołkami i żurawiem obrotowym z kołowrotem przenoszącym skrzynię ze statku na molo w pętli (12 s), długi skład z tynkowanej cegły pod dachówką z patyny, osiem otwartych przegród z każdą żywnością i towarem widocznymi z góry jak w magazynie, najpierw żywność, potem towary; trzy historie od strony kamery: Hermes, amfory, miary (STYL-BUDOWLI rozdz. 53).
- Odrzucone: drewniany pomost na palach jak w łowisku (molo handlowe to budowla miejska, kamień odróżnia je od łowiska z daleka); skład z kolumnadą na całej długości (wymaga posadzki pod dachem i zasłania przegrody); historia na nabrzeżu za składem (od strony kamery widoczna tylko przy wodzie od południa).
- Nie sprawdzono: molo postawionego przez gracza w mieście demo; statku handlowego przy molo (spacerujący statku nie ma jeszcze modelu); wyglądu na telefonie.

### 2026-12-03: Most Atlantydy
- Polecenie właściciela: „Ok, lecimy następny budynek”, wybór: most Atlantydy (rekomendacja; Bridge, P:19).
- Decyzja: ten sam moduł co duża przeprawa z rodzajem `atlantean`: łuk i garb przy każdej długości (statki przepływają zawsze), biały marmur, kliny na przemian marmurowe i turkusowe, zwornik z orichalku, turkusowy gzyms, bruk z niebieskoszarego kamienia, kule z orichalku na słupkach; na attykach błękitny pas z białą falą ze spiralami zamiast meandra, muszle z orichalku nad filarami (STYL-BUDOWLI rozdz. 52). Garb dla pieszych w grze tą samą krzywą.
- Odrzucone: osobny moduł mostu (powtórzyłby łuki, garb i kontrolę rozpiętości); płaski most z wysoko podwieszonym pomostem na filarach (nie pasuje do łagodnych, zaokrąglonych kształtów Atlantydy, rozdz. 6); turkusowa dachówka ani tynk (most nie ma dachu ani muru z cegły).
- Nie sprawdzono: mostu postawionego przez gracza w mieście demo Atlantydy; statku pod mostem; wyglądu na telefonie.

### 2026-12-03: Przeprawa
- Polecenie właściciela: „Ok, lecimy następny budynek”, wybór: przeprawa (rekomendacja; Water Crossing, Z:101-102).
- Decyzja: model na każdą długość 1-8 kafli; do 3 kafli mała przeprawa (kładka z desek na palach, pomost na wysokości gruntu), od 4 kafli duża (kamienny most z 2-4 łukami i garbem do 2 m, pod którym przepływają statki); próg 3/4 kafli jako [ZAŁOŻENIE, L-097], bo referencja podaje tylko „wąska woda daje małą”. Gra podnosi pieszych na garbie tą samą krzywą (`boot.gd` `crossing_height`) i nie maluje koloru drogi na wodzie pod modelem (STYL-BUDOWLI rozdz. 51). Bez historii, pętli i ruiny (brak pracowników i ryzyk).
- Odrzucone: model złożony w grze z odcinków (przyczółek, przęsło, środek) zamiast 8 modeli (szwy między odcinkami, łuki nie dopasowują się do długości); płaski most na wysokości gruntu także dla dużej przeprawy (statki „przepływałyby” przez pomost); próg według statków z modułu D (rdzeń jeszcze nie decyduje o rodzaju).
- Nie sprawdzono: przeprawy postawionej przez gracza w mieście demo (zrzut z widoku pokazowego, testy na danych ręcznych); statku pod mostem; wyglądu na telefonie.
- Poprawka właściciela: „proponuję dodać zdobienia do przeprawy kamiennej zgodne z naszym przewodnikiem budowli, pomalować boki”. Decyzja: na attykach niebieski fryz z ochrowym meandrem idącym za garbem, czerwona archiwolta na każdym łuku, malowana tarcza z rozetą nad każdym filarem, obie strony (STYL-BUDOWLI rozdz. 51 pkt 6a). Odrzucone: meander w płaskorzeźbie z kamienia (na krzywym garbie niewidoczny z kamery gry, kolor czyta się z daleka); malowanie spandreli w całości (most traciłby kamienny charakter); kamień `stone_cool` budynków publicznych (most zostaje jasny jak bruk dróg, kolor niosą farby).

### 2026-12-03: Urząd podatkowy
- Polecenie właściciela: „Ok, lecimy następny budynek” (kolejny budynek administracji po pałacu: Tax Office, Z:96).
- Decyzja: mały dom urzędowy z niebieskoszarego ciosu pod łupkową dachówką, frontem jak świątynka in antis (dwie kolumny jońskie z porządku pałacu, belka z meandrem, brązowa moneta we frontonie, złocone akroteria); w pętli pracy waga belkowa ważąca monety, obok otwarta skrzynia; historie: liczydło, tablice, ołtarzyk Plutona z rogiem obfitości (STYL-BUDOWLI rozdz. 50). Kolumna jońska pałacu skaluje profile z promieniem; jej poduszki wolut z marmuru zamiast kory (błąd z `b.log`), pałac wyeksportowany ponownie.
- Odrzucone: kolumny doryckie (ma je mennica; jońskie wiążą urząd z pałacem); poborcy przy pracy jako postacie w modelu (postacie to spacerujący, rozdz. 15); ołtarzyk Hadesa z dwuzębem (jest już w mennicy).
- Nie sprawdzono: urzędu w mieście demo; wyglądu na telefonie.
- Poprawka właściciela: „w urzędzie podatkowym w wariancie tablice zamockuj na tablicy jakiś spis podatków po grecku z ilością drachm”. Decyzja: dwie deski z nagłówkami ΤΕΛΗ ΟΙΚΙΩΝ i ΜΗΝ ΠΡΩΤΟΣ, 15 gospodarzy z kwotami w liczebnikach attyckich (system akrofoniczny z inskrypcji ateńskich, znak drachmy ├) i sumą ΣΥΜΠΑΝ; litery kreskowe z nowego modułu `bo_letters.py`, nadają się też na stelę pałacu (STYL-BUDOWLI rozdz. 50 pkt 4). Odrzucone: litery z czcionki systemowej (licencja i wygląd druku, inskrypcje są kreskowe); cyfry arabskie (anachronizm).

### 2026-12-03: Pałac
- Polecenie właściciela: „Robimy pałac. Zrób z przytupem”.
- Decyzja: sala główna z niebieskoszarego ciosu na trzystopniowym podium, portyk joński o sześciu kolumnach pod frontonem z błękitnym tympanonem, dwa pawilony z frontonami połączone loggiami z tarasem, złote dachy i złocone akroteria; dziedziniec z rozetą z kolorowych kamieni; cztery maszty z proporcami łopoczącymi w pętli (pałac nie ma pracowników, więc pętla działa zawsze) i cztery latarnie ze złoconymi kulami; historie: fundator, miasto, mecenas (STYL-BUDOWLI rozdz. 49). Dach złoty według rozdz. 8 pkt 1 (złoto dachów głównych budynków), choć tabela rozdz. 2 daje administracji łupek: pałac jest punktem orientacyjnym miasta i ma się wyróżniać. Nowy materiał `gilt_bronze` (paleta 110). Dwie orientacje (`boot.gd` `palace_turn`: obrót nieparzysty to front na wschód). Krzywizna ręczna pałacu zmniejszona (`b.wonk = 0.25`), bo na 9 polach rozjeżdżała widok z bliska i z daleka.
- Odrzucone: dach łupkowy (pałac ginąłby wśród budynków publicznych); antefiksy na okapie (w widoku z daleka ich nie ma, a dodają powierzchni, której ten widok nie pokrywa); cztery orientacje (referencja ma dwie).
- Nie sprawdzono: pałacu w mieście demo (zrzut tylko z widoku pokazowego); wyglądu na telefonie.
- Poprawki właściciela (2026-12-03): „popraw pomnik; popraw te balkony po bokach, póki co mają ucięte balustrady; popraw malunki ludzi na górze bardziej na takie realistyczne ludzkie postacie; popraw drzewa”. Decyzja: posąg fundatora modelowany masami gliny jak Hermes (`bo_hermes.Clay`), w chitonie i himationie, z brodą i wieńcem; balustrada tarasu loggii z trzech stron ze słupkami, odsunięta spod okapu pawilonu; fronton malowany nowym modułem `bo_painted.py` (postacie w naturalnych proporcjach, głowy z profilu, obrysy, fałdy), nowy materiał `skin_paint` (paleta 111); cyprysy z kęp igliwia, laury przycięte w kulę w donicach (STYL-BUDOWLI rozdz. 49 pkt 1, 4, 7). Odrzucone: postacie we frontonie jako płaskorzeźba (kolorowe malowidło na błękitnym polu czyta się z daleka lepiej i nie zmienia obrysu widoku z daleka).
- Polecenie właściciela: „Popraw jeszcze trochę rzeźbę, reszta doskonała”. Decyzja: posąg fundatora z głębszym tułowiem, kwadratowymi barkami, cięższą draperią, płytszymi fałdami, większą głową (1,1 naturalnej) i brodą wyrastającą z powierzchni głowy (`bearded_head`) zamiast kul gliny pod żuchwą (STYL-BUDOWLI rozdz. 49 pkt 7).
- Polecenie właściciela: „popraw mu jeszcze szatę na klatce piersiowej - idź w togę z szarfą. Dodatkowo, niech chwyta ten dysk bo narazie lewituje”. Decyzja: szarfa togi jako płaski obrębiony pas przez pierś i lewe ramię, umbo, dekolt, płytkie fałdy, pierś bez zarysu mięśni; wieniec pionowo w pięści, palce wokół jego dolnego łuku (STYL-BUDOWLI rozdz. 49 pkt 7). Odrzucone: rowki wzdłuż brzegów szarfy (robiły dziury tam, gdzie spotykały fałdy).
- Polecenie właściciela: „popraw jeszcze dolne szaty na równomierne opadające oraz ramiona i mięśnie rąk oraz klatki piersiowej - czy możesz wzorować się na jakimś modelu z internetu?”. Decyzja: 22 równe pionowe fałdy dolnej szaty (wzór: Woźnica z Delf), odsłonięta pierś i prawa ręka z anatomią jak u Hermesa (wzór: posągi typu Asklepios i Zeus, domena publiczna), szarfa przez pierś na lewe ramię zostaje. Wzorujemy się na zdjęciach antycznych rzeźb, bez importu cudzych siatek (licencja, styl, budżet trójkątów, potok `provenance.json`; STYL-BUDOWLI rozdz. 49 pkt 7).
- Właściciel podesłał skan „Herkules i Omfale” (Sketchfab, CC BY-NC-SA 4.0) „na miejsce fundatora”. Pytanie o licencję z rekomendacją; decyzja właściciela: tylko jako wzór (S-014). Skanu nie ma w repo; z niego proporcje barków, ramion i piersi fundatora (STYL-BUDOWLI rozdz. 49 pkt 7).
- Polecenie właściciela: „popraw jeszcze twarz i brodę”. Decyzja: fundator dostaje własną głowę (`founder_head`, `head_mesh`) zamiast głowy Hermesa z dodaną brodą: rysy wzdłuż łuków, broda i włosy z loków, opaska, siatka zagęszczona na twarzy. Głowy Hermesa nie zmieniamy (nie było prośby). Odrzucone: gęstsza siatka bez zmiany funkcji (poziome pasy zostawały).
- Polecenie właściciela: „popraw jeszcze nos na bardziej grecki”. Decyzja: profil grecki, prosta linia czoło-nos bez wcięcia u nasady, wąski grzbiet, drobny czubek (STYL-BUDOWLI rozdz. 49 pkt 7).
- Polecenia właściciela 2026-12-03 (pałac): balustrady loggii tylko z przodu i z tyłu, dociągnięte do ścian; łącznik poszerzony, by było widać przejście do pawilonów; złoty kocioł mecenasa z głębią; inne malowidło dla fundatora. Decyzje: łącznik 2 m (pawilony odsunięte o 0,8 m, platforma 1,0-17,0 m), front loggii otwarty między antami zamiast kolumny, przejścia 1,1 × 2,6 m w ścianach sali i pawilonów z otwartymi skrzydłami; trójnóg z otwartym kotłem, lwimi łapami, obręczą, uchwytami i gryfami (wzór Olimpia/Delfy); fronton fundatora: założenie miasta (fundator z laską, niosący kamień, kobieta z hydrią, kamieniarze w narożnikach). Tak rozumiemy „głębokość murów na parterze”: przejście przez łącznik do bocznych budynków widoczne od frontu (STYL-BUDOWLI rozdz. 49 pkt 1 i 7).

### 2026-12-03: Stocznia fregat
- Polecenie właściciela: „Robimy zbrojownię”. Zbrojownia ma model od 2026-12-01 (rozdz. 40); rekomendacja wzięła się z nieaktualnej listy zadań. Na pytanie właściciel wybrał rekomendowaną stocznię fregat.
- Decyzja: stocznia fregat to stocznia trier w wyglądzie Atlantydy, z tego samego modułu (`bo_wharf.py`, `KINDS`): szopa z bielonej cegły z błękitnym cokołem, orichalkiem i muszlą; fregata w perłowej bieli i błękicie z okuciami z orichalku, pasiastymi błękitnymi żaglami i spiralą muszli na rufie; syfon ognia Atlantydy (nasz kształt) na pokładzie dziobowym, widoczny, gdy jest orichalk (na pochylni) albo gdy stocznia dała fregacie ogień (na wodzie); sztaby orichalku na palecie; historie: latarnia, ołtarz z trójzębem, galion (STYL-BUDOWLI rozdz. 48a). Nowe materiały `painted_wood_white` i `painted_wood_blue` (paleta 108-109). Gdext: spacerujący ma pole `home` (tylko prezentacja, rdzeń bez zmian). Fregata na wodzie zamiast kapsuły.
- Odrzucone: osobny kadłub fregaty (wymiary i mechanika jak triera, L-133; różnica w wyglądzie wystarcza do rozpoznania); syfon zawsze widoczny (ogień zależy od orichalku).
- Nie sprawdzono: stoczni w demo wojska Atlantydy (jest w `demo_atlantis_army_build.json`, zrzut z miasta nie zrobiony); wyglądu na telefonie.

### 2026-12-02: Stocznia trier
- Polecenie właściciela: „Tak” na rekomendację: stocznia trier, ostatni warsztat z wiersza spisu assetów, wymaga wybrzeża i ma 100 pracowników.
- Decyzja: brukowana pochylnia schodząca do wody między nabrzeżami, triera na klockach stępkowych dziobem do morza w czterech stanach z postępu budowy (stępka, wręgi, poszycie ze świeżego drewna, gotowa smołowana z taranem, oczami, wysięgnikiem wioseł i ozdobą rufy), pusta po wodowaniu; drewno zużywane w miarę budowy, zbroje dla piechoty morskiej; brama z bloczkiem podnosząca deskę w pętli; historie: kotwice, ołtarz, żagiel (STYL-BUDOWLI rozdz. 48). Nowe pole gdext `make_progress` (postęp budowy budynków z `inputs_multi`, tylko prezentacja; rdzeń bez zmian). Nowy materiał `pitched_wood` (paleta 106). `bo_fishery.hull` i `boat_eye` dostały parametry kształtu; modele łowiska i nabrzeża jeżowców bez zmian (porównanie bajtowe).
- Polecenie właściciela w trakcie: „Iteruj trierę aż do osiągnięcia stanu z grafiki referencyjnej” (zdjęcie modelu triery). Decyzja: gotowa triera według zdjęcia: dno smołowane, pasy ochry i zielony pas, zielony dziób z dużym okiem o czerwonej tęczówce, skrzynia wysięgnika, dwa rzędy wioseł, jasny pokład z balustradą, maszt główny i pochylony maszt dziobowy z żaglami w czerwone i białe pasy, olinowanie, daszek sternika w pasy, ozdoba rufy z ochry i czerwony proporzec; kadłub węższy (0,86 → 0,76 m). Brama z bloczkiem przeniesiona nad rufę (maszt stoi na środku). Nowy materiał `painted_wood_green` (paleta 107). Poprawka `bo_fishery.hull`: otwarte poszycie (dwie warstwy) w `two_sided`, bo przeliczanie normalnych odwracało jedną warstwę i poszycia etapu 3 nie było w grze; zmienia też łódź łowiska w budowie (modele łowiska wyeksportowane ponownie, bez ruin).
- Polecenie właściciela: „Popraw jeszcze trierę - bardziej szczegółowa jak na referencji”. Decyzja: listwy burtowe, obramowanie i słupki skrzyni wysięgnika, płaskie pióra i rękawy wioseł, druga poręcz, gajtliny, toplinki, liny lików, głowica masztu z gałką, luki, stopa masztu, zwój liny, rumple, pałąki daszku, bogatsza ozdoba rufy z brązem (STYL-BUDOWLI rozdz. 48 pkt 2); tylko widok z bliska, widok z daleka bez zmian.
- Polecenie właściciela: „popraw malowania z przodu jak na referencyjnej; popraw i spasuj namiot z tyłu; dodaj reje i zwijanie żagli jak w łódce łowieckiej z naszego innego modelu; popraw ogon triery”. Decyzja: zielony panel dziobu z obrzeżem z ochry schodzącym do taranu; daszek na stopie wzdłuż pokładu; na pochylni reje opuszczone wzdłuż triery z żaglami zwiniętymi w pasy (jak łódź rybacka przy pomoście), postawione żagle zostają jako wariant `ship(furled=False)` dla triery na morzu; ogon jako wachlarz żeber z rufy (STYL-BUDOWLI rozdz. 48 pkt 2).
- Polecenie właściciela: „Ok poprawka, Triera nie na rei; Popraw jeszcze dziub”. Decyzja: reje wracają na wierzchołki masztów w poprzek triery, żagle podciągnięte pod nie w zwój w pasy z troczkami; dziób: szersza dziobnica z ochry zawinięta w zwój z brązowymi guzami, mały taran z brązu z kołnierzami, okrągłe belki kotwiczne z brązowymi guzami, balustrada do dziobu, stępka jako jedna rura (STYL-BUDOWLI rozdz. 48 pkt 2). Poprawka „ok”: postawiony żagiel łodzi rybackiej (`bo_fishery.rig`) w `two_sided`, bo przeliczanie normalnych odwracało pasy żagla (modele łowiska wyeksportowane ponownie, bez ruin).
- Polecenie właściciela: „Popraw jeszcze zielone malowanie, aby było równomiernie, na razie jest ząbkowane; uprość i zmniejsz trochę taran z brązu”. Decyzja: `bo_fishery.hull` dostał parametr `levels`, który przypina granice malowania do linii siatki (krawędzie biegną wzdłuż desek); taran: jedna głowica z jedną płetwą i krawędzią, krótszy o ok. 0,13 m i niższy (STYL-BUDOWLI rozdz. 48 pkt 2). Łodzie łowiska bez `levels` mają ten sam kształt (modele wyeksportowane ponownie, bez ruin).
- Polecenie właściciela (2026-12-03): „Zanim pójdziemy dalej to zrób jeszcze triremę na wodzie”. Decyzja: model `trireme` dla spacerującego `trireme` (okręt z `naval.cpp`) zamiast kapsuły: gotowa triera z postawionymi żaglami (wariant `ship(furled=False)` przewidziany wcześniej dla triery na morzu), wiosła w wodzie i wiosłowanie w pętli 2 s; `boot.gd` `BOAT_WALKERS` i `BOAT_MIDDLE` (środek modelu na polu 1,5). Odrzucone: żagle zwinięte i same wiosła (w bitwie triery szły bez żagli, ale w grze okręt pływa po mieście i patroluje; żagle w pasy czytają się z daleka jako triera gracza); fregata Atlantydy dalej z bryłą zastępczą.
- Odrzucone przy iteracji: wiosła sięgające poza pochylnię (wchodziłyby w sterty drewna i stojak wioseł; końce kończą się 1 m od osi, nad pochylnią); brama nad środkiem (krzyżowałaby się z masztem i żaglem).
- Odrzucone: kryta hala okrętowa nad pochylnią jak w Pireusie (dach zasłaniałby trierę w widoku gry z góry); triera w skali budynków (37 m nie mieści się na 6 m; skala 1:7,8).
- Nie sprawdzono: wyglądu na telefonie; stoczni w mieście demo (jest w `demo_build.json`, zrzut z miasta nie zrobiony); triery na wodzie w mieście demo (zrzut tylko na płacie wody w pokazie).

### 2026-12-02: Stoisko z rydwanami
- Polecenie właściciela: „Scalić i następny”. Wybór: stoisko z rydwanami, zamyka łańcuch stadnina, wytwórnia, stoisko; w ASSETY stało jako jeszcze bez modelu.
- Decyzja: stoisko bez lady z tym samym rydwanem co w stadninie i wytwórni, zapasowe koło na stojaku, markiza `bronze_cloth`, koło na chorągwi; nowy towar stoiska „rydwan” (bit 15); poprawka `stall_goods`: żywność tylko bity 6-14 (STYL-BUDOWLI rozdz. 18 pkt 12).
- Nie sprawdzono: wyglądu na telefonie; stoiska w mieście demo Atlantydy.

### 2026-12-02: Wytwórnia rydwanów
- Polecenie właściciela: „kontynuuj zgodnie z rekomendacją” (rekomendacja: wytwórnia rydwanów, bierze konie ze stadniny, potem jeden PR ze stadniną).
- Decyzja: hala w wyglądzie Atlantydy jak rafineria; drewno, konie przy żerdzi i gotowe rydwany przechylone na tył dyszlami w górę według zapasu (`chariot_slots`); praca w pętli: koło obracane na stojaku kołodzieja przy pudle rydwanu na kozłach; ten sam rydwan i koń co w stadninie; historie: nagroda, koła, jarzma (STYL-BUDOWLI rozdz. 47).
- Odrzucone: rydwany stojące na kołach z dyszlami na ziemi (cztery zajęłyby całe podwórze; przechowywane na sztorc, jak w źródłach wazowych).
- Nie sprawdzono: wyglądu na telefonie.

### 2026-12-02: Konie, rydwan grecki, siano, zwierzęta padają martwe
- Polecenie właściciela: „popraw konie; dodaj więcej koni zależnie od obłożenia; popraw rydwan na faktyczny rydwan grecki - szczegółowy; popraw siano w koźle; zadbaj o materiały i spis - podczas zawalania koń rozpada się jakby był z porcelany - zwierzęta mają po prostu padać martwe”.
- Decyzja: koń z jednej bryły tułowia o zmiennym przekroju, szyja rurą po łuku, głowa z czaszki i twarzy, nogi ze stawami; konie w hodowli na podwórzu według obsady (1-3, `staffing`), wybieg bez zmian (konie gotowe do odbioru, według zapasu); rydwan (po „popraw rydwan” ze zdjęciem wzoru) z kołami o dziesięciu szprychach i okutą obręczą, zamkniętym malowanym pudłem w kształcie D ze złotą winoroślą, pałąkami z tyłu i długim dyszlem z pierścieniami i głową barana; siano luźne i źdźbliste; nowa klasa materiału „ciało” dla sierści zwierząt i `Builder.animal`: zwierzę w ruinie jest jednym kawałkiem, przewraca się i leży (konie i krowy; zagroda bydła przeeksportowana). STYL-BUDOWLI rozdz. 12 pkt 6a, rozdz. 46.
- Odrzucone: więcej koni na wybiegu niż 6 (wybieg pokazuje zapas rdzenia, do 6); „obłożenie” jako zapas pszenicy (pszenica ma swoje worki).
- Nie sprawdzono: wyglądu na telefonie; owiec i kóz w ruinach (są osobnymi obiektami bez ruin).

### 2026-12-02: Stadnina i wybieg
- Polecenie właściciela: „Scalić i następny”. Wybór: stadnina, bo daje konie wytwórni rydwanów, stoisku trenera koni i hipodromowi (powinna powstać przed nimi), dla obu kultur.
- Decyzja: stajnia pod strzechą (hodowla) z korytem i koniem pijącym w pętli, worki pszenicy według zapasu; wybieg osobnym modelem 3 × 3 stawianym przez grę obok stadniny według obrotu jak w rdzeniu, brama do stadniny, do sześciu koni według zapasu; nowy model konia w trzech maściach i cztery materiały (STYL-BUDOWLI rozdz. 46). Poprawka `footprint`: rozmiar „4×4+ 3×3” czytany był jako 4 × 43.
- Odrzucone: jedna bryła stadniny z wybiegiem (rdzeń kładzie wybieg przy pierwszym rzędzie lub kolumnie, przy dwóch obrotach bryła musiałaby być lustrzana); konie na wybiegu jako chodzące zwierzęta (dziś wybieg pokazuje zapas, jak zagroda bydła).
- Nie sprawdzono: wyglądu na telefonie odniesienia; stadniny w mieście demo (nie ma jej w scenariuszu).

### 2026-12-02: Rafineria orichalku
- Polecenie właściciela: „kontynuuj zgodnie z rekomendacją” (rekomendacja: rafineria orichalku, ostatni brakujący warsztat, potem jeden PR z warsztatem czarnego marmuru); potem „trójząb oprzyj o ołtarzyk. Upewnij się, że workflow wytwarzania orychalku jest spójny - innymi słowy, daj ten sam piec co do brązu, a sztaby zrób skrząco czerwone pamiętając o zasadzie materiałów”.
- Decyzja: rafineria to odlewnia (rozdz. 37) z orichalkiem: te same funkcje `bo_foundry.py` z parametrem metalu (eksport odlewni po zmianie bajt w bajt taki sam), własny dom w wyglądzie Atlantydy (bielona cegła, błękitny cokół, orichalk na drzwiach, muszla na szczycie) i historie (ołtarzyk Posejdona z opartym trójzębem, waga, muszla). Orichalk zmienia kolor materiału na skrzący czerwony (0,86; 0,26; 0,18) z błyskami w shaderze; płynny orichalk to nowy materiał `molten_orichalc` (paleta 102 kolory). STYL-BUDOWLI rozdz. 45.
- Odrzucone: stępa z tłuczkami i piec tyglowy (pierwsza wersja; niespójna z odlewnią); osobny czerwony kolor tylko dla sztab (zasada materiałów: sztaba jest z orichalku, więc zmienia się materiał); turkusowa dachówka (kolor dachu według funkcji).
- Nie sprawdzono: wyglądu na telefonie odniesienia; skrzenia w ruchu na telefonie.

### 2026-12-01: Warsztat czarnego marmuru
- Polecenie właściciela: „ok, następny budynek”. Wybór: warsztat czarnego marmuru, ostatni brakujący warsztat dostępny dla obu kultur, najbliższy kamieniarni (ten sam mechanizm w S-008).
- Decyzja: dom z kamienia łamanego z ościeżami i narożnikami z czarnego marmuru, blok na saniach z wałkami cięty na płyty (stan jak w kamieniarni, `masonry_slots` z parametrem towaru), polerowanie płyty kamieniem szlifierskim w pętli 6 s, wypolerowane bloki według zapasu, historie: obelisk, posadzka, naczynia (STYL-BUDOWLI rozdz. 44).
- Odrzucone: wiata jak w kamieniarni (dwa budynki z tym samym blokiem wyglądałyby jak jeden w innym kolorze); stół z szachownicą (cienkie płyty kamienia potok pogrubia, płytki znikały pod blatem).
- Nie sprawdzono: wyglądu na telefonie odniesienia.

### 2026-12-01: Młot Hefajstosa, stojaki narzędzi, makieta świątyni
- Polecenie właściciela: „popraw model świątyni w 41”, „popraw akcesorium młotek we wszystkich budynkach - zrób go takiego bardziej hefajstosowego”, „dodaj więcej narzędzi jako akcesoria do aplikowalnych budynków (np. tam gdzie jest młotek)”.
- Decyzja: wspólny moduł `bo_tools.py` (STYL-BUDOWLI rozdz. 43): młot kowalski z kutą głową (lico, przewężenie, oko, klinowy rąb) w pętlach zbrojowni, mennicy i pracowni rzeźbiarskiej, na trzech ołtarzykach Hefajstosa (brąz) i na straganie z bronią; stojaki z narzędziami według rzemiosła w zbrojowni, mennicy, pracowni rzeźbiarskiej, odlewni, kamieniarni i gildii. Makieta świątyni w gildii: dorycka, trzy stopnie, perystaza 6 × 9, tryglify, tympanony, akroteria (rozdz. 42).
- Odrzucone: żelazny młot zamiast drewnianych pobijaków kamieniarzy (inne narzędzie); makieta z `marble` (materiał z grubością płyty: gzyms 1,2 cm rósł do grubości kamienia i przykrywał dach), wybrano `plaster` jako drewno bielone gipsem.
- Nie sprawdzono: wyglądu narzędzi na telefonie odniesienia.

### 2026-12-01: Gildia rzemieślników
- Polecenie właściciela: „Ok zostawiamy gałąź i dajemy następny budynek” (po scaleniu PR #1; następny w ASSETY po zbrojowni: Artisans' Guild, Z:117).
- Decyzja: dom cechu z kamienia pod brązową dachówką z wieńcem nad drzwiami, żuraw z dwóch nóg z kołowrotem, który w pętli pracy podnosi i opuszcza marmurowy bęben kolumny, zapas budowniczych (dachówki, belki, bębny), stojak z narzędziami, trzy historie: plany, model świątyni, narzędzia (STYL-BUDOWLI rozdz. 42). Bez towaru: gildia wysyła rzemieślników, stan modelu to tylko praca.

### 2026-12-01: Przegląd punktów 13a, 13b i 14 wszystkich budynków
- Polecenie właściciela: „Tak” (na rekomendację: przegląd budynek po budynku z planszą zrzutów).
- Wynik: 35 budynków w wariancie podstawowym, 210 renderów (kamera gry, przód, wschód, tył, góra, dół). 13a: zdobienia z rozdz. 2 i rozdziałów kategorii są w kodzie każdego budynku (budynki publiczne pełny zestaw, warsztaty i hodowla prosto według gęstości zamożności, chaty pod strzechą bez antefiksów z zapisu w rozdziałach). 13b: wejścia wolne; tartak i mennica obejrzane z bliska, przechodzą. 14: bez dziur od dołu i w szczytach. Do poprawy nic. Plansza do oceny: artefakt „Przegląd budynków” (rendery i werdykty).

### 2026-12-01: Ciepły marmur
- Polecenie właściciela: „tak zrób tak” (rekomendacja: marmur w grze wychodził prawie biały w pełnym słońcu, kolumnada obserwatorium traciła rysunek).
- Decyzja: kolor `marble` w palecie z (0,95; 0,94; 0,90) na ciepły kremowy (0,91; 0,86; 0,77), jaśniejszy od wapienia `stone`; zmiana w `bo_asset.py`, `building.gdshader` i podglądzie naraz. Dotyczy wszystkich elementów z marmuru (obserwatorium, mennica, fontanny, ołtarze, posadzki, rzeźby); modele bez nowego eksportu, bo niosą tylko numer koloru.

### 2026-12-01: Obserwatorium w stylu Atlantydy
- Polecenie właściciela: „Obserwatorium przerabiasz w stylu załącznika i to będzie nasz następny punkt” (obraz okrągłego obserwatorium, analiza bez kopiowania); zgoda na zostawienie `roof_tile` jako terakoty naczyń; przegląd punktów 13a, 13b i 14 budynek po budynku jako kolejny krok.
- Decyzja: okrągła budowla na podium z trzech stopni, kolumnada wokół bębna z ciosów marmuru pod pierścieniowym dachem z turkusowej dachówki, orichalkowe drzwi, taras ze sferą armilarną obracającą się w pętli pracy, ogród z cyprysami i basenem (STYL-BUDOWLI rozdz. 41). Pierwszy pełny model atlantydzki: nowy materiał `roof_turquoise` (rozdz. 6 zapowiadał nowe kolory przy pierwszym modelu), dach Atlantydy turkusowy zamiast łupkowego błękitu nauki. Nowa funkcja okrągłego dachu z dachówki (`ring_roof`); kontrola posadzki liczy tylko miejsca w zasięgu próbek dachu.

### 2026-12-01: Posadzka pod każdym otwartym dachem
- Polecenie właściciela: „dopilnuj, że każdy tego typu budynek ma posadzkę. Wylistuj te, które nie mają”.
- Decyzja: reguła w STYL-BUDOWLI rozdz. 3 pkt 5a i kontrola przy eksporcie (`Builder.bare_ground`, dowód w `test_checks.py`): pod dachem na słupach lub kolumnach grunt widoczny od strony kamery leży pod posadzką albo pod czymś, co stoi na ziemi. Audyt znalazł gołą ziemię w kamieniarni, pracowni rzeźbiarskiej, tłoczni oliwy, winiarni i zagrodzie bydła (wiata z mięsem, daszek nad żłobem); pierwsze pięć miejsc dostało posadzkę z płyt (`D.workshop_floor`, rzeczy pod dachem w `b.raised`). Daszek nad żłobem zostaje z ubitą ziemią ze ściółką jako jawny wyjątek (`b.earth`); właściciel zatwierdził (2026-12-01: „zgoda”).
- Podgląd: kamieniarnia, tłocznia oliwy, winiarnia i zagroda bydła z bydłem przeniesione z pełnego starego podglądu (limit 256 MiB) do nowego, z posadzkami (właściciel 2026-12-01: „zgoda”).

### 2026-12-01: Zbrojownia otwarta, mieniący się żar, kucie miecza
- Polecenie właściciela: „Przerób na budynek po całej szerokości działki, otwarty; kowadło, żar i woda są w środku. Żar w palenisku się mieni. Animację przerób na uderzanie rozgrzanego miecza o kowadło”.
- Decyzja: otwarta kuźnia na całą szerokość działki, mury od północy i zachodu, otwarty front i wschód (strony kamery); palenisko pod zachodnią ścianą z kopcem żarzących się brył, kowadło z rogiem i miecz w szczypcach, koryto we wschodniej części; nowy materiał `hot_metal` (kolor 99, tylko w czasie pracy), shader żaru z dwoma ziarnami szumu (żar mieni się we wszystkich budynkach); młot spada na miecz osiem razy na pętlę, iskry przy każdym uderzeniu (STYL-BUDOWLI rozdz. 40). Posadzka z nieregularnych płyt kamiennych w całej hali, wierzch 12 cm (właściciel: „brakuje jeszcze posadzki”).

### 2026-12-01: Zbrojownia
- Polecenie właściciela: „Ok, następny budynek” (kolejny warsztat: Armory, Z:147).
- Decyzja: kuźnia z odlewni pod brązową dachówką, przed nią palenisko z żarem i miechem z koziej skóry, kowadło z trzpieniem, na którym młotek wyklepuje skorupę hełmu w pętli, sztaby brązu według zapasu (do 3), gotowe hełmy korynckie z tarczami według zapasu (do 4), koryto z wodą, trzy historie (STYL-BUDOWLI rozdz. 40). Hełm, tarcza i pancerz z modułu straganu z bronią (`bo_market`), bez nowych materiałów; stan z `input_loads` i `output_loads`, gdext bez zmian.

### 2026-11-30: Mennica
- Polecenie właściciela: „Ok następny budynek” (kolejny budynek wydobycia: Mint, Z:53).
- Decyzja: mały dom z kamienia z portykiem czterech kolumn pod brązową dachówką, stół z monetami pod portykiem od 200 jednostek srebra, kowadło z matrycą i młotem w pętli i kociołek srebra na podwórzu (pod portykiem okap zasłaniał pracę), kosze rudy srebra po 75 jednostek, trzy historie (STYL-BUDOWLI rozdz. 38). Monety idą prosto do skarbca (rdzeń), więc nie ma towaru na wóz; stan z `fruit_units["silver"]`, gdext bez zmian. Nowe materiały `silver_ore` i `silver`.

### 2026-11-30: Odlewnia: kopce brył, piec kopulasty z ogniem, dymem i wylewem brązu
- Polecenie właściciela: „kupę węgla zamień na prawdziwą kupę węgla, dodając materiał, ciężar i kształt; podobnie z surową miedzią; zwiększ piec i daj mu efekt buchającego żaru oraz pulsowanie ognia w animacji … okrągły, kopulasty piec z kamienia lub cegły z kominem u góry, w którym płonie ogień i z którego wydobywa się dym podczas pracy; musi być miejsce na wylewanie stopionego brązu”.
- Decyzja: kopce z pojedynczych brył układanych na sobie (mapa wysokości), materiały `charcoal` i `copper_ore` z ciężarem bryły i kopca i opisem kształtu; piec z kamiennego cokołu, ceglanej kopuły i komina, palenisko w łuku od kamery, otwór spustowy z rynną i formą; nowe materiały `flame`, `smoke`, `molten_bronze` widoczne tylko przy pracy, świecenie ognia, żaru i metalu w shaderze, dym rzednie z wysokością (STYL-BUDOWLI rozdz. 37 pkt 2a, 3, 3a, 6). Żar świeci teraz we wszystkich budynkach (wędzarnia, ognisko straży, kocioł lecznicy, mleczarnia).

### 2026-11-30: Odlewnia
- Polecenie właściciela: „Jak skończysz to następny budynek” (kolejny budynek wydobycia: Foundry, Z:53-54).
- Decyzja: kuźnia z kamienia pod brązową dachówką, kosze rudy miedzi od górników, gliniany piec szybowy z żarem, dwa miechy ze skóry w pętli, sztaby brązu w kształcie skóry wołu na wóz, węgiel drzewny, trzy historie (STYL-BUDOWLI rozdz. 37). Stan jak w tartaku z wzorca oryginału (S-008, eZeus `efoundry.cpp`): ruda poniżej ładunku z `fruit_units`, brąz z `output_loads`; wspólna funkcja `extraction_slots`. Nowe materiały `copper_ore` i `charcoal`. Model w nowym podglądzie (decyzja przy tartaku).

### 2026-11-30: Tartak
- Polecenie właściciela: „Ok, następny budynek” (kolejny warsztat wydobycia po kamieniarni: Timber Mill, Z:54).
- Decyzja: chata pod brązową dachówką, kłody od drwali na legarach, kłoda na kozłach rozpiłowywana piłą ramową w pętli, tarcica na wóz w stosach na krzyż, drewno opałowe z pieńkiem, trzy historie (STYL-BUDOWLI rozdz. 36). Stos kłód pokazuje surowe drewno w budynku jak w oryginale (S-008, eZeus `eresourcecollectbuilding.cpp`): u nas jednostki poniżej ładunku, które rdzeń już trzyma (`fruit_units["wood"]`, 25 na kurs), więc bez założeń i bez zmian w rdzeniu.
- Podgląd modeli (artefakt) doszedł z tartakiem do ok. 253 z 256 MiB limitu wersji; właściciel: „na dalsze budynki założymy nowy plik”. Kolejne budynki trafiają do nowego podglądu, obecny zostaje z budynkami do tartaku włącznie.

### 2026-11-30: Kamieniarnia
- Polecenie właściciela: „ok, następny budynek” (pierwszy budynek przemysłu: Masonry Shop, Z:52).
- Decyzja: wiata warsztatu z brązowej dachówki na murze z kamienia łamanego, blok marmuru cięty na płyty, ława z młotkiem i dłutem w pętli, bloki marmuru według zapasu, trzy historie (STYL-BUDOWLI rozdz. 35). Blok według płyt, które zostały, jak w oryginale (S-008, eZeus `emasonryshop.cpp`); rdzeń liczy tylko stałe tempo, więc obraz liczy miesiące pracy od postawienia budynku [ZAŁOŻENIE L-102, tylko obraz].

### 2026-11-30: Zagroda bydła w układzie z rysunku właściciela, bydło w proporcjach bydła
- Polecenie właściciela: „krowa i byki wymagają poprawy”; „zagrodę bydła przerób na taką w stylu z załącznika (kolor dachu do potwierdzenia) - w każdym razie krowy/byki są w wydzielonej sekcji budynku, widać też zapas siana dla zwierząt zależny od obłożenia”. Dach: dachówka terakota (odpowiedź właściciela). Siano: „tak jak w definicji oryginalnej gry”.
- Decyzja: dom pasterza pod dachówką, sekcja bydła w otynkowanych murach z trzema miejscami przy żłobie pod daszkiem, dziedziniec w niskim murze (STYL-BUDOWLI rozdz. 34). Obłożenie 0-3 jak w oryginale (S-008, eZeus `ecorral.cpp`: do 3 sztuk w zagrodzie, obraz według liczby); krowa i jej siano na każdym zajętym miejscu. Nasz rdzeń nie trzyma sztuk w zagrodzie (ubój na łące, L-132), więc pole gdext `penned` liczy dorosłe sztuki gotowe do uboju bez byka, najwyżej 3 [ZAŁOŻENIE, tylko obraz]. Rekomendacja na osobną gałąź: ubój w zagrodzie jak w oryginale (pasterz prowadzi sztukę do zagrody, do 3 naraz), zmiana symulacji.
- Bydło: dłuższy, skrzyniowy tułów, krótsze nogi grubsze u góry, szyja wyrastająca z piersi, większa głowa, rogi lira u krowy, grubsze do przodu u byka; na łące skala 0,82.

### 2026-11-30: Zagroda bydła i bydło
- Polecenie właściciela: „robimy następny budynek” (kolejny budynek hodowli po mleczarni: zagroda bydła dodatku, Corral, P:7).
- Decyzja wykonawcza: `tools/blender/bo_corral.py`: obora z cegły mułowej pod strzechą, wybieg z żerdzi z krową przy żłobie (pętla: szyja, głowa, ogon), koryto z wodą, stóg siana, wiata z udźcami wołowiny według `output_loads` (`crate_slots("meat")`); historie ołtarzyk Hery, cielę, jarzmo. Bydło jako model na kafelku łąki w trzech maściach z identyfikatora i byk; nowe pole gdext `bull` (pierwsza sztuka zagrody według id, ta sama reguła co `husbandry.cpp`; tylko prezentacja). Nowe materiały `cattle_brown`, `cattle_black`, `cattle_fawn`. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 34.

### 2026-11-30: Mleczarnia i koza
- Polecenie właściciela: „ok, lecimy z następnym budynkiem” (kolejny budynek hodowli po zgrzeblarni: mleczarnia, Dairy, Z:44).
- Decyzja wykonawcza: `tools/blender/bo_dairy.py`: chłodna izba serowni z kamienia pod strzechą, zagroda z plecionek (wspólne `bo_carding.hurdles`) z kozą dojoną do skopka, kocioł mleka nad ogniem z mieszadłem, stół z koszykami skrzepu; pętla kozy przy drabince i mieszadła; pary serów według `output_loads` (`crate_slots("cheese")`); historie twaróg, ołtarzyk Pana, koźlęta. Koza jako model na kafelku łąki: wymię w 2 stanach z pola gdext `fleece` (to samo `days_to_ready`, bez zmiany gdext), skubanie w pętli, spacer jak owca (`sheep_pose`). Nowy materiał `milk`. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 33.

### 2026-11-30: Spacer i obrót owiec
- Polecenie właściciela: „Kierunek owiec: losowy obrót oraz spacer owcy po identyfikatorze w grze”.
- Decyzja wykonawcza: `boot.gd` `sheep_pose(id, sekundy)`: dwa miejsca skubania i cykl z identyfikatora, przejście między nimi, obrót w stronę marszu; model owcy ustawiany co klatkę (`sheep_models`). Tylko prezentacja, symulacja i jej hash bez zmian. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 32 pkt 7.

### 2026-11-30: Zgrzeblarnia i owca
- Polecenie właściciela: „następny budynek”; wybór: „Gręplarnia (Recommended)” (w danych: zgrzeblarnia, Carding Shed).
- Decyzja wykonawcza: `tools/blender/bo_carding.py`: magazyn pod strzechą, zagroda z plecionek z owcą strzyżoną nożycami, ława z zgrzebłami; pętla nożyc i zgrzebła; bele runa według `output_loads` (`crate_slots("fleece")`); historie farbiarnia, krosno, ołtarzyk Ateny. Owca jako model na kafelku łąki: runo w 3 stanach z nowego pola gdext `fleece` (`days_to_ready`), skubanie trawy w pętli. Krosno dostało widok z daleka. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 32.
- Nie sprawdzono: owiec w mieście demo (stan runa z rdzenia na żywo); obrotu owiec (stoją wszystkie w jednym kierunku).

### 2026-11-30: Winiarnia
- Polecenie właściciela: „wracamy do naszego potoku budynków, następny budynek”; wybór: „Winiarnia (Recommended)”.
- Decyzja wykonawcza: `tools/blender/bo_winery.py` na hali i wiacie tłoczni; kamienny basen do deptania z drążkiem i linami, rynna do kadzi w ziemi, otwarty dzban fermentacji z wiosłem; pętla 8 s (wiosło, ślady stóp, liny); kosze winogron i amfory wina według `input_loads`/`output_loads` (`press_slots` z rodzajem surowca i wyrobu); historie dolia, rodzynki, ołtarzyk Dionizosa. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 31.
- Nie sprawdzono: drążka i lin z kamery gry (zasłania je dach wiaty); winiarni w mieście demo.

### 2026-11-30: Strzecha warstwami, sowa Ateny, hełmy korynckie i manekin
- Polecenie właściciela: „popraw słomowość wszystkich słomianych dachów w budynkach; w chacie ogrodników na ołtarzyku Ateny popraw to zwierzę; na agorze z uzbrojeniem popraw manekina ze zbroją oraz hoplickie hełmy”.
- Decyzja wykonawcza: `thatch_roof` kryje połacie 5 pasami źdźbeł (co 3 cm, `_thatch_courses`) zamiast niewidocznych zagnieżdżonych brył; w ruinie źdźbła nie są cięte i 4 z 10 odlatuje (budżet ruin 120 tys. trójkątów). Sowa jako pójdźka z monet ateńskich (bez pęczków piór na uszach). Hełm koryncki z osłoną twarzy z blach z otworami na oczy i szczeliną, ciemna wyściółka w otworach. Manekin: pancerz anatomiczny (`_cuirass`), lniane pteryges.
- Nie sprawdzono: wszystkich budynków ze strzechą z bliska (obejrzane: chata ogrodników).

### 2026-11-30: Agory w kolorach sprzed zmiany materiałów
- Polecenie właściciela: „Sprawdź agory, mają rozjechane kolory, chcę, żeby miały dokładnie takie jak przed zmianą mappingu kolorów i materiałów”.
- Decyzja wykonawcza: materiał zostaje według rzeczy (R-019), kolor wraca do sprzed B-036 przez materiały tego samego rodzaju w starym kolorze (wzorzec `painted_wood` w kolorze `blue_paint`); paleta 85 z 128. Agory w przeglądarce złożone od nowa z aktualnych modeli. B-037.
- Skutek poza agorami: środek żółtego kwiatu wraca do koloru ochry we wszystkich budynkach (tak było przed B-036); podściółka pod serem i mięsem w spichlerzu w kolorze ziarna, jak przed B-036.

### 2026-11-30: Okno frontowe chat sadowników i ogrodników na środku
- Polecenie właściciela: „W chacie sadowników i ogrodników popraw okno z przodu przy drzwiach, aby było na środku ściany”.
- Decyzja wykonawcza: front 2,4 m z drzwiami na środku zostawiał na zachód od drzwi 0,8 m; okno wyśrodkowane w tym odcinku weszłoby w grubość ściany bocznej (kontrola narożników, B-034). Drzwi przesunięte o 0,4 m na wschód (x 1,5-2,3 m), okno na środku odcinka narożnik-drzwi (po 0,43 m z obu stron, liczone w `house` z `DOOR` i `FRONT_WINDOW`). Za ścieżką przesunięte: bezmian, kosze winogron, doniczka przy drzwiach.

### 2026-11-30: Okna w bocznych ścianach na środku
- Polecenie właściciela: „przesuń boczne okno tłoczni na środek ściany, dodaj to jako warunek dla bocznych okien”.
- Decyzja wykonawcza: kontrola `side_windows_off_centre` w `_room` (eksport przerywa się, audyt `SIDEWIN`), zapis `"mid"` w `Wall.window`, test w `test_checks.py`. Audyt znalazł 14 rodzajów budynków z oknem poza środkiem (domy poziomów 2-4, 6, 7, tłocznia, chaty myśliwych, łowisko, nabrzeże jeżowców, chaty sadowników i ogrodników, biuro utrzymania, strażnica); wszystkie przestawione. W strażnicy stojak z włóczniami i tablica ogłoszeń przesunięte na północ, żeby nie zasłaniały okna.
- Nie sprawdzono: wszystkich historii każdego budynku z boku; obejrzane tłocznia, domy 3, 6, 7, strażnica (bronie, dyby).

### 2026-11-30: Tłocznia oliwy: walce młyna, płynna pętla, wiata pod okapem
- Polecenie właściciela: „Popraw walce prasy i płynność animacji bo narazie ją przerywa (w tym moździerzu); wiata wcina się w dach”.
- Decyzja wykonawcza: przyczyna przerwy to pół obrotu na pętlę (shader wygładza ostatnią klatkę do pierwszej, walce przeskakiwały o 180°): pętla 8 s z pełnym obrotem, prasa dwa razy po 4 s. Półkuliste kamienie zastąpione walcami toczącymi się bez poślizgu, każdy w swojej grupie, z żelaznym krzyżem. Wiata obniżona (okap 1,66 m, wysoka krawędź 1,88 m) pod okap szczytu hali.

### 2026-11-30: Tłocznia oliwy: mocny docisk prasy, więcej oliwy
- Polecenie właściciela: „Zwiększ [ruch] tłoczni, niech obciążone drewno wyraźnie i mocno go naciska. Dodaj więcej oliwy do basenu”.
- Decyzja wykonawcza: belka leży na klocku i w pętli ściska stos do 70% wysokości z rozpłaszczeniem worków; lina i obciążnik w osobnej grupie wiszą pionowo. „Basen” odczytany jako misa młyna (widoczna z kamery): oliwa 6 cm nad dnem, z miazgi wystaje grzbiet; kadź przeniesiona na wschód od łoża, w zasięgu kamery, pełna po brzegi; oliwa w rowku łoża i na wylewce.

### 2026-11-30: Tłocznia oliwy
- Polecenie właściciela: „Ok, zróbmy następny budynek”; wybór: „Tłocznia oliwy (Recommended)”.
- Decyzja wykonawcza: `tools/blender/bo_press.py`: hala pod dachówką, wiata z prasą belkową i obciążnikiem, młyn z dwoma kamieniami w pętli; kosze oliwek (do 3) i amfory oliwy (do 4) według `input_loads`/`output_loads` (`press_slots`); historie kadzie, pitosy, wytłoki. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 30.
- Nie sprawdzono: tłoczni w mieście demo na zrzucie z gry (zrzut z pokazu modeli).

### 2026-11-30: Chata ogrodników, drzewo oliwne i winorośl
- Polecenie właściciela: „Pięknie, robimy następny budynek”; wybór: „Chata ogrodników (Recommended)”.
- Decyzja wykonawcza: `tools/blender/bo_growers.py` na domu chaty sadowników (`bo_orchard.house`); kosze oliwek i winogron osobno według `fruit_units` (`growers_slots`), sito na trójnogu w pętli; historie ołtarzyk Ateny, ołtarzyk Dionizosa, przycinanie; drzewo oliwne i winorośl z 6 fazami (`tree_slots`). Nowe materiały `olive_leaves`, `olive_ripe`, `grape_unripe`. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 29.
- Nie sprawdzono: winorośli w mieście (demo stawia drzewa oliwne; winorośl dopiero jeśli scenariusz ją ma).

### 2026-11-30: Sad pomarańczy: chata sadowników i drzewo
- Polecenie właściciela: „Następny budynek to sądy pomarańczy z tego co sugerowałeś”.
- Decyzja wykonawcza: `tools/blender/bo_orchard.py`: chata z domem pod strzechą, skrzyniami według ładunków (`crate_slots`) i bezmianem w pętli, historie ołtarzyk Hery, szkółka, wózek; drzewo z 6 fazami owoców według dojrzałości z rdzenia (`ripeness`, nowe pole gdext, `tree_slots`). Nowe materiały `orange_unripe` (zielona pomarańcza) i `lath` (listwa skrzyń). Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 28.
- Nie sprawdzono: sadu w mieście demo Atlantydy (zrzut miasta jest z innego demo); wydajności wielu drzew naraz na telefonie (drzewo 27 tys. trójkątów z bliska).

### 2026-11-29: Kontrola materiałów tej samej klasy; oko łodzi według zdjęcia
- Polecenie właściciela: „Popraw oczy na łodzi na takie jak w załączniku; dodaj przypadki z tą samą klasą materiału aby były wykrywane; uruchom kontrolę materiałów na kodzie”.
- Decyzja wykonawcza: rodzaj (`only`) dla wszystkich materiałów rzeczy (tkaniny, wełna, skóra, słoma, trzcina, ciecze, ziarno, sól, żar, ziemia, gąbka, rośliny, żywność), towary według swoich materiałów, kontrola drobin z drewna, kontrakt funkcji malujących; nowe materiały `red_paint`, `sponge`, `black_paint`, `dark_flesh`, `horn` (paleta 72 z 128). Oko łodzi: migdał w czarnym obrysie z ostrogą, białko, morska tęczówka, czarna źrenica, warstwy na krzywiźnie burty.
- Nie sprawdzono: drewna i metalu w roli innej rzeczy (wycinki szyldu, ziemia z drewna): te materiały nie mają rodzaju, bo budują większość budynku.

### 2026-11-29: Trzy warstwy, żeby materiał od razu był właściwy
- Polecenie właściciela: „Pomyślmy co zrobić, żeby w przyszłości od razu definiować już te braki”, po rekomendacji „Tak, zrób wszystkie trzy warstwy”.
- Decyzja: (1) eksport przerywa się na powłoce bez podparcia (`Builder.unlaid_coats`); (2) materiały kwiatów i żywności mają w tabeli `only`, a eksport przerywa się, gdy pojawią się poza funkcją oznaczoną `@makes`, blokiem `with b.making` albo towarem lub dobrem; (3) zasada w liście z rozdz. 3 (pkt 12a), brief agenta w `CLAUDE.md` wskazuje rozdz. 12 pkt 8a i 27, raport pokazuje zmianę wiersza w spisie materiałów. Rozdzielenia koloru od materiału w kodzie nie robimy (przepisanie wszystkich wywołań).
- Nie sprawdzono: czy kontrola powłok nie jest za ostra dla przyszłych modeli z bardzo zakrzywionymi powierzchniami (tolerancja 4 cm, połowa wierzchołków).

### 2026-11-29: Materiał według rzeczy, nie koloru; paleta 128
- Polecenie właściciela: „Sprawdźmy teraz wstecz czy wszystkie budynki mają zdefiniowane materiały gęstości etc”, po raporcie „Tak napraw zgodnie z rekomendacją”.
- Decyzja: 78 miejsc z materiałem wybranym dla koloru poprawione (B-036); nowe materiały żar, sól, malowana deska. Wykonawczo także: paleta z 64 do 128 miejsc (okiennice malowane ochrą potrzebowały czwartego miejsca, a eksport i tak obejmował wszystkie modele), przy tym wełna i ciemne płótno; flaga `tears` (lista `soft` shadera z tabeli); rozdz. 27 przewodnika ze spisem materiałów każdego budynku, pilnowany przez `check_models.py`.
- Zmienia wygląd: antefiksy z ochry na terakotę, winogrona z morskiej farby na fiolet, kolory motków i girland pasterzy, mozaika fontanny (kamień turkusowy i różowy), pyszczek dzika i jasne futro jelenia, żar jednolity.
- Nie sprawdzono: zawalenia budynków po zmianie (ruiny przeliczone, nie oglądane wszystkie).

### 2026-11-29: Nabrzeże jeżowców na module łowiska
- Polecenie właściciela: "zrób od razu poławiaczy jeżowców jak doradzałeś" (rekomendacja: ten sam kod co łowisko).
- Decyzja wykonawcza: `urchin_quay` w `tools/blender/bo_fishery.py` (`build_urchin`): chata i nabrzeże łowiska, schody do wody zamiast pomostu, do 5 koszy jeżowców według `output_loads` (`boot.gd` `urchin_slots`), w pętli kosz płukany w morzu; historie ołtarzyk Posejdona, skorupy, gąbki. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 26.
- Nie sprawdzono: nabrzeża w mieście demo (stawiane od dnia `INDUSTRY`, zrzut miasta jest wcześniej); brodzących zbieraczy (spacerujący to wciąż kapsuły).

### 2026-11-29: Magazyn: 8 przegród z towarem widocznym z góry, trzy historie
- Polecenie właściciela: "Budujemy następny budynek według naszych zasad budowania"; wybór: "Magazyn (Rekomendacja)".
- Decyzja wykonawcza: magazyn 3×3 jak w oryginale (S-008, eZeus `ewarehouse.cpp`): kantor na jednym kaflu, 8 przegród po 4 ćwiartki; stała kolejność towarów z `data/goods.json`; historie drewniany, kamienny, z żurawiem. Kodowanie pól wspólne ze spichlerzem (vec4, 8 bitów na pole, 21 kodów towarów), spichlerz wyeksportowany ponownie. Szczegóły: `docs/STYL-BUDOWLI.md` rozdz. 14.
- Zmiana koloru: runo leży na podkładzie z kamienia (jasny, odróżnia się od lnu worków).

### 2026-11-29: Fontanna: przechylone misy na razie zamiast lwów
- Decyzja: historia „lew” zastąpiona historią „misy” (`fountain_bowls`): cztery przechylone misy z brązu na filarze, napełniane z rurek, przelewające się do basenu. Rzeźbiona głowa lwa zostaje w kodzie na później.
- Powód: właściciel: „Na razie zastąp lwy przechylonymi misami z wodą”.
- Wdrożone: `tools/blender/bo_fountain.py` (`_tilted_bowl`), `bo_sculpt.revolve`, `boot.gd` `BUILDING_STORIES`, przeglądarka modeli.

### 2026-11-28: Fontanny obrośnięte; nieregularny bruk także na drodze o wysokiej atrakcyjności
- Decyzja: każda fontanna w rabatach z krzewami i kwiatami (układ z nazwy modelu, każda inna), posadzka z nieregularnego bruku; ten sam bruk pokazuje droga, gdy atrakcyjność jej kafla przekracza 3.
- Powód: właściciel: „Każda fontanna obrośnięta różnymi krzewami i grządkami kwiatów po bokach. Podłoga to wysokiej jakości nieregularny bruk, który będzie używany do wyższej jakości bruku po spełnieniu wymagania większej atrakcyjności obszaru”. Mechanika jest w referencji (Z:156; próg 3 z S-008, eZeus `eRoad::getTexture`), więc 1:1, tylko obraz.
- Wdrożone: `tools/blender/bo_garden.py`, `bo_fountain.py`, `game/shaders/ground.gdshader`, `boot.gd` `road_look`, `_update_roads`, test w `test_ui.gd`, `docs/gameplay/20-atrakcyjnosc-i-budynki.md`, `STYL-BUDOWLI.md` rozdz. 16.
- Nie sprawdzono: wydajności shadera bruku na telefonie; łagodnego przejścia między kaflem zwykłym a brukowanym (dziś granica kafla).

### 2026-11-28: Fontanna: pełna i płynąca tylko, gdy działa; trzy historie
- Decyzja: fontanna pracująca (droga i pracownicy) ma pełny basen i wodę płynącą w pętli, nieczynna stoi sucha. Model jak domy: bruk, basen z giętych bloków, słup z czaszą; historie lew (filar z lwimi głowami), delfin, amfora.
- Powód: właściciel: „Jak fontanna działa (jest podłączona do drogi) to jest pełna, animacja płynącej wody w pętli”; warianty z planu w `ASSETY.md`.
- Wdrożone: `tools/blender/bo_fountain.py`, `Builder.water`, `building.gdshader` (woda FLOW), `boot.gd` `BUILDING_STORIES`, `screenshot.gd build_view=14`, test w `test_ui.gd`, `STYL-BUDOWLI.md` rozdz. 16.
- Nie sprawdzono: strony wiki od właściciela (kod 402, płatny dostęp); napełniania basenu stopniowo przy włączeniu (dziś woda pojawia się od razu); wydajności na telefonie.

### 2026-11-28: Widok z daleka do 5000 trójkątów
- Decyzja: budżet widoku z daleka (LOD1) 5000 trójkątów na dom 2×2, 1250 na pole większego budynku (było 3000 i 750). Zapas idzie na detal: dobra i rekwizyty (pitosy, amfory, hydrie, worki, kosze, bele, donice, skrzynki z kwiatami, bluszcz, motki, garnki pod markizą) w uproszczonej bryle, gęstsze płyty dachu (do 8 × 4 na połać), szczyty po łuku w 8 punktach, okrąglejsze kolumny i belki.
- Powód: właściciel: „Zwiększ limit z daleka do 5000 i trochę podciągnij te modele i detale”.
- Wdrożone: `tools/checks/check_models.py`, `bo_detail.py` (`_far_body`), `bo_story.py`; najwięcej 4216 trójkątów (dom 5, garncarze).
- Nie sprawdzono: wydajności na telefonie z nowym budżetem.

### 2026-11-28: Animacja pracy w pętli jako reguła (R-020); żuraw spichlerza
- Decyzja właściciela: żuraw z drewnianym mechanizmem i kołowrotem przenosi worki w animacji w pętli; animacja pracy w pętli to reguła dla budynków, w których ma sens.
- Wykonanie: pętla wypiekana w Blenderze (`tools/blender/bo_loop.py`), odtwarzana w shaderze, gdy budynek pracuje; `docs/STYL-BUDOWLI.md` rozdz. 15.

### 2026-11-28: Spichlerz: 8 pól widocznych z góry, 2 rzędy po 4, stała kolejność
- Decyzja właściciela: każda grupa towaru widoczna z góry w spichlerzu, 8 pól na żywność, stan zapełnienia oceniany jednym spojrzeniem (R-018 punkt 11); układ 2 rzędy po 4 (rekomendacja przyjęta), stała kolejność towarów na polach (rekomendacja przyjęta; w oryginale kolejność dostaw).
- Wykonanie: `docs/STYL-BUDOWLI.md` rozdz. 14; rdzeń bez zmian (ładunki na towar), układ pól liczy oprawa.

### 2026-11-28: Jedna tabela materiałów dla wszystkich budynków (R-019)
- Decyzja właściciela: zasady fizyki, wymiarów, gęstości, wagi i kształtu dotyczą wszystkich materiałów gry i są globalną zasadą budowy budynków.
- Wykonanie: `tools/blender/bo_materials.py` (34 materiały palety, 7 klas), czytana przy budowie modeli i przy zawaleniu; kontrola w `check_models.py`. Deski, cegły i płyty kamienne budowane do grubości materiału.

### 2026-11-28: Budowa w realistycznej kolejności; zawalenie wypieczone z fizyki
- Decyzja właściciela: dom rośnie w kolejności z placu budowy, a zawalony dom spada z fizyką; ruina to ostatnia klatka upadku, z animacją.
- Wykonanie: wykończenie i dobytek po rusztowaniu; upadek symulowany raz w Blenderze (`tools/blender/bo_collapse.py`), w grze odtwarzany shaderem z tekstury klatek (opis w `docs/ASSETY.md`). Fizyka w czasie gry odrzucona: koszt na telefonie i brak powtarzalności.
- Nie sprawdzono: wydajności upadku na telefonie (7 tekstur do 2 MB, ruina kamienicy 7,5 MB glb).

### 2026-11-28: Głębokie okapy; śmielsze bryły odłożone
- Decyzja: (3) każdy dach dwuspadowy ma okap co najmniej 34 cm (`EAVE` w `bo_detail.py`, przycięty do brzegu działki), wdrożone. (2) Rozbijanie niższych poziomów na bryły o różnej wysokości przyjęte jako kierunek, ale na razie zostają obecne bryły domów; próba `flat_bold` (rozdział 11 przewodnika) poza grą.
- Powód: odpowiedź właściciela z 2026-11-28 („2 i 3 tak, ale póki co zostajemy przy starszych bryłach”).

### 2026-11-28: Proporcje B, mieszkanie i kamienica zamienione
- Decyzja: proporcje B w grze (dachy poziomów 1-5 w nachyleniu z rzutu, wyższe od poziomu 6; `BO_PROPORTION` domyślnie B). Poziom 5 to mieszkanie (id `tenement`, model dawnego poziomu 6), poziom 6 kamienica czynszowa (id `apartment`, dawny poziom 5, pełne kondygnacje); nazwy PL i EN zamienione w `data/housing.json`, mechanika bez zmian. Oliwa (potrzebna od poziomu 6) przeszła z mieszkania do kamienicy: pitos i amfora przy wschodniej ścianie. Pałac 1,6 raza, posąg boga 2,5 raza wysokości domu miejskiego (przy ich modelach).
- Wysokości (do komina): 2,7 / 3,7 / 4,0 / 4,2 / 6,0 / 6,8 / 7,3 m.
- Powód: odpowiedź właściciela z 2026-11-28 („Bierzemy B ... zamieniamy modelami 5 i 6; mieszkania wygląda jak naturalna rewolucja poprzedniego etapu - zmień wraz z nazwą i doskaluj do B”; punkt 2 z rekomendacją).

### 2026-11-28: Cienki kontur
- Decyzja: cienki kontur (1 px, ciepły ciemny brąz, ze skoków głębi powyżej 36 cm) domyślnie w grze; bez konturu w widokach specjalnych.
- Powód: odpowiedź właściciela z 2026-11-28 („Cienki kontur, z rekomendacją”).

### 2026-11-28: Wnioski z zrzutów Zeus Heaven
- Decyzja: dachy magazynów, spichlerzy i handlu w zielonej patynie miedzi (`roof_patina` (0,26; 0,50; 0,46), spichlerz i magazyn przemalowane); ściany domów elity i budynków publicznych z niebiesko-szarego kamienia (`stone_cool`); barwne posadzki placów, alei i sanktuariów z wzorami naszego projektu; gęstość ozdób według zamożności jako punkt R-018.
- Powód: odpowiedź właściciela z 2026-11-28 („Zgadzam się z rekomendacjami”) na pytania po analizie S-011 (`STYL-BUDOWLI.md` rozdział 8).

### 2026-11-28: Dachy i minimapa według funkcji, paleta 64, proporcje do porównania
- Decyzja: (2) magazyny, spichlerze i handel morski dostają kolor dachu osobny od warsztatów (kolor do wyboru); (3) gospodarstwa strzecha, handel terakota z markizą w kolorze towaru, wojsko szary kamień, ozdoby bez dachu; (4) minimapa miasta koloruje budynki tymi samymi grupami co dachy; (5) do porównania dwie wersje proporcji: obecna i niższa (dom przysadzisty do poziomu 5, w górę na 6-7), w niższej wyżej posągi bogów i budynki ważne. Paleta powiększona do 64 miejsc (`PALETTE_SIZE`), modele wyeksportowane ponownie.
- Pliki oryginalnej gry: nie pobieramy ich z sieci (kopia bez licencji); do analizy kolorów tylko zrzuty albo pliki z legalnej kopii właściciela, poza repo.
- Powód: odpowiedzi właściciela z 2026-11-28 („2. B - dzielimy 3. Tak 4. Tak 5. Ok tak”).

### 2026-11-28: Płótno szałasu ogrodników w zgaszonej zieleni
- Decyzja: szałas ogrodników z płótna `sage_cloth` (0,64; 0,70; 0,52) zamiast błękitu; błękit zostaje dla dachów budynków publicznych. Paleta ma 32 kolory, wszystkie miejsca zajęte.
- Powód: odpowiedź właściciela z 2026-11-28 („Zgadzam się z płótnem”).

### 2026-11-28: Referencja z eZeus, poluzowana R-017, kolor dachu według funkcji
- Decyzja: (1) referencją stylu są dane eZeus (rozmiary i liczby klatek sprite'ów, składanie budynków); wnioski w `docs/STYL-BUDOWLI.md` rozdział 7. (2) R-017 poluzowana: grafikę oryginału wolno oglądać i analizować, wnioski słowami i liczbami, bez kopiowania kształtów i bez plików oryginału w repo. (3) Kolor dachu mówi, czym jest budynek: domy terakota, budynki publiczne łupkowy błękit, świątynie złoto, warsztaty i magazyny brąz (`roof_slate`, `roof_gold`, `roof_brown` w palecie, `tiles` w `tiled_roof`); gospodarstwa, handel, wojsko i ozdoby do decyzji.
- Powód: odpowiedzi właściciela z 2026-11-28 („1. Z ezeus 2. Poluzować regułę, może oglądać 3. Tak”). Punkty 4 (kontur, próba na jednym domu) i 5 (proporcje, dwie propozycje) oceniamy osobno.

### 2026-11-28: Historie wszystkich kategorii budynków, wygląd Atlantydy
- Decyzja: (1) tabela historii z `docs/STYL-BUDOWLI.md` (rozdział 5) obowiązuje jako punkt wyjścia; każdą kategorię doprecyzowujemy przy jej pierwszym pełnym modelu i wpisujemy tam. (2) Kultura atlantydzka ma własny wygląd: orichalk, błękit morza, muszle i koralowce, przy tych samych zasadach R-018 (rozdział 6 przewodnika).
- Powód: polecenie właściciela z 2026-11-28 („Tak zrób tak”), pytania 25-26 w `11-OTWARTE-PYTANIA.md`.

### 2026-11-28: Nazwy poziomów 1-2, historie domów, modele w Git LFS
- Decyzja: (1) poziom 1 domu zwykłego nazywa się "szałas" (EN "Shelter") i pokazuje namiot, poziom 2 "chata" (EN "Cottage") i pokazuje chatę z gliny; id `hut` i `shack` bez zmian, mechanika bez zmian. (2) Trzy historie domów zwykłych: pasterze, garncarze, ogrodnicy i pszczelarze, według planu w `docs/ASSETY.md` ("Warianty i historie domów"); historie elity osobno. (3) `game/models/*.glb` w Git LFS (`.gitattributes`), CI pobiera je przy checkout (`lfs: true`); historia sprzed zmiany zostaje bez przepisywania.
- Powód: polecenie właściciela z 2026-11-28 („Robimy z rekomendacją: 1, 2 i 3”), pytania 22-24 w `11-OTWARTE-PYTANIA.md`.

### 2026-11-28: Styl domów z domieszką Ghibli
- Decyzja: miękkie światło z chłodnym cieniem w shaderze budynku, cieplejsza paleta 28 kolorów, zieleń, kwiaty i pranie jako rekwizyty w modelach (szczegóły w `docs/ASSETY.md`). Etap 1a bez tekstur pozostaje; tekstury CC0 (etap 1b) nałożą się na ten sam shader.
- Powód: polecenie właściciela z 2026-11-28 („Spróbujmy nadać trochę stylu Ghibli studio”). Styl dotyczy oprawy, mechanika bez zmian.

### 2026-11-28: Siódme demo, herosi
- Decyzja: Atalanta przeciw Sfinksowi i Bellerofont przeciw Echidnie (P:23-24, Z:130) w demo `scenarios/demo_heroes.json` (`tools/make_demo_heroes.py`, bramka `core/tests/test_demo_heroes.cpp`, siódmy przycisk demo): greckie miasto bez Apolla (zabiłby potwory pierwszy, Z:129), Artemida i Ares, działający stadion, trzy stadniny z farmami, urzędy podatkowe na każdej ulicy, trzy faktorie po grupach towarów, każdy magazyn tylko na swoje.
- Powód: polecenie właściciela z 2026-11-28. Demo greckie ma limit czterech sanktuariów wyczerpany, miasta Atlantydy nie udźwignęły sanktuarium Artemidy i 8 kompanii obok elity.
- Niesprawdzone: herosi przeciw Chimerze i Harpiom w demo (ci sami herosi, test wymagań i test wezwania).

### 2026-11-28: Szóste demo, elita Atlantydy
- Decyzja: włóczników, rydwanników, stoisko z rydwanami i majątek w Atlantydzie (P:15, P:18-19, Z:32-34) pokazuje demo `scenarios/demo_atlantis_elite.json` (`tools/make_demo_atlantis_elite.py`, bramka `core/tests/test_demo_atlantis_elite.cpp`, szósty przycisk demo). Nauka stoi po drugiej stronie ulicy elity, dwie agory z sześcioma stoiskami między działkami, osobna faktoria na pszenicę. Cel: 500 mieszkańców; majątek bramka widzi po drodze (rodziny odchodzą, gdy pokrycie nauką spada, Z:34).
- Powód: polecenie właściciela z 2026-11-28 („Robimy: włócznicy, rydwannicy i stoisko z rydwanami…”). Próba z dzielnicą elity w demo wojska Atlantydy odrzucona: dzielnica i stare miasto dzielą pulę pracowników i losowe ruchy, każda poprawka psuła fregatę albo wieżę.

### 2026-11-28: Piąte demo, bogowie Atlantydy
- Decyzja: Hera, Atlas i cytadela Posejdona (P:20-26) z gajami pomarańczy, sadem, dwoma rzemieślnikami Atlasa, jego modlitwą, ofiarami z bydła i Sfinksem pokazuje demo `scenarios/demo_atlantis_gods.json` (`tools/make_demo_atlantis_gods.py`, bramka `core/tests/test_demo_atlantis_gods.cpp`, w grze piąty przycisk demo), ułożone jak kolonia demo bogów.
- Powód: trzy sanktuaria potrzebują ok. 200 pracowników, więcej niż ma którekolwiek z dotychczasowych miast demo; zasada właściciela (demo pokazuje każdą mechanikę).
- Niesprawdzone: heros przeciw Sfinksowi (Atalanta wymaga stadionu lub muzeum i 8 kompanii; jest test jednostkowy).

### 2026-11-28: Czwarte demo, wojsko Atlantydy; dzielnica gospodarki dodatku w demo Atlantydy
- Decyzja: wojsko dodatku (łucznicy, fregata z Atlantean Fire, wieża z orichalkiem, desant z morza, Oceanidy; P:15-19) pokazuje osobne demo `scenarios/demo_atlantis_army.json` (`tools/make_demo_atlantis_army.py`, bramka `core/tests/test_demo_atlantis_army.cpp`, w grze czwarty przycisk demo). Gospodarka dodatku (zagroda z bydłem, sad pomarańczy; P:7-8) dołączyła do demo Atlantydy jako dzielnica południowa po wygranej; mapa urosła w dół, żeby stare miasto zachowało swoje losowe bajty kafli.
- Powód: zasada właściciela (demo pokazuje każdą mechanikę) i polecenie „lecimy z dodatkiem” z rekomendacją. Małe miasto demo Atlantydy po wygranej traciło siłę roboczą (z 277 do 142), a stocznia fregat potrzebuje 100 ludzi; własne miasto nad morzem z handlem utrzymuje ok. 800 mieszkańców.
- Odrzucone: wojsko jako kolejny etap demo Atlantydy (próba: miasto nie wyżywiło nowych miejsc pracy); poszerzenie mapy demo Atlantydy na wschód (zmieniło losowe bajty wszystkich kafli i przebieg starego miasta).
- Niesprawdzone: włócznicy i rydwannicy w demo (potrzebują domów elity w Atlantydzie; jest test jednostkowy), stoisko z rydwanami w demo.

### 2026-11-27: Trzecie demo, przygoda bogów
- Decyzja: ośmiu bogów, na których demo greckie nie ma miejsca (limit 4 sanktuariów na miasto, `data/gods_rules.json`), pokazuje przygoda `scenarios/demo_gods.json` z dwoma epizodami: miasto macierzyste (Zeus, Hades, Posejdon, Demeter; morze, triera, najazdy lądowy i morski, atak wrogiego boga) i kolonia (Artemida, Hefajstos, Afrodyta, Dionizos; wilki, Amazonki). Generator `tools/make_demo_gods.py`, autopilot dla każdego epizodu, bramka "demo gate: gods" (`core/tests/test_demo_gods.cpp`), wybór w menu gry (Grecja, Atlantyda, bogowie). Niepełną załogę triery (Z:141) pokazuje miasto macierzyste: samoczynna obrona wyprowadza motłoch z chat, motłoch zabiera robotników, załodze brakuje rąk.
- Powód: zasada właściciela (demo pokazuje każdą mechanikę podstawy) i jego zgoda z 2026-11-27 („zgadzam się, robimy te dwa punkty do decyzji”). Przygoda pokazuje przy okazji kolonię i przejście między epizodami (doc 23, L-119).
- Odrzucone: kolonia z Posejdonem i Hadesem (za mało rąk na cztery duże sanktuaria; podział odwrócony).
- Niesprawdzone: przejście do kolonii w samej grze (autopilot wybiera pierwszą kolonię, zapis i przeładowanie sceny); rdzeń sprawdza je w bramce.

### 2026-11-27: Drugie demo dla Atlantydy
- Decyzja: mechaniki atlantydzkie (nauka zamiast kultury, hipodrom, później piramidy i budynki nauki) pokazuje osobne małe demo `scenarios/demo_atlantis.json` z własnym autopilotem (`tools/make_demo_atlantis.py`) i bramką "demo gate: Atlantis" (`core/tests/test_demo_atlantis.cpp`).
- Powód: budynki atlantydzkie wolno stawiać tylko w mieście atlantydzkim (P:16-17), a zasada właściciela wymaga, żeby demo pokazywało każdą mechanikę. Demo greckie zostaje bez zmian.
- Odrzucone: drugi epizod przygody z kolonią atlantydzką (większa praca, przygody wieloepizodowe zostają na później).
- Niesprawdzone: wybór drugiego demo w menu gry (gra startuje demo greckie).

### 2026-11-26: Domyślny poziom trudności Hero, R-012 przyjęta
- Decyzja: 5 poziomów trudności 1:1, domyślny Hero (R-013). Hierarchia źródeł R-012 potwierdzona.
- Cytat właściciela: "Przyjmuję R-012, domyślnie Hero".
- Gdzie: `docs/10-REGULY.md`, `data/difficulty.json` (`default_level`).

### 2026-11-26: Mechanika 1:1 z grą referencyjną i dodatkiem
- Decyzja: domyślna specyfikacja rozgrywki to instrukcje gry podstawowej i dodatku, odwzorowane 1:1. Rozbudowa później, przez nowe reguły.
- Cytat właściciela: "Domyślnie mechanika ma być 1:1 w całej grze. Później będziemy rozbudowywać".
- Gdzie: `docs/gameplay/`, `data/`, reguła R-001 (obowiązuje).
- Konsekwencja: wcześniejszy katalog mechanik z `docs/04-MECHANIKI.md` (pisany przed lekturą instrukcji) zastąpiony odsyłaczem do specyfikacji. Moje wcześniejsze założenie, że dodatek wprowadza "przygotowanie terenu pod zabudowę", było błędne i zostało usunięte.

### 2026-11-26: Własna tożsamość przy mechanice 1:1
- Decyzja: mechanika 1:1, natomiast nazwy wymyślone przez twórców referencji, grafika, audio, teksty, mapy i kampanie są nasze (R-002).
- Powód: bezpieczeństwo prawne i własna marka. Nazwy w `data/` (`ref_name`) to identyfikatory robocze.
- Odrzucony wariant: rekonstrukcja z oryginalnymi nazwami i wyglądem.

### 2026-11-26: Instrukcje nie trafiają do repozytorium
- Decyzja: PDF-y instrukcji (S-001, S-002) zostają poza repo; dokumenty cytują strony.
- Powód: materiał chroniony prawem autorskim.

### 2026-11-26: Układ interfejsu budowy na telefonie (po pierwszym teście właściciela)

- Decyzja właściciela: przyciski przypięte do prawej krawędzi ekranu; budynki kategorii w wysuwanej kolumnie obok panelu; burzenie odznacza inne wybory; przyciski Zatwierdź, Obróć, Anuluj w stałym miejscu; bez pasków przewijania.
- Budowanie przeciągnięciem: domy i burzenie prostokątem, droga i mur linią w kształcie L; po puszczeniu palca domyślnie podgląd i Zatwierdź, w ustawieniach przełącznik "Buduj od razu".
- W trybach przeciągania jeden palec rysuje, mapę przesuwa się dwoma palcami (szczypnięcie zmienia przybliżenie).
- Wdrożenie: `game/scenes/ui/build_ui.gd`, test `game/tests/test_ui.gd`.

### 2026-11-26: Odpowiedzi po raporcie agenta weryfikującego

- Demo ma być zawsze rozbudowane tak, żeby dało się w nim przetestować wszystkie mechaniki i funkcje, jakie mamy, i ma dać się wygrać.
- Walka z potworem w mieście działa na morale jak bitwa (B-004).
- L-108: elita przychodzi ze wspólnej puli imigracji, tempo zależy od popularności, grupy do 8 osób (model eZeus).
- L-109: liczba rabble i koszt śmierci bez zmian (20 % mieszkańców, 6 osób).
- L-114: prośba spełniona po terminie daje −5 opinii.
- L-113, L-118: towar z prośby gracza przychodzi po 90 dniach; wyprawa herosa trwa 150 dni.
- L-117, L-107: wytrzymałości, zasięgi, czas triery i odradzanie wilków bez zmian.
- Pomnik kolonii dodany (B-005).
- Czy cel "sanktuarium" przepada po zniszczeniu sanktuarium: do sprawdzenia w instrukcji (przegląd referencji).

### 2026-11-26: Odpowiedzi po przeglądzie referencji
- Cytat właściciela: "Leć z rekomendacjami" (na pytania 1-5 raportu z przeglądu instrukcji).
- Cel "sanktuarium" przepada po zniszczeniu sanktuarium, nie po utracie łaski (B-011; instrukcja milczy, eZeus liczy cel z postępu budowy).
- Własne angielskie nazwy budynków i domów w polu `name_en`, z wyjątkiem słów zwykłych i historycznych (Granary, Agora, Palace); polska kolumna bez angielskich imion bogów (pytanie 17).
- K-023: zostaje wzór podatku S-004; atrakcyjność działa przez poziom domu, wpis O-007.
- L-053: modlitwa ma szansę wysłuchania pokazywaną w panelu (Z:132), liczba jako [ZAŁOŻENIE].
- Kolejność prac: najpierw kultura i limity budynków (B-008 do B-010), potem przebieg od pustej mapy do domów elity, potem demo, potem mechaniki P1 z przeglądu.

### 2026-11-26: Test APK na Xiaomi 15T Pro
- Cytat właściciela: "Sprawdziłem aplikację na telefonie, działa bardzo dobrze" (APK 0.0.29).
- Wniosek: renderer Mobile, sterowanie dotykiem i demo działają na telefonie odniesienia. Prototyp tłumu E4 (3000 postaci) zostaje w backlogu jako pomiar przed dużymi miastami, bez pilności.

### 2026-11-26: Zapas dóbr w domu (L-100)
- Cytat właściciela: "Tak, wdrażaj zgodnie z rekomendacją".
- Dom trzyma do 2 jednostek żywności na mieszkańca (8 miesięcy) i do 8 jednostek wełny, oliwy i wina (4 miesiące), jak w eZeus; Zeus Heaven podaje tylko zużycie. Powód: z zapasem na 2 miesiące domy w demo co miesiąc spadały o poziom i wypychały mieszkańców na ulicę.

## Proces

### 2026-11-27: Testy Godota na SceneTree, testy rdzenia po jednym w ctest
- Decyzja: testy Godota zostają skryptami na `SceneTree` (wspólne `check()` i `finish()` w `game/tests/check.gd`), bez gdUnit4; testy rdzenia rejestrowane w ctest po jednym przypadku przez `doctest_discover_tests` (`third_party/doctest/cmake/`, skrypt doctest 2.4.11 z poprawką na `;` w nazwie testu), CI uruchamia `ctest -j 4`.
- Powód: polecenie właściciela "Robimy z rekomendacją: 6 i 7" (przegląd niespójności testów). Obecne testy Godota działają w CI bez zależności; gdUnit4 wymagałby przepisania. Jeden wpis ctest na 347 przypadków ukrywał, który pada.
- Wdrożone: `game/tests/check.gd`, `test_simulation.gd`, `test_ui.gd`, `bench_check.gd`; `core/CMakeLists.txt`; `.github/workflows/ci.yml`; `PRAKTYKI.md`, `07-TECHNOLOGIA.md`, `SILNIK.md`.
- Sprawdzone: 347 wpisów ctest, każdy filtr trafia dokładnie jeden przypadek, zestaw `-j 4` 70 s (wcześniej 103 s jednym procesem).

### 2026-11-27: Sonda staje się kontrolą (R-016), plan odporności
- Decyzja: każdy problem znaleziony sondą zamienia się w kontrolę automatyczną; plan wdrożenia warstw (niezmienniki, ciche porażki, progi zdrowia, kontrole statyczne, test losowy, wiele ziaren, narzędzie sond, zapadki, determinizm między platformami) w `docs/PLAN-ODPORNOSCI.md`, etapy E1-E7.
- Powód: przebiegi demo z 2026-11-27 kosztowały kilkadziesiąt sond; inwentarz 30 przypadków w planie, rozdz. 3.
- Cytat właściciela: „wszystko, co kosztuje sondowanie powinno stawać się kandydatami do determinizmu”.
- Niesprawdzone: koszt czasu bramek po dodaniu niezmienników (szacunek 10-20 %).
- Uzupełnienie 2026-11-27: wdrożenie etapów odłożone („Zapisz plan i na razie lecimy po staremu”); R-016 stosowana doraźnie przy każdej nowej sondzie.

### 2026-11-26: Termin "spacerujący" zamiast "chodzik"
- Decyzja: postacie wykonujące zadania budynków (ang. walkers) nazywamy w dokumentacji "spacerujący" (losowy, celowy, dwufazowy). W kodzie zostaje angielskie `walker`.
- Cytat właściciela: "termin chodzicy zamień na spacerujący".
- Wdrożone: wszystkie dokumenty i komentarze; plik `docs/gameplay/02-chodziki.md` przemianowany na `02-spacerujacy.md`.

### 2026-11-26: Zeus Heaven jako źródło liczb (S-004, S-005)
- Decyzja: dane liczbowe i algorytmy uzupełniamy z portalu Zeus Heaven i wskazanych przez niego wątków forum; konflikty rozstrzyga hierarchia R-012.
- Cytat właściciela: "Tutaj masz kilka linków z wiedzą o grze, na ich podstawie uzupełnij wiedzę. Przeskanuj też cały portal w poszukiwaniu brakującej wiedzy."
- Zakres skanu: 200 stron treści portalu (bez forum w całości, galerii i katalogu plików do pobrania) oraz 9 wątków forum wskazanych przez portal jako najważniejsze. Archiwa newsów i opisy przejść kampanii przejrzane pod kątem mechanik.
- Wynik: zamknięte 31 luk, częściowo 13, otwarte 18; otwarte P0: L-001, L-008, L-012b, L-017.
- Nie sprawdzono: strony autora ZeusMapper (formaty plików), bo archiwum internetowe jest zablokowane w tym środowisku; całego forum (tysiące wątków).
- Dane w `data/building_stats.json` i `data/housing.json` są generowane skryptem z pobranych tabel; skrypty i surowe strony zostały w katalogu roboczym sesji, poza repo.

### 2026-11-26: Wytyczne z poprzednich projektów jako praktyki projektu
- Decyzja: `docs/PRAKTYKI.md` przenosi wytyczne właściciela (S-003) na citybuilder. `CLAUDE.md` streszcza zasady obowiązujące każdą sesję.
- Cytat właściciela: "Tutaj masz Guidelines, dostosuj praktyki pod ten projekt".

## Technologia

### 2026-11-26: Build na Androida
- Polecenie właściciela: "Zaczynaj moduły B i przygotuj build na Androida".
- Decyzje wykonawcze (koordynator): tylko arm64-v8a (telefon odniesienia i współczesne urządzenia); minimalne API 24 (domyślne szablonu Godota 4.7); biblioteka z wyrównaniem stron 16 KB (wymóg Google Play dla Androida 15+); eksport z gotowego szablonu APK, bez Gradle; identyfikator pakietu `pl.bogowieolimpu.game` (zatwierdzony przez właściciela: "Zgoda na identyfikator"); klucze wydania wyłącznie w zmiennych środowiskowych, nigdy w repo.
- Sprawdzone: kompilacja NDK 28.2, APK 29,8 MB podpisany i zweryfikowany przez apksigner, zawiera `libbo_gdext.android.so` i dane JSON.
- Nie sprawdzono: uruchomienie na urządzeniu (kontener nie ma emulatora ARM ani telefonu).

### 2026-11-26: Własna warstwa silnika, rdzeń w C++, natywny Vulkan, telefon odniesienia Xiaomi 15T Pro
- Decyzje właściciela: zakres rozbudowy silnika zgodnie z rekomendacją (pyt. 22: własna warstwa na Godocie, bez forka); rdzeń symulacji w C++17 jako samodzielna biblioteka + GDExtension, prezentacja w GDScript (pyt. 23); telefon odniesienia **Xiaomi 15T Pro**; praca od początku na natywnych bibliotekach, bez ograniczeń poziomu WebGL.
- Cytat właściciela: "1. zgoda 2. zgoda 3. co do telefonu to referencyjny to xiaomi 15t pro - chciałbym, żebyśmy od początku pracowali na natywnych bibliotekach, nie na ograniczeniach webgl przeglądarki".
- Wniosek (koordynator): renderer gry = **Mobile (Vulkan)**; renderer Compatibility (OpenGL ES 3, poziom WebGL 2) nie jest celem ani bazą testów (R-015). Forward+ (Vulkan) jako opcja dla PC.
- Sprawdzone w kontenerze: programowy Vulkan 1.4 (Mesa lavapipe) instaluje się z apt; Godot renderuje i robi zrzuty w Mobile i Forward+. Skrypt startowy środowiska zaktualizowany (sterownik Vulkan, Xvfb).
- Nie sprawdzono: parametrów Xiaomi 15T Pro (przyjęte z wiedzy ogólnej, do potwierdzenia na urządzeniu); wydajności na urządzeniu; eksportu na Androida.

### 2026-11-26: Silnik Godot 4, assety w Blenderze w kontenerze, najpierw rozbudowa silnika
- Decyzja: Godot 4 (4.7.2-stable). Assety tworzymy i przerabiamy w Blenderze uruchamianym w kontenerze. Przed treścią gry rozbudowujemy silnik pod założenia.
- Cytat właściciela: "Bierzemy Godot 4. assety będziemy robić/przerabiać w blenderze tutaj na kontenerze. Zanim zaczniemy grę, rozbudujemy silnik pod założenia".
- Interpretacja (do potwierdzenia): warstwa silnika gry na Godocie (rdzeń symulacji w C++ przez GDExtension, moduły mapy, ruchu, systemów miasta, prezentacji, narzędzi i potoku Blendera) bez forka Godota, dopóki pomiar nie wymusi zmian w samym Godocie. Plan: `docs/SILNIK.md`.
- Sprawdzone w kontenerze: Godot bez okna (import, skrypty), zrzuty przez Xvfb i llvmpipe w rendererze Compatibility, Blender 4.5.9 LTS bez okna, eksport glTF i import w Godocie.
- Nie sprawdzono: renderery Vulkan (Forward+, Mobile) nie działają w kontenerze; eksport na Androida (szablony eksportu, SDK) jeszcze nie instalowany; wydajność na telefonie.
- Odrzucone: TypeScript z Babylon.js / Three.js / PixiJS (wcześniejsza rekomendacja), Unity, Unreal, własny silnik.

### 2026-11-26: Rekomendacja stosu TypeScript [NIEAKTUALNE: zastąpiona decyzją o Godocie, 2026-11-26]

- Rekomendacja: TypeScript, domena symulacji jako czysty pakiet testowany w Node; renderer webowy (Babylon.js albo Three.js) wybrany pomiarem prototypu; Android przez Capacitor, iOS i PC w kolejnych etapach.
- Powód: wytyczne właściciela pochodzą z trzech gier w tym stosie (gotowe narzędzia, nawyki, potok testów i zrzutów bez GPU); sesje agentów w chmurze nie uruchamiają edytora Unity, więc testy, zrzuty i buildy w stosie webowym są w pełni dostępne dla agentów.
- Odrzucone: Unity 6 (wcześniejsza rekomendacja robocza z `07-TECHNOLOGIA.md`; brak edytora w kontenerze), Unreal (ciężki na telefonie), własny silnik natywny (koszt).
- Nie sprawdzono: wydajności 3 000 animowanych postaci w WebView na telefonie odniesienia. To jest kryterium prototypu pomiarowego.
- Status: czeka na decyzję właściciela (`11-OTWARTE-PYTANIA.md`, pytanie 11).

### 2026-12-04: Biblioteka, mapa Grecji i pulpit przy wejściu

Właściciel: „mapa w bibliotece: popraw na mapę grecji / basen morza, tam będzie rozgrywała się akcja” oraz „ławka zastawia stolik ze zwojem. Nie usuwaj ławki, przesuń stojak i postaw go pod kątem przy wejściu dla wszystkich wariantów”. Historia `map` ma prostokątną mapę Grecji i Morza Egejskiego z dziewięcioma miastami. Pulpit ze zwojem stoi na zachód od schodów, obrócony o 35° ku kamerze, we wszystkich wariantach; ława została na miejscu (przesunięta 4 cm na północ). Pętla obrotu drążków obraca się razem z pulpitem. STYL-BUDOWLI rozdz. 61 pkt 4 i 7.

### 2026-12-04: Laboratorium

Właściciel: „Ok, następny budynek”. Następny w wierszu nauki `ASSETY.md` jest Laboratory (Atlantyda, 4×4). Model według rozdz. 63 STYL-BUDOWLI: sala wynalazców, otwarta pracownia z kulą Herona, koło wodne w korycie z przekładnią zębatą w pętli pracy (8 s), historie śruba wodna, zegar wodny, organy wodne. Wzorzec: inżynierowie Aleksandrii (Ktesibios, Heron, Archimedes, Witruwiusz), wiedza ogólna; kształty nasze (R-002).

### 2026-12-04: Laboratorium, woda w pracy

Właściciel: „popraw osadzenie śruby wodnej w wiadrze”, „animuj wodę wylatującą ze śruby wodnej do koryta”, „popraw koryto, niech ma wnętrze wypełnione wodą”, „wodę animuj również w młynie dla każdej historii, popraw orychalkową baterię zlewu na taki właśnie kształt, zwiększ strumień i dodaj efekty pracy wody jak w poprzednich budynkach”. Kadź szersza i płytsza, śruba wchodzi nad brzegiem, stopa na klocku pod wodą, śruba obraca się w pętli; koryto puste w środku, wypełnione wodą; bateria z orichalku wygięta nad korytem młyna, struga 4 cm; strugi płyną jak w fontannie, bryzgi i kręgi na wodzie przy strugach i przy kole. STYL-BUDOWLI rozdz. 63 pkt 5, 6, 6a i 7.

### 2026-12-04: Warsztat wynalazców

Właściciel: „Ok, następny budynek”. Następny w wierszu nauki `ASSETY.md` jest Inventors' Workshop (Atlantyda, 3×3, 12 pracowników, szkoli wynalazców dla laboratorium). Model według rozdz. 64 STYL-BUDOWLI: marmurowa sala, otwarta szopa z ławą uczniów, kozioł z bloczkiem i kołowrotem podnoszący marmurowy blok w pętli pracy (8 s), historie pompa Ktesibiosa ze strugą wody do kadzi, świątynka automatów Herona, drogomierz. Wzorzec: maszyny inżynierów Aleksandrii i Witruwiusza, wiedza ogólna; kształty nasze (R-002). Gra: kontrola „budynek bez modelu zostaje bryłą” w `test_ui.gd` używa teraz muzeum.

### 2026-12-04: Warsztat wynalazców, wersja szalona

Właściciel: „proponuję przerobić warsztat wynalazców na coś bardziej szalonego - ten budynek w oryginalnej grze był zakręcony”. Kozioł z blokiem marmuru zastąpiony maszyną napędzaną jednym kołem wiatrowym na wieży: wał w dół wieży, wał poprzeczny do skrzydeł Dedala machających na kołysce, koła zębate na froncie sali, gołąb Archytasa latający po drucie do masztu i z powrotem. Wzorzec: Heron, Dedal, Archytas, wiedza ogólna; kształty nasze (R-002). Historie bez zmian. STYL-BUDOWLI rozdz. 64.

### 2026-12-04: Warsztat wynalazców, gołąb i ruch w historiach

Właściciel: „popraw model tego latającego ptaka”, „animuj dodatkowo tłoki pompy, automat i drogomierz dodane w historiach”, „reszta zostaje jak jest, jest doskonała”. Gołąb ma kształt ptaka (ciało, głowa z dziobem i oczami, ogon, skrzydła z piór) i macha skrzydłami w locie. W pompie kołysze się wahacz i chodzą tłoki, w automacie ogień na ołtarzu otwiera drzwi, a figurka się obraca, drogomierz toczy się tam i z powrotem i wrzuca kamyk do dzbanka. Reszta budynku bez zmian. STYL-BUDOWLI rozdz. 64 pkt 5-7.

### 2026-12-04: Warsztat wynalazców, posążek automatu

Właściciel: „popraw figurkę z orychalku”. Figurka w świątynce automatu (dwie kule na krążku z cienkim ramieniem) zastąpiona posążkiem: postać w szacie z fałdami, z wieńcem, kantarosem w uniesionej prawej ręce i laską z szyszką w lewej, na schodkowej podstawie. Mieści się w świątynce przy obrocie (promień 12 cm), reszta budynku i pętla bez zmian. STYL-BUDOWLI rozdz. 64 pkt 7.

### 2026-12-04: Muzeum

Właściciel: „Ok, następny budynek” (po warsztacie wynalazców). Muzeum 6×6 (Atlantyda, jedno na miasto) jako znak orientacyjny ok. 5 postaci: okrągła sala pod kopułą z turkusowej dachówki z latarnią, dwa skrzydła galerii, dziedziniec z dwoma posągami z orichalku (posążek z automatu warsztatu w skali 5:1), tarcza z morza na wzór mechanizmu z Antykithiry w pętli pracy (korba, zębnik, koło, wskazówki Słońca i Księżyca) i basen. Historie: kości potwora morskiego, znaleziska z morza, trofeum. `ring_roof` dostał tryb kopuły (`dome=True`), obserwatorium bez zmian. Kontrola „budynek bez modelu” używa teraz hipodromu. STYL-BUDOWLI rozdz. 65.

### 2026-12-04: Muzeum, przebudowa

Właściciel: „popraw Detale architektoniczne. Budynek otoczony jest rzędem masywnych, zdobionych kolumn, a do głównego wejścia prowadzą szerokie schody. Dach jest dwuspadowy lub tarasowy z bogatym gzymsem i geometrycznymi zdobieniami typowymi dla cywilizacji atlantyckiej. - pozbądź się orychalkowych rzeźb - zmień znaleziska z morza na coś innego”. Okrągła sala z kopułą, skrzydła i posągi zastąpione świątynią z kolumnadą 7 × 5 (20 kolumn jońskich z niebieskim pasem) wokół marmurowej sali, szerokimi schodami (6 stopni, 5 m), dachem dwuspadowym z turkusowej dachówki, belkowaniem z meandrem, krążkami trzech pierścieni Atlantydy, ząbkowaniem i dwustopniowym gzymsem, akroteriami z palmet. Wybrano dach dwuspadowy (szczyt z godłem pierścieni czyta się z daleka lepiej niż płaski taras). Historia „znaleziska z morza” (`wreck`) zamieniona na kolekcję waz (`vases`). Tarcza z morza, basen, kości i trofeum zostają. STYL-BUDOWLI rozdz. 65.

### 2026-12-04: Muzeum, trofeum poprawione

Właściciel: „Popraw lub zmień historię trofeum”. Poprawione zamiast zmienione: trofeum (tropaion) pasuje do muzeum jako dar ze zwycięstwa, a słabe były kształty. Pancerz z elipsoidy (czytał się jak kula) zastąpiony pancerzem dzwonowym z ramionami, talią i mięśniami; hełm z misy z pudełkami na policzkach zastąpiony hełmem korynckim; tarcza przesunięta, żeby nie wchodziła w pancerz, z czarnym trójzębem zamiast czerwonego guza; włócznia oparta o koniec poprzeczki. Nagolenniki próbowane i usunięte (z kamery wyglądały jak drewniane kołki). STYL-BUDOWLI rozdz. 65 pkt 9.

### 2026-12-04: Muzeum bez trofeum

Właściciel: „Pozbywamy się wariantu trofeum i robimy kolejny budynek”. Historia `trophy` usunięta (kod, modele, gra, testy, zrzut, podgląd); muzeum ma dwie historie: kości potwora morskiego i kolekcję waz. STYL-BUDOWLI rozdz. 65 pkt 9.

### 2026-12-04: Hipodrom z kawałków

Właściciel: „Pozbywamy się wariantu trofeum i robimy kolejny budynek”. Następny w wierszu kultury Atlantydy w ASSETY: hipodrom. Model składa się z kawałków 4 × 4 jak stadiony w rdzeniu (L-127 (czym jest stadion toru)): prosty, łuk, meta i kładka w czterech kolumnach (`tools/blender/bo_hippodrome.py`); gra wybiera kawałek i obrót każdego stadionu według sąsiadów (`boot.gd` `hippodrome_pieces`), trybuny na zewnątrz pętli, meta na pierwszym prostym. Wzorzec: przeprawa (model według geometrii, rozdz. 51). Konie zostają pudełkami. STYL-BUDOWLI rozdz. 66.

### 2026-12-04: Kładka hipodromu jako mostek

Właściciel: „Kładkę proponuję jako pomost nad Hippodrome. Pod spodem tor pozostaje nietknięty i nieprzerwany”. Kładka to kamienny mostek nad kolumną kafla: piasek, murki i murawa pod nim ciągłe, schody z murawy i przez przerwę w trybunach, pomost na 2,15 m (prześwit 1,97 m). Mechanika bez zmian: cztery kafle w poprzek dalej są drogą (`core/src/crosswalk.cpp`); piesi w grze idą po schodach i pomoście (`boot.gd` `crosswalk_deck`). Schody mają ok. 55°, bo murawa ma 1,6 m. STYL-BUDOWLI rozdz. 66 pkt 6.

### 2026-12-04: Dom elity

Właściciel: „Ok, następny budynek”. Wybrany dom elity, najważniejszy budynek bez modelu (mieszkania, ASSETY). Pusta działka, cztery poziomy w trzech historiach z rozdz. 5 (rodzina atlety, kupiec morski, kapłańska rodzina), opuszczony dom jako ruina swojego poziomu (`tools/blender/bo_elite.py`, STYL-BUDOWLI rozdz. 67). Gra wybiera model ze stanu rdzenia: populacja, poziom i nowe pole `abandoned` w `gdext`; maska dóbr domu ma 6 bitów (zbroja, konie). Mechanika bez zmian. Założenia do decyzji: jeden koń przy majątku (rdzeń trzyma do 4) i jeden wygląd dla miast greckich i Atlantydy.

### 2026-12-05: Dom elity, brama dla konia i herma

Właściciel: „koń w stajni nie ma jak wyjść z działki. Proponuję w murku dać drzwi do otwierania dla konia przy stajni”, „popraw połączenie szyi z popiersiem na bloku marmuru”, „wystają mu kwadraty które wyglądają jak parodia rąk. Proponuję zastąpić cały blok takim jakiego używaliśmy do ołtarzy”. Majątek (poziom 4) ma dwuskrzydłową bramę w południowej balustradzie przed przęsłem stajni. Herma stoi na cokole zbudowanym jak ołtarz (`bo_growers._altar`), szyja ze stopą wchodzi w głowę. `docs/STYL-BUDOWLI.md` rozdz. 67 pkt 6, 7 i 10.

### 2026-12-05: Łaźnie

Właściciel: „Ok następny budynek”, wybór „Łaźnie (Rekomendacja)”. Ozdoba Atlantydy 4×4: rotunda z kopułą z turkusowej dachówki, piec z drewnem, basen zimnej wody z muszlą, zieleń; trzy historie (labrum, muszla, kąpiący się) (`tools/blender/bo_baths.py`, STYL-BUDOWLI rozdz. 68). Woda płynie bez pracowników (`ALWAYS_WORKING` w `boot.gd`). Mechanika bez zmian.

### 2026-12-05: Łaźnie w stylu obserwatorium, jasny dym, delfin

Właściciel: „Tak, ma iść dym, jaśniejszy”, „Delfinią”, „Popraw budynek łaźni - pójdź bardziej w styl okrągłego budynku z dachem jak w obserwatorium”. Rotunda pod kopułą zastąpiona okrągłą budowlą jak obserwatorium: stopnie, kolumnada, pierścieniowy dach z turkusowej dachówki, bęben z oknami nad nim i stożkowy dach z latarnią. Z komina pieca idzie jasny dym w pętli (nowy materiał `light_smoke`, w shaderze jak `smoke`). W historii z muszlą woda płynie z pyska delfina z brązu. STYL-BUDOWLI rozdz. 68.

### 2026-12-05: Łaźnie, piec połączony z budowlą, ogień, muszla

Właściciel: „Muszla od tyłu jest przezroczysta, popraw”, „Piecyk stoi całkowicie obok budowli i po prostu pali drewno - jaki jest zamysł? Powinien być połączony z budowlą?”, „Popraw ognie w piecu jeśli zostaje bo narazie to jedna warstewka ognistych języków”. Piec zostaje jako praefurnium dosunięte do stopni: kanał pod posadzkę (ogrzewanie podłogi), kocioł z brązu na piecu i rura do sali (ciepła woda). Ogień: żar, trzy polana i trzy rzędy migoczących płomieni. Muszla ma grubość i tylną ściankę. STYL-BUDOWLI rozdz. 68 pkt 5 i 8.

### 2026-12-05: Mur, wieża, brama

Właściciel: „PR i merge. Następnie kolejny budynek”, wybór „Mur, wieża, brama (Rekomendacja)”. Mur z sześciu kawałków na płytkę 2 × 2 m (słupek, koniec, prosty, narożnik, trójnik, krzyż) w trzech historiach; gra dobiera kawałek i obrót po sąsiadach (mur, wieża, brama) i przerysowuje sąsiednie mury po każdej zmianie (`boot.gd` `wall_pick`, `_redraw_walls`). Wieża w dwóch wersjach według kultury miasta (Atlantyda: turkusowy dach i syfony ognia z orichalku). Brama z dwiema wieżami i przejazdem pod łukiem, obrót według orientacji (`gate_turn`). Historia muru według bloku sześciu kolejnych id, żeby odcinek ciągnięty jednym ruchem miał jeden wygląd [ZAŁOŻENIE]. `_restore_buildings` przekazuje teraz `rotation` (brama po wczytaniu zapisu). Mechanika bez zmian (`tools/blender/bo_walls.py`, STYL-BUDOWLI rozdz. 69).

### 2026-12-05: Brama Atlantydy

Właściciel: „Chyba brakuje jeszcze bramy z Atlantydy?”. Brama ma teraz wersję Atlantydy jak wieża (`gatehouse_atlantean_<historia>`): niebiesko-szare ciosy, pas z orichalku, turkusowe dachy z antefiksami, łuk z klinów marmurowych i turkusowych ze zwornikiem z orichalku (wzorzec mostu Atlantydy), skrzydła okute orichalkiem. Gra wybiera ją według kultury miasta (`fort_model`). Mechanika bez zmian (STYL-BUDOWLI rozdz. 69 pkt 5a).

### 2026-12-05: Wejście na mury

Właściciel: „Którędy wchodzi się na mury?”, potem „Robimy 1 i 2”. Wieża ma drzwi na parterze od południa modelu i gra obraca ją drzwiami do najbliższej drogi (`DOOR_TO_ROAD`); na każdym boku drzwi na chodnik muru. Wieża urosła do 8 m (pas między kondygnacjami na 6 m, nad drzwiami na chodnik). Brama ma drzwi z przejazdu do obu wież i drzwi na chodnik nad przejazdem i na dochodzące mury. Schodów przy murze nie ma: na mur wchodzi się z wież i bram, jak wartownicy w mechanice (Z:146). Patrol po murach w rdzeniu to luka L-136 (patrol po murach), poza tą zmianą (STYL-BUDOWLI rozdz. 69 pkt 3a).

### 2026-12-05: Ozdoby greckie, partia 1

Właściciel: „Ok teraz budynki ozdobne”. Pierwsza partia: siedem ozdób greckich bez modeli (kolumna, park, ławka, ogród kwiatowy, altana, labirynt, staw z rybami) w nowym module `tools/blender/bo_aesthetics.py`, każda w trzech historiach z widokiem z daleka, bez ruiny i bez pętli pracy (STYL-BUDOWLI rozdz. 70). Kolumna dostaje trzy porządki jako historie (dorycka z sową, jońska z urną, koryncka ze złoconą szyszką), zgodnie z `docs/ASSETY.md` („3 porządki kolumn”). Altana ma pergolę z rośliną zamiast dachu (rozdz. 2: ozdoby bez dachu). Woda stawu porusza się bez pracowników (`ALWAYS_WORKING`). Następne partie: aleja i bulwar (kafelki ozdobne między drogą), pomnik pamiątkowy, ozdoby Atlantydy.

### 2026-12-05: Ozdoby Atlantydy, partia 2

Druga partia: rzeźba delfinów, planetarium, źródło, ogród topiarny, krąg kamienny (STYL-BUDOWLI rozdz. 74); wszystkie ozdoby Atlantydy mają modele. Planetarium obraca gwiazdy w pętli, gdy miasto żyje (jak woda w ozdobach, `ALWAYS_WORKING`); rozdz. 15 pkt 1 zabrania pętli pracy, a ozdoba nie pracuje, więc ruch traktujemy jak płynącą wodę. Delfin z łaźni dostał rozmiar, materiał i opcję bez pudełka, łaźnie bez zmian bajtowo.

### 2026-12-05: Ozdoby Atlantydy, partia 1

Właściciel: „Tak robimy ozdoby Atlantydy”. Jedenaście ozdób (łaźnie już są) w dwóch partiach jak greckie; pierwsza: poidełko, niski i wysoki obelisk, park wodny, ogród z muszli, zegar słoneczny (STYL-BUDOWLI rozdz. 73, moduł `tools/blender/bo_atlantis_ae.py`). Każda ozdoba ma trzy historie (rozdz. 5), także park wodny, choć `docs/ASSETY.md` notuje w referencji 8 wariantów obrazu: wariant to wygląd, mechanika bez zmian, a trzy historie trzymają tę samą zasadę co reszta budynków. Woda w poidełku i parku wodnym płynie, gdy miasto żyje (`ALWAYS_WORKING`).

### 2026-12-05: Aleja, bulwar, pomnik pamiątkowy

Właściciel: „Tak kontynuuj partię”. Bulwar i aleja dostają model jednego pola ozdoby z chodnikiem od strony drogi; gra obraca każde pole do pola drogi i przeplata dwa wzory wzdłuż drogi (bulwar: kolumna jońska z czarą i cyprys; aleja: oliwka i rabata), więc ciąg bulwarów tworzy kolumnadę wzdłuż ulicy (STYL-BUDOWLI rozdz. 8 pkt 6, rozdz. 71). Wzór wynika z położenia, nie z id, żeby rytm nie rwał się między kolejnymi budynkami. Pomnik pamiątkowy w trzech historiach na wspólnej marmurowej platformie (rozdz. 72); kolumna z trójnogiem ma wysokość z referencji (ok. 8 m).

### 2026-12-05: Pomnik pamiątkowy, kolejne sześć historii

Właściciel: „Ok następny budynek”. Pomnik pamiątkowy ma teraz 9 historii (`docs/ASSETY.md`: 9 pomników): do posągu, kolumny z trójnogiem i tropajonu doszły kula na cokole, lira, marmurowy okręt z założycielem kolonii, laska herolda, eksedra wokół posągu dobroczyńcy i okrągły pomnik chorega z trójnogiem (STYL-BUDOWLI rozdz. 75, `tools/blender/bo_monuments.py`). Każda nawiązuje do osiągnięcia z `data/monuments.json`, ale gra wybiera historię po id budynku, bo rdzeń nie zapisuje, za co pomnik przyznano. Powiązanie historii z osiągnięciem to pytanie 27 w `11-OTWARTE-PYTANIA.md`. Trzy wcześniejsze modele po ponownym eksporcie są identyczne bajt w bajt.

### 2026-12-05: Model pomnika pamiątkowego według osiągnięcia (zapis v52)

Właściciel przyjął rekomendację z pytania 27: „zapisać rodzaj pomnika w budynku i dobierać model według niego”. Rdzeń zapisuje przy postawieniu pomnika, za co go przyznano (`Building::monument`, id z `data/monuments.json`; pierwszy zdobyty rodzaj, jak dotąd zużywany przy budowie), w osobnym bloku zapisu v52 po bloku dni postawienia; gdext podaje go w `get_buildings` i w zdarzeniu postawienia (`monument`); `boot.gd` dobiera historię według `MONUMENT_STORY` (STYL-BUDOWLI rozdz. 75), a pomnik bez rodzaju (zapis sprzed v52) według id. Rozgrywka bez zmian; złote hashe zmienione ręcznie (reguła: format zapisu v52, rodzaj pomnika dla jego modelu). Testy: rodzaj przeżywa zapis, zapis v51 wczytuje się bez rodzaju, migracja starszych zapisów przez v51, bramka demo liczy tylko pomniki ze znanym rodzajem, gra dobiera model kolonii, igrzysk i pomnika bez rodzaju. Zmiana symulacji poszła na gałęzi sesji `claude/determined-edison-oq8ewa`, bo środowisko pozwala wypychać tylko na nią.

### 2026-12-05: Łuk łączący kolumny jako oprawa

Właściciel: „Ok następny budynek”. Kolumny obok siebie łączą się łukiem (Z:154). Rdzeń nie ma łuku jako budynku i go nie potrzebuje (łuk nie zmienia atrakcyjności ani mapy), więc łuk jest oprawą gry: osobny model `column_arch` na dwa pola, stawiany przez `boot.gd` między każdą parą kolumn na sąsiednich polach, obrócony dla pary północ-południe (STYL-BUDOWLI rozdz. 76). Model łuku ma działkę 2 × 1 (wyjątek w `models.py`), bo przycinanie do działki kolumny ucinało jego połowę.

### 2026-12-05: Dom herosa, posąg według herosa w sali

Właściciel: „Ok następny budynek”. Wybrany dom herosa (`heros_hall`), jedyny brakujący budynek zakładki mitologii poza sanktuariami. W referencji każdy heros ma własny obraz sali, a rdzeń wie, który heros mieszka w której sali (`HeroState::hall`, już w zapisie), więc model wybieramy według herosa: gdext podaje `hero` w `get_buildings`, `boot.gd` `heros_hall_model` stawia `heros_hall_<heros>` (posąg z atrybutami) albo `heros_hall` (sala czekająca z trójnogiem). Bez zmiany formatu zapisu. Wariant atlantydzki odłożony (sala ta sama w obu kulturach), STYL-BUDOWLI rozdz. 77.

### 2026-12-05: Sanktuaria jako jeden model w fazach budowy, pierwszy Gaj Dionizosa

Właściciel: „Ok następny budynek”. Z budynków bez modelu zostały sanktuaria i piramidy (kładka to kawałek toru hipodromu, opuszczona rezydencja to opuszczony dom elity; oba już mają modele). Sanktuarium jest jednym modelem na całą działkę, a jego budowę gra pokazuje fazą budowy z udziału wbudowanych ładunków (`boot.gd` `sanctuary_build`), nie z wieku: fundament, posadzka i stopnie od razu (Z:116), potem mury, kolumny, dach, posągi; rusztowanie do ukończenia. Zestaw części w `tools/blender/bo_sanctuary.py` służy następnym bogom. Pierwszy najmniejszy, Gaj Dionizosa (10 × 6), STYL-BUDOWLI rozdz. 78.

### 2026-12-05: Schronienie Hermesa; rusztowanie sanktuarium tylko wokół świątyni

Właściciel: „Lecimy dalej”. Drugie sanktuarium według wielkości, Schronienie Hermesa (12 × 6), z tego samego zestawu (`bo_sanctuary.py`, świątynia przesunięta parametrem `dx`). Kolos to istniejący latający Hermes (`bo_hermes.py`) w skali 1,8. Rusztowanie sanktuariów stoi tylko wokół świątyni (nowy parametr `area` w `Builder.scaffold`), bo na całej działce 20 × 12 m wyglądało jak płot (rekomendacja z raportu Gaju Dionizosa). STYL-BUDOWLI rozdz. 78 pkt 8-9.

### 2026-12-05: Gaje i złoża bogów wewnątrz sanktuarium (R-021)

Właściciel: „Odnośnie mojego wcześniejszego pytania o surowce na terenie świątyń - Zaimplementuj/zaplanuj” (Hades: srebro, Hefajstos: 4 złoża miedzi, Atena: gaj oliwny, Dionizos: 4 winorośle, Hera: 2 kępy pomarańczy przed frontem). Wzorzec S-008: plan sanktuarium ma pola specjalne, w budowie zajęte, po ukończeniu złoże albo roślina. Rdzeń: plan pól w `data/gods_rules.json` `sanctuary_special_tiles` (liczby jak dotąd: 4 rośliny gaju, Hera 2 × 4, 4 pola złoża); pole złoża wychodzi z sanktuarium jako goła skała, roślina jest budynkiem z `parent` = sanktuarium; obrót jak model w grze (ćwierć obrotu przy nieparzystym obrocie). Bez zmiany formatu zapisu (`parent` już zapisywany). Modele Dionizosa i Hefajstosa mają te pola bez posadzki; Atena, Hades i Hera dostaną je przy budowie modeli (STYL-BUDOWLI rozdz. 78 pkt 14). Dema po zmianie: w greckim kraken z roku 6 niszczył chatę, z której wychodził przestępca, więc zachodnia biedna uliczka powstaje w dniu 1000, a we wschodniej stoi urząd utrzymania z wejściem od uliczki (chata nie płonie, strażnik nie wchodzi); w demie Atlantydy modlitwa do Atlasa przesunięta na dzień 540 (wcześniej materiały cytadeli były już na placu i dar nie miał miejsca).

### 2026-12-06: Święta oliwka, brama i murki z zakończeniem (R-022)

Właściciel: „Popraw świętą oliwkę na bardziej szczegółową. Dodaj ozdobną bramkę do świętej oliwki. Z tego suchości reguła do gry: niech żaden murek nie kończy się ostro, tylko pięknym zdobieniem” (odczytane jako „zrób z tego regułę”). Oliwka: korzenie, trzy skręcone pnie z guzami, konary z gałązkami, 40 kęp z prześwitami, owoce, wstęgi pielgrzymów, marmurowy krąg. Brama: dwa filary, belka z meandrem, fronton z złotym wieńcem oliwnym, złocone palmety, otwarta krata z brązu. Reguła R-022 z funkcją `bo_detail.wall_end`; od razu na murach Aresa (palmety), Artemidy (szyszki) i Apollina (urny). Murki w modelach sprzed reguły: lista w BACKLOG. STYL-BUDOWLI rozdz. 3 pkt 13c, rozdz. 78 pkt 11, 13, 15, 16.

### 2026-12-06: Sanktuarium Ateny

Właściciel: „Oki robimy Atenę” (rekomendacja: Atena, 16 × 12, przed Atlasem 14 × 14, bo sprawdza pola specjalne gaju na modelu). Układ Artemidy z `dy` = 6 m (działka o 4 m głębsza). Przednie narożniki (4 pola gaju oliwnego, R-021) bez posadzki i bez rekwizytów, cyprysy przeniesione do tylnych narożników. Osiem rzeźb z danych (Z:120): sześć kariatyd portyku od zachodu i dwie brązowe sowy na kolumnach przy stopniach. Od wschodu święta oliwka w ogrodzeniu, obok gaju bogini (rośliny gaju rysuje gra). Kolos w hełmie z włócznią i tarczą z Gorgoną. STYL-BUDOWLI rozdz. 78 pkt 16.

### 2026-12-06: Sanktuarium Apollina

Właściciel: „Ok następna świątynia”. Następne według wielkości po Artemidzie: Apollo (16 × 10), w układzie Artemidy (`dx` = 6, `dy` = 4). Atrybuty z wiedzy powszechnej, bez nazw z gry referencyjnej: wyrocznia z omfalosem i trójnogiem wśród laurów od zachodu, święte źródło z basenem od wschodu, sześć Muz jako rzeźby (6 z danych, Z:120), kolos z kitarą. Pól specjalnych Apollo nie ma (R-021). Laury w widoku z daleka mają te same kępy co z bliska (rzadsza siatka): jedna bryła korony nie mieściła się w limicie `check_lod_fit`. STYL-BUDOWLI rozdz. 78 pkt 15.

### 2026-12-05: Sanktuarium Artemidy

Właściciel: „Zgodnie z rekomendacją” (rekomendacja: Artemida, 16 × 10, z gajem, łukiem i kołczanem). Gaj cyprysów od zachodu, mur z trofeami myśliwych od wschodu, pochodnie przy ołtarzu, sześć łowczyń jako rzeźby (6 z danych). Łania przy posągu odłożona: brak modelu całego jelenia, sylwetka z generatora bydła byłaby krową. STYL-BUDOWLI rozdz. 78 pkt 13.

### 2026-12-05: Sanktuarium Hefajstosa; PR gałęzi roboczej

Właściciel: „PR i merge. Kolejny budynek”. PR z modelami od mur do Aresa; Hefajstos (13 × 8, drugi z pary) w układzie Aresa: kuźnia w portyku od zachodu, trzy złocone trójnogi od wschodu, sześć złotych służebnic jako rzeźby (6 z danych), ogień na ołtarzu. STYL-BUDOWLI rozdz. 78 pkt 12.

### 2026-12-05: Sanktuarium Aresa

Właściciel: „Ok kolejny budynek”. Następne według wielkości: Ares i Hefajstos (oba 13 × 8); najpierw Ares. Działka głębsza (16 m), więc zestaw dostał parametr `dy` (przesunięcie na południe); dawne sanktuaria bez zmian. Zaprzęg z brązu powstał z koni i rydwanu ranczo; rydwan odlany w brązie zmianą materiału po zbudowaniu (`_cast`), dyszel biegnie między końmi; jarzma na kłębach nie ma (wymagałoby osobnej uprzęży). STYL-BUDOWLI rozdz. 78 pkt 11.

### 2026-12-05: Sanktuarium Afrodyty; hermy bez zmian

Właściciel: „Hermy zostają jak są, robimy Afrodytę”. Trzecie sanktuarium według wielkości, sanktuarium Afrodyty (14 × 6), z tego samego zestawu (`bo_sanctuary.py`, `dx` = 4 m). Atrybuty z wiedzy powszechnej: róże i mirt, gołębie, muszla, lustro, jabłko. Z lewej ogród różany ze źródełkiem dla gołębi, z prawej basen w kształcie muszli, kolos z brązu ze złoconym jabłkiem, sześć postaci (6 rzeźb z danych, Z:122) z lustrami. Rusztowania na świątyni i kolosie. Nazwa w grze neutralna („sanktuarium Afrodyty”, `game/i18n/buildings.csv`). STYL-BUDOWLI rozdz. 78 pkt 10.

### 2026-12-05: Katalog budynków w częściach

Właściciel: „przebuduj plik podgląd budynków” (wybór: jeden katalog z menu wszystkich budynków po kategoriach), potem: „Co do katalogu - dodaj kolejny jeśli poprzedni już się wypełnił”. Katalog to artefakt: każdy budynek w jednym wariancie (dom zwykły osobno na każdy poziom), z bliska, z daleka, ruina z upadkiem, suwaki stanu jak w grze. Część 1: https://claude.ai/artifact/Dj98S7LG2LBrrg1nTsBMG2, 105 budynków, 402 pliki, 233 MB. Jedna wersja artefaktu mieści 256 MB i 511 plików. Generator `tools/catalog/build_catalog.py` dokłada nowe budynki do ostatniej części do 240 MB i 500 plików, potem zakłada następną; części linkują do siebie (`tools/catalog/parts.json`, BUILD.md). Starsze przeglądarki warsztatów zostają bez zmian.

### 2026-12-06: R-022 w zagrodzie, mównicy i hipodromie

Właściciel: „Tak robimy zakończenia teraz”. Zagroda bydła: tynkowane filary pod kamienną nakrywą z donicą ziół przy bramie zagrody (murek skrócony o 6 cm, żeby filar nie wszedł w słupy bramy), przy przejściu dziedzińca i na północnych końcach murków dziedzińca (zachodni krótszy, 0,28 m, przez słup wiaty). Mównica: balustrada skrócona do x 0,9-3,1 m, na końcach marmurowe filary ze złoconą palmetą, lico tylne równo z krawędzią bemy. Hipodrom: słupki u stóp schodów kładki od ulicy zastąpione filarami, które zamykają mur tylny (turkusowy gzyms, szyszka z orichalku); balustrada schodów kończy się w filarze, niebieski pas muru tylnego kończy się przed filarem. `D.wall_end` ma nowe parametry `cap`, `metal` i zwieńczenie `"pot"`. STYL-BUDOWLI rozdz. 3 pkt 13c.

### 2026-12-06: Przegląd R-022 we wszystkich modelach i sanktuarium Atlasa

Właściciel: „Przejrzyj pozostałe modele”, potem „W międzyczasie rób następną świątynię”. Przegląd w czterech grupach (rendery z czterech stron, zbliżenia, kod): wolne końce murków miały lepianka (poziom 3, cztery filary z donicą), zamożne gospodarstwa (filar z donicą przy domu), spichlerz (cztery filary z urną przy bramach), lecznica (filary z donicą przy bramie zamiast słupków i na końcach murków bocznych), kolegium (końce oparcia eksedry, palmeta), eksedra pomnika pamiątkowego (palmeta; oparcie cieńsze, by cokół filara zmieścił się na platformie), przeprawa kamienna (urna) i most Atlantydy (szyszka z orichalku; bryła kolizji mostu podzielona przy końcach). Bez wolnych końców: pozostałe mieszkania, domy elity, agory, stoiska, gospodarstwa i warsztaty, budynki miejskie, ozdoby, sanktuaria Dionizosa, Hermesa, Afrodyty i Hefajstosa. Mur obronny bez zmian (to mur, nie murek; blanki obiegają koniec). Płoty, plecionki i żywopłoty nie podlegają regule. Sanktuarium Atlasa (14 × 14): kolos dźwigający kulę nieba, ogród Hesperyd z czterema Hesperydami (4 rzeźby z `data/gods.json`), wotywny stos kamieniarzy, dwa portyki; STYL-BUDOWLI rozdz. 78 pkt 17.

### 2026-12-06: R-022, decyzje do przeglądu

Właściciel: „Decyzje: 1.ok ; 2.ok”. 1: mur obronny (`wall_end_*`, `wall_post_*`) zostaje bez filara, reguła R-022 dotyczy murków. 2: na murku podwórza lepianki zostają cztery filary, także na końcach 0,25 m od brzegu działki (to wolne końce).

### 2026-12-06: Ogród Demeter

Właściciel: „Robimy Demeter i dodajemy atlasa”. Ogród Demeter (18 × 12, następny według wielkości): kolos z pochodnią i kłosami, 10 dziewcząt z koszami pierwocin wzdłuż drogi (10 rzeźb z `data/gods.json`), święte pole pszenicy od zachodu, klepisko z kopcem ziarna od wschodu, dwa portyki; STYL-BUDOWLI rozdz. 78 pkt 18. Sanktuaria Atlasa i Demeter dodane do tomu 2 katalogu modeli.

### 2026-12-06: Sanktuarium Hery

Właściciel: „Ok robimy według rekomendacji” (następne według wielkości: Hera, 20 × 12). Sześć rzeźb z `data/gods.json` to malowane marmurowe pawie wzdłuż drogi do kolosa. Od zachodu krosno peplosu, od wschodu zagroda świętych krów (Hera uświęca zagrody bydła, `data/buildings.json`). Przednie narożniki wolne na dwa gaje pomarańczy według planu pól specjalnych (STYL-BUDOWLI rozdz. 78 pkt 14). Przy okazji B-044 (ziemia za murkiem przykryta płytami posadzki) naprawiony także u Atlasa i Ateny. STYL-BUDOWLI rozdz. 78 pkt 19.

Właściciel: „Zacznij od Hadesa: te trzy ostatnie zrób z rozmachem, wielopoziomowe”. Sanktuarium Hadesa ma trzy poziomy: dziedziniec z kolosem Hadesa i Cerberem, Styksem z łodzią i grotą oraz rogiem obfitości; środkowy taras 2 m z ołtarzem, portykami, łąką asfodeli i granatowcami Persefony; górny taras 4 m ze świątynią. Tarasy i schody to nowe funkcje (`_terrace`, `_stair`); świątynię, ołtarz i portyki na tarasie buduje ten sam kod co w innych sanktuariach z podmienionymi stałymi (`_level`), rusztowania stają na podłodze tarasu (`scaffold(base=...)`). Cztery rzeźby to postacie z pochodniami z czarnego marmuru przy schodach. Przednie narożniki wolne na srebro. Posejdon i Zeus według tego samego wzorca. STYL-BUDOWLI rozdz. 78 pkt 20.

Właściciel po pierwszej wersji Hadesa: „popraw łódź, możesz użyć jako wzoru naszej łodzi rybackiej, oczywiście całej czarnej”, „czym jest to białe??”, „popraw róg obfitości”, „co to za kwiaty na piętrze?”. Łódź przewoźnika ma kadłub łodzi rybackiej (`bo_fishery.hull`) w czarnych smołowanych deskach. Biały opar z groty zastąpiony bramą z prętów z brązu (brama Hadesa). Róg obfitości przebudowany: leży na boku, wylot na podeście pełen srebra, ciało zawija się w górę do czubka, wstęgi z orichalku, skarb wysypuje się jęzorem. Kwiaty na środkowym tarasie: asfodele i narcyzy, bez zmian. STYL-BUDOWLI rozdz. 78 pkt 20.

Właściciel: „Ok, następny budynek”. Sanktuarium Posejdona według wzorca Hadesa (trzy poziomy, te same funkcje tarasów, schodów i `_level`), z wodą spływającą po poziomach: delfin z brązu tryska do kanału na środkowym tarasie, kanał przelewa się taflą do wielkiego basenu z kolosem na skale. Dwanaście rzeźb z `data/gods.json` to osiem skaczących delfinów z brązu w basenie i cztery konie z brązu przy schodach (Posejdon uświęca stadniny). Nowe funkcje: `_rect_pool`, `_curtain` (przelew jako jedna tafla), `_stone_pine`. STYL-BUDOWLI rozdz. 78 pkt 21.

Właściciel: „Tak” (na propozycję czterech poziomów dla Zeusa). Sanktuarium Zeusa ma dziedziniec i trzy tarasy po 1,5 m (te same funkcje co Hades i Posejdon) z jedną osią schodów na szczyt, gdzie stoi największa świątynia sanktuariów. Kolos to Zeus na tronie z kości słoniowej i złota z Nike na dłoni i berłem z orłem (nowa funkcja postaci siedzącej `_enthroned`). Dwadzieścia dwie rzeźby z `data/gods.json`: 4 orły na kolumnach, 4 Nike na kolumnach i 14 posągów Zeusa z brązu z piorunem. Wyrocznię (korzyść Zeusa w grze) pokazuje dąb otoczony sześcioma trójnogami. STYL-BUDOWLI rozdz. 78 pkt 22.

Właściciel: „Tak” (Cytadela Posejdona jako ostatnie sanktuarium). Cytadela jest atlantydzka, więc dostała inny układ niż greckie: koncentryczne pierścienie lądu i wody wokół wyspy (wzór z opowieści Platona, wiedza powszechna), mury z trzech kamieni pod brązem i orichalkiem, okrągła świątynia pod kopułą, kolos w rydwanie-muszli ze skrzydlatymi końmi. Dwie rzeźby z `data/gods.json` to Nereidy z delfinami. Nowe funkcje: `_round_wall`, `_ring_paving`, `_water_ring`, `_temple_dome`, `sea_chariot`. STYL-BUDOWLI rozdz. 78 pkt 23.

Właściciel: „Robimy przegląd sanktuariów. Zdecydowanie mają się wyróżniać na tle miasta”, potem wybór trzech środków (wysokość, kolor dachów, mur i brama) i próby na Hermesie, a po próbie „Tak” na przeniesienie na resztę. Zestawienie z kamery gry pokazało, że wśród domów poziomu 5-7 sanktuaria giną. Wszystkie 14 greckich dostały świątynię z kalenicą ok. 10,6 m (tarasowe już ją miały), posąg boga na filarze, dachówkę portyków i bramy w kolorze boga zamiast terakoty oraz mur temenosu z bramą od frontu (R-023, STYL-BUDOWLI rozdz. 78 pkt 25). Cytadela zostaje bez zmian.

### 2026-12-10: Ósme demo, cuda Atlantydy
- Decyzja: każdy typ budynku z modelem stoi w którymś demie. Brakowało 15 typów: 14 pomników dodatku (grobowce schodkowe, kolumny nieba, kaplice, grobowiec wszystkich bogów, ołtarz i świątynia olimpijska, wieża niebios, sala cudów; P:26-28) i warsztat czarnego marmuru (P:9). Mają własne demo `scenarios/demo_atlantis_wonders.json` (`tools/make_demo_atlantis_wonders.py`, bramka `core/tests/test_demo_atlantis_wonders.cpp`, ósmy przycisk demo): miasto z dema bogów Atlantydy (rzędy 0-55, sanktuaria Hery, Atlasa i Posejdona dają kaplicom bogów) i na południe pole cudów (rzędy 56-99) z trzema ulicami, dwiema gildiami rzemieślników, kamieniołomem czarnego marmuru i drugą faktorią. Faktoria miasta sprowadza marmur i orichalk, faktoria pola rzeźby i drewno (karawana bierze 8 ładunków w kolejności towarów, faktoria mieści 32, więc jedna faktoria zapychała się nadwyżką); magazyny kamienia mają limity marmuru 20, orichalku 8, czarnego marmuru 8, bez rzeźb i drewna. Bramka: wygrana (3 sanktuaria i 14 pomników), blok z kamieniołomu w magazynie, brak odrzuconych poleceń, brak budynków odciętych od wjazdu; demo kończy się ok. dnia 2600 (7 lat), test trwa ok. 20 s.
- Powód: polecenie właściciela z 2026-12-10 („Dodaj wszystkie modele do dem i zbuduj apk”). Koszt pomników (ok. 2800 marmuru) przekracza zapas każdego z istniejących dem.
- Bez modelu w żadnym demie zostają typy rysowane inaczej: `road`, `clear_land`, `bridge`, `sanctuary`, `abandoned_residence`, `ruins`.

### 2026-12-11: Praca spacerujących przy celu
- Decyzja: górnik, drwal i kamieniarz stojący przy skale lub drzewie (faza `AtTarget`, `WalkerJob::Extract`) grają zamach narzędziem, obróceni do celu. Zamach jest nasz (kierunki kości w kluczach, `bo_person.SWINGS`) na nogach klipu postoju, bo paczki Mixamo nie mają pracy kilofem ani siekierą. Trzecia część pętli osoby. Symulacja bez zmian; gdext podaje kafel celu do obrotu (tylko prezentacja).
- Powód: właściciel „Tak” na propozycję klipu pracy przy celu (przykład z propozycji: czerpanie wody przez nosiwodę).
- Odstępstwo od przykładu: nosiwoda nie dostał pracy, bo symulacja nigdy go nie zatrzymuje (spacerujący po drogach). Praca przy studni wymagałaby zmiany symulacji.
- Skutek: `bo_people.Clip(swing=...)`, `bo_person.WORK`, `SWINGS`, `WORK_STEP`; kilof i siekiera na dłoni; `people.json` z `work_at`, `work`, `work_frames`; `get_walkers` z `work_x`, `work_y`; `boot.gd work_second`, `work_heading`, `PHASE_AT_TARGET`; przeglądarka z trybem „Praca”; STYL-POSTACI rozdz. 7 pkt 6, błąd 18.

### 2026-12-11: Postój spacerujących
- Decyzja: stojący spacerujący (0,3 s bez ruchu, także w pauzie) gra klip postoju zamiast zastygać w pół kroku. Postój to druga część pętli osoby (po chodzie), klatki co 2/24 s; klipy `mx_fem/idle` i `mx_farm/holding idle` (S-015), ręka z rekwizytem ustawiona jak w chodzie. Symulacja bez zmian.
- Powód: właściciel „Tak” na propozycję klipu postoju po zrobieniu 98 osób.
- Skutek: `bo_person.IDLE_CLIPS`, `IDLE_STEP`, `Clip(hold_turns=...)`; `people.json` z `frames`, `idle_at`, `idle`, `idle_frames`; `boot.gd person_second`, `idle_second`, `WALKER_STILL`; przeglądarka postaci z trybem „Postój”; pętle osób 12 MB (było ok. 2,5 MB); STYL-POSTACI rozdz. 7 pkt 5, błędy 16-17.

### 2026-12-11: Osoby z generatora kart, 98 spacerujących
- Decyzja: każdy spacerujący z ciałem to osoba z karty deterministycznego generatora (`tools/blender/bo_people_gen.py`): płeć, wiek, wzrost, status, wygląd (skóra, włosy, broda, kolory stroju, obuwie) i historia z SHA-256 napisu rola:numer. 49 ról ze spisu po 2 osoby; model z karty buduje `bo_person.build` na ciele mężczyzny lub kobiety UBC. Gra wybiera osobę po id spacerującego (`people.json`, `boot.gd person_model`); symulacja bez zmian. Skrót kart pilnuje `check_people.py` w CI.
- Powód: właściciel „rób resztę - proponuję, aby postacie te tworzył deterministyczny generator - z ich historią, wyglądem, płcią, wiekiem i statusem społecznym”.
- Skutek: modele `walker_<rola>_<k>` (98, ok. 30 MB) w miejsce `walker_water_bearer` i `walker_grower`; `game/models/people.json`; `boot.gd` bez `PEOPLE_WALKERS`, `WALKER_STRIDE`, `WALKER_CYCLE`; materiał `bread`; przeglądarka postaci z modelami w plikach obok strony; STYL-POSTACI rozdz. 10 i 12. Historie poza grą do czasu przeniesienia do katalogów języków.

### 2026-12-11: Ogrodnik, druga postać; poprawka chitonu
- Decyzja: na prośbę „Zrób rolnika” powstał ogrodnik (`grower`, robotnik gaju oliwnego; w spisie nie ma wiersza „rolnik”, ogrodnik jest jego odpowiednikiem): ciało UBC, chiton, słomkowy kapelusz, kosz oliwek w prawej dłoni, klip Mixamo „holding walk”. Kosz zbudowany wiszący według średniej macierzy dłoni w cyklu. Wyższy krok klipu odsłonił skórę biodra i uda przy spódnicy oraz tkaninę przez pas; chiton dostał owalną górę spódnicy, większe wagi ud, pas owalny na miednicy. Poprawka objęła nosiwodę (wspólna funkcja).
- Powód: wiersz spisu przyjęty przez właściciela; lista odbioru STYL-POSTACI rozdz. 9.
- Skutek: `bo_people.grower`, `straw_hat`, `olive_basket`, `_mean_matrix`; model `walker_grower`; `boot.gd` krok 0,752 pola, cykl 1,367 s; nosiwoda przebudowana; `build_view=90` z dwoma rzędami; STYL-POSTACI rozdz. 4-6, 8 (błędy 9-10), 10.

### 2026-12-11: Osobny przewodnik i przeglądarka postaci
- Decyzja: postacie mają własny przewodnik `docs/STYL-POSTACI.md` (reguła R-025: najpierw całe ciało, potem ubranie warstwami) ze spisem 49 ludzi spacerujących, rozdziałem ubrań, rekwizytów, ruchu, znanych błędów i listą odbioru, oraz własną przeglądarkę `tools/people` (artefakt: chód po polach i w miejscu, z bliska i z daleka, widok kości). Katalog budynków pomija modele `walker`. Rozdział 87 STYL-BUDOWLI odsyła do nowego przewodnika.
- Powód: właściciel „Zrób oddzielną przeglądarkę dla modeli i oddzielny styl modelowania z przewodnikiem wypracowany dla reszty modeli”.
- Spis postaci (wygląd, rekwizyt, klip 49 ludzi) przyjęty przez właściciela 2026-12-11: „Akceptuję spis”.
- Skutek: `docs/STYL-POSTACI.md`, `docs/10-REGULY.md` R-025, `tools/people/` (`build_viewer.py`, `viewer.template.html`, `README.md`), `tools/catalog/build_catalog.py`, CLAUDE.md, BUILD.md.

### 2026-12-11: Nosiwoda na ciele Quaternius, skórowanie na dwie kości
- Decyzja: nosiwoda w grze ma ciało Quaternius UBC (S-016, CC0); ciało z naszych brył usunięte. Wierzchołek idzie za dwiema kośćmi o największej wadze (mieszanie liniowe macierzy w `building.gdshader`); druga kość i jej waga w UV2.y (`1 - UV2.y` = kość + waga, waga do 0,5), więc plik pętli i shader zostają te same, bez formatu VAT. Próba `walker_water_bearer_q` i zrzut `build_view=91` usunięte.
- Powód: właściciel „Tak przejść na Quaternius” po zrzucie porównawczym; sztywne części dawały szczeliny na stawach i poszarpany bark.
- Skutek: `bo_people.water_bearer` na UBC, `models.py` wymaga `BO_MIXAMO` i `BO_QUATERNIUS` dla spacerujących, `WALKER_STRIDE` 0,820 pola, STYL-BUDOWLI rozdz. 87.

### 2026-12-10: Próba ciała Quaternius dla nosiwody
- Decyzja: obok nosiwody z naszych brył powstaje próba `walker_water_bearer_q` na ciele Quaternius UBC (S-016, CC0) z chodem Mixamo przeniesionym obrotami kości; obecny model zostaje w grze do werdyktu właściciela.
- Powód: właściciel „zrób szybką próbę” po porównaniu renderów; pakiet okazał się dostępny przez publiczny link Dysku.
- Skutek: `bo_people.water_bearer_q`, zmienna `BO_QUATERNIUS`, zrzut `build_view=91`, STYL-BUDOWLI rozdz. 87 pkt 8.

### 2026-12-10: Pierwszy spacerujący z ciałem: nosiwoda
- Decyzja: ludzi budujemy jak budynki, skryptem z naszych brył, ale na szkielecie Mixamo; każda kość to sztywna część, ruch klipu Mixamo wypiekamy do pętli pracy w formacie budynków (`_loop.bin`), bez nowego shadera. Sekunda pętli w grze wynika z przebytej drogi. Klipy czytamy z folderu właściciela poza repo (`BO_MIXAMO`), do repo trafia tylko pętla (R-017). Paczki Quaternius z postaciami nie przeszły przez łącznik Dysku (limit 10 MB), modele z Sketchfab (CC BY) tylko jako wzór.
- Powód: właściciel „zrób nosiwodę” po przeglądzie paczek (S-015..S-017); sztywne części pozwalają użyć gotowego potoku, kontroli i shadera; krótki chiton zakrywa biodra, więc sztywność nie razi. Długie szaty (kobiety, kapłani) będą wymagać skórowania wierzchołków (osobny format VAT, prototyp E4).
- Skutek: `tools/blender/bo_people.py`, model `walker_water_bearer`, materiały `skin` i `hair`, `boot.gd` `PEOPLE_WALKERS`, zrzut `build_view=90`, STYL-BUDOWLI rozdz. 87.
- 2026-12-11, chwyty postaci. Polecenie właściciela: „W modelach należy poprawić chwyt przedmiotów - opracuj wydajny sposób na mierzenie tego”, potem „Tak” na propozycję „Poprawiać chwyty zgiętymi palcami, zaczynając od narzędzi z trzonkiem?”. Decyzje: pomiar samą geometrią (`grips.py`, cztery liczby, zapadka `BASE`); palce zginane kośćmi przed decymacją ciała (pięść, luźna, otwarta według rekwizytu); rzeczy niesione na uchu z poprzeczką przez pięść, tarcze z uchwytem. Rzecz na innej kości niż dłoń mierzona tylko z dłonią otwartą, która ją podtrzymuje. Potem „Tak” na poprawę lewej ręki nosiwody: dłoń w stałym miejscu względem głowy, ręka dogięta dwiema kośćmi (STYL-POSTACI rozdz. 6 pkt 9).
