# Reguły projektowe

Reguły destylujemy ze źródeł (`09-ZRODLA.md`) i z decyzji autora. Reguła "obowiązuje" jest wiążąca dla dokumentów i kodu.

## Statusy

- **propozycja:** wydestylowana, czeka na akceptację autora.
- **obowiązuje:** zaakceptowana.
- **zawieszona:** w konflikcie lub do ponownej oceny.
- **wycofana:** zastąpiona inną regułą (podajemy którą).

## Kategorie

`OGÓLNE`, `MIASTO`, `DOMY`, `SPACERUJĄCY`, `EKONOMIA`, `RELIGIA`, `MIT` (herosi, potwory), `WOJSKO`, `ŚWIAT` (mapa świata), `SCENARIUSZE`, `UX`, `TECH`, `OPRAWA`, `PROCES`.

## Format reguły

```
### R-NNN [KATEGORIA] <nazwa reguły>
- Status: propozycja
- Źródło: S-NNN / decyzja autora RRRR-MM-DD
- Treść: <jedno lub dwa zdania, jednoznacznie sprawdzalne>
- Uzasadnienie: <po co ta reguła>
- Wpływ na: <dokumenty / systemy, które trzeba dostosować>
- Historia: RRRR-MM-DD utworzona
```

## Reguły

### R-001 [OGÓLNE] Mechanika 1:1 z referencją
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-26 ("Domyślnie mechanika ma być 1:1 w całej grze. Później będziemy rozbudowywać"); S-001, S-002
- Treść: Mechaniki rozgrywki odtwarzają 1:1 grę referencyjną i dodatek według `docs/gameplay/`. Każde odstępstwo ma wpis w `docs/ODSTEPSTWA.md`; rozbudowa wymaga nowej reguły.
- Uzasadnienie: wymaganie właściciela.
- Wpływ na: `docs/gameplay/`, `data/`, `04-MECHANIKI.md`, testy zgodności.
- Historia: 2026-11-26 utworzona jako propozycja; 2026-11-26 obowiązuje po potwierdzeniu właściciela, treść zaostrzona do 1:1

### R-002 [OGÓLNE] Własna tożsamość
- Status: propozycja
- Źródło: `02-ORYGINALNOSC.md`
- Treść: Nazwy własne wymyślone przez twórców gry referencyjnej, jej grafika, audio, teksty, mapy i kampanie nie trafiają do gry.
- Uzasadnienie: bezpieczeństwo prawne i własna marka.
- Wpływ na: cała treść gry.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-003 [UX] Telefon jako platforma pierwszorzędna
- Status: propozycja
- Źródło: decyzja autora 2026-11-26
- Treść: Każda funkcja musi być w pełni dostępna dotykiem na telefonie 6" w orientacji poziomej.
- Uzasadnienie: autor wskazał grę na telefonie jako wymaganie.
- Wpływ na: `06-MOBILE-UX.md`, `07-TECHNOLOGIA.md`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-004 [TECH] Brak sztucznych limitów
- Status: propozycja
- Źródło: decyzja autora 2026-11-26
- Treść: Limity liczby postaci, budynków i wielkości mapy wynikają wyłącznie z budżetów wydajności, nigdy z ograniczeń przeniesionych z gry referencyjnej.
- Uzasadnienie: autor chce gry bez ograniczeń sprzętowych oryginału.
- Wpływ na: `05-SYMULACJA.md`, `07-TECHNOLOGIA.md`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-005 [MIASTO] Droga jako warunek działania
- Status: obowiązuje
- Źródło: S-001 (Z:24-25)
- Treść: Każdy budynek wymaga przylegania do drogi, z wyjątkami: struktury estetyczne, tereny rekreacyjne, pomniki, mury, drzewa i krzewy sadów, zwierzęta hodowlane.
- Uzasadnienie: fundament logistyki gatunku.
- Wpływ na: walidacja budowy, `data/buildings.json` (`requires_road`).
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-006 [SPACERUJĄCY] Dwa typy spacerujących i blokady
- Status: obowiązuje
- Źródło: S-001 (Z:19-20, Z:25-26)
- Treść: Spacerujący losowy zawraca na Roadblock, spacerujący celowy przez niego przechodzi. Wykonawcy kultury i nauki są celowi w drodze ze szkoły do miejsca występu i losowi po wyjściu z miejsca występu.
- Uzasadnienie: mechanika sterowania pokryciem usług.
- Wpływ na: `data/walkers.json`, system spacerujących.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-007 [DOMY] Regres do najwyższego spełnionego poziomu
- Status: obowiązuje
- Źródło: S-001 (Z:31-32, Z:34)
- Treść: Dom bez wymaganego dobra spada do najwyższego poziomu, którego wymagania spełnia (Townhouse bez żywności staje się Hut). Dom elity bez żywności, wełny, oliwy, kultury albo wysokiej atrakcyjności zostaje opuszczony.
- Uzasadnienie: kluczowe napięcie ekonomii.
- Wpływ na: system ewolucji domów, `data/housing.json`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-008 [EKONOMIA] Żywność tylko ze spichlerza, pszenica w magazynie tylko dla koni
- Status: obowiązuje
- Źródło: S-001 (Z:40, Z:68-71, Z:148)
- Treść: Food vendor pobiera żywność wyłącznie z Granary i z importu; pszenica w Storehouse służy tylko Horse Ranch; Horse Ranch nigdy nie bierze z Granary.
- Uzasadnienie: rozdzielenie łańcuchów żywności i koni.
- Wpływ na: logistyka, `data/goods.json`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-009 [EKONOMIA] Towar na eksport i towar gromadzony są wyłączone z użytku
- Status: obowiązuje
- Źródło: S-001 (Z:78-80)
- Treść: Towar w budynku handlowym ustawionym na sprzedaż oraz towar oznaczony do gromadzenia nie mogą być użyte przez przemysł, budowy ani vendorów (peddler może sprzedać zapas już będący w Agorze).
- Uzasadnienie: decyzje alokacyjne gracza.
- Wpływ na: logistyka, handel.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-010 [RELIGIA] Ofiary warunkiem działania sanktuarium
- Status: obowiązuje
- Źródło: S-001 (Z:124), S-002 (P:22)
- Treść: Kapłani pobierają kozy, owce, bydło, a w ich braku żywność z Granary. Długi brak ofiar wyłącza korzyści sanktuarium.
- Uzasadnienie: koszt utrzymania łaski boga.
- Wpływ na: system religii, `data/gods.json`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-011 [PROCES] Praktyki projektu
- Status: obowiązuje
- Źródło: S-003, decyzja właściciela 2026-11-26
- Treść: Obowiązują zasady z `docs/PRAKTYKI.md`; skrót w `CLAUDE.md`.
- Uzasadnienie: doświadczenie z trzech projektów właściciela.
- Wpływ na: cały proces i kod.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-012 [PROCES] Hierarchia źródeł
- Status: obowiązuje
- Źródło: decyzja koordynatora 2026-11-26 po dodaniu S-004 i S-005; potwierdzona przez właściciela 2026-11-26 ("Przyjmuję R-012")
- Treść: Reguły jakościowe bierzemy z instrukcji (S-001, S-002). Liczby bierzemy z tabel modelu gry w S-004, potem z opisowych stron S-004, potem z pomiarów S-005. Każda rozbieżność ma wpis K-NNN w `docs/gameplay/98-konflikty-zrodel.md`.
- Uzasadnienie: instrukcja opisuje zasady, ale nie podaje liczb; tabele S-004 pochodzą z plików gry; pomiary forum bywają niespójne.
- Wpływ na: `docs/gameplay/`, `data/`.
- Historia: 2026-11-26 utworzona; 2026-11-26 potwierdzona przez właściciela

### R-013 [OGÓLNE] Domyślny poziom trudności Hero
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-26 ("domyślnie Hero")
- Treść: Gra ma 5 poziomów trudności 1:1 z referencją (Beginner, Mortal, Hero, Titan, Olympian). Domyślny jest Hero. Testy, audyty i złoty hash używają poziomu Hero, chyba że test dotyczy innego poziomu.
- Uzasadnienie: decyzja właściciela; Hero to poziom bazowy tabel okupu (100%).
- Wpływ na: `data/difficulty.json`, testy, audyty.
- Historia: 2026-11-26 utworzona

### R-014 [PROCES] Algorytmy spoza źródeł Zeusa
- Status: obowiązuje
- Źródło: lektura S-006 (Julius), S-007 (Akhenaten), S-008 (eZeus), 2026-11-26
- Treść: Gdy S-001..S-005 nie opisują algorytmu, przyjmujemy rozwiązanie rodziny silnika potwierdzone w S-006 i S-007, o ile nie przeczy pomiarom Zeusa. Gdy rodzina milczy, przyjmujemy rozwiązanie S-008 jako założenie robocze. Oznaczenia [RODZINA] i [eZeus] w `docs/gameplay/24-algorytmy-silnika.md`. Kodu tych projektów nie kopiujemy (GPL/AGPL).
- Uzasadnienie: S-006 i S-007 wiernie odtwarzają poprzedników Zeusa na tym samym silniku; ich wartości pokrywają się z pomiarami Zeusa (czas, prędkości, zasięgi). S-008 czyta z oryginału tylko scenariusze, reguły symulacji ustala autor.
- Wpływ na: `docs/gameplay/24-algorytmy-silnika.md`, `data/`.
- Historia: 2026-11-26 utworzona; 2026-11-26 obowiązuje (zgoda właściciela na rekomendacje pyt. 22-23 wraz ze stanem dokumentacji)

### R-015 [TECH] Natywny rendering i biblioteki od początku
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-26
- Treść: Gra celuje w natywne API: renderer Godota Mobile (Vulkan) na telefonach, rdzeń w C++ przez GDExtension. Renderer Compatibility (OpenGL ES 3 / poziom WebGL 2) nie jest celem i nie jest bazą testów wizualnych. Testy wizualne w kontenerze idą na Vulkanie programowym (lavapipe) w rendererze Mobile.
- Uzasadnienie: właściciel chce pracować bez ograniczeń poziomu przeglądarki; telefon odniesienia (Xiaomi 15T Pro) obsługuje Vulkan.
- Wpływ na: `docs/07-TECHNOLOGIA.md`, `docs/SILNIK.md`, shadery i materiały (muszą działać w rendererze Mobile).
- Historia: 2026-11-26 utworzona


### R-016 [PROCES] Co wymagało sondy, staje się kontrolą
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-27 („wszystko, co kosztuje sondowanie, powinno stawać się kandydatami do determinizmu”)
- Treść: Każde pytanie o stan symulacji, na które odpowiedź wymagała sondy (zmienna `BO_DEMO_*`, program na zapisie, ręczny przegląd raportu lub logu), w tym samym zadaniu zamienia się w kontrolę automatyczną, jeśli problem może wrócić bez ostrzeżenia (błąd stanu, cicha porażka, błąd mapy lub autopilota): niezmiennik, próg twardy, kontrolę statyczną, test regresji albo zapadkę. Strojenie jednego demo zostaje raportem. Wyjątek tylko z wpisem i uzasadnieniem w `docs/PLAN-ODPORNOSCI.md` rozdz. 3.
- Uzasadnienie: demo są deterministyczne, ale chaotyczne; bez kontroli ten sam problem wraca po każdej zmianie i znów kosztuje sondowanie.
- Wpływ na: `docs/PLAN-ODPORNOSCI.md`, `docs/PRAKTYKI.md` rozdz. 4-6, bramki demo, `core/src/invariants.cpp`, `core/src/health.cpp`.
- Historia: 2026-11-27 utworzona; 2026-11-27 doprecyzowana: kontrola dla problemów, które mogą wrócić, strojenie demo raportem (plan, wersja 2)

### R-017 [ASSETY] Licencje assetów: własne, CC0, animacje Mixamo
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-27 (odpowiedzi 1a, 2 „tak CC0”, 3; animacje z Mixamo od właściciela)
- Treść: Do repozytorium wchodzą tylko: assety własne (modele budowane skryptami `tools/blender/`), tekstury i inne zasoby na licencji CC0 (np. ambientCG, Poly Haven) oraz animacje postaci z Mixamo dostarczone przez właściciela, wypiekane do naszych modeli. Każdy plik ma wpis w rejestrze pochodzenia `game/models/provenance.json` (plik, źródło, autor, licencja, zmiany). Żadnych assetów, kształtów ani przeróbek grafiki z gry referencyjnej (R-002). Grafikę oryginału wolno oglądać i analizować (zrzuty od właściciela, dane sprite'ów z eZeus: rozmiary, liczby klatek i wariantów) pod kątem proporcji, kolorystyki, kompozycji i rytmu miasta; wnioski zapisujemy słowami i liczbami w `docs/STYL-BUDOWLI.md`, bez odrysowywania kształtów i bez plików graficznych oryginału w repo.
- Uzasadnienie: CC0 nie wymaga podawania autora i pozwala na grę komercyjną; animacje Mixamo są dopuszczone w grach, ale nie jako osobne pliki do rozpowszechniania, dlatego trafiają do repo tylko w postaci wypieczonej.
- Wpływ na: `docs/ASSETY.md`, `docs/STYL-BUDOWLI.md`, `tools/blender/`, `game/models/`, `tools/checks/check_models.py`.
- Historia: 2026-11-27 utworzona; 2026-11-28 poluzowana decyzją właściciela („Poluzować regułę, może oglądać”): analiza grafiki oryginału dozwolona, kopiowanie nadal nie

### R-018 [OPRAWA] Styl budowli miasta
- Status: obowiązuje
- Źródło: decyzje właściciela 2026-11-27 i 2026-11-28 (rundy uwag do domów: szczegół, styl Ghibli, łukowe dachy, historie domów; „Zapisujemy ten wypracowany styl jako regułę pod ogólny klimat budowli w mieście”)
- Treść: Każda budowla miasta jest modelowana w jednym stylu, sprawdzalnym w kodzie i na zrzutach:
  1. Realizm stylizowany: elementy budowane jak w rzeczywistości (cegła po cegle, dachówka po dachówce, drewno ułożone fizycznie), materiały greckie (cegła suszona, kamień, tynk wapienny, terakota, drewno).
  1a. Kolor dachu według funkcji budynku (`docs/STYL-BUDOWLI.md`): domy terakota, budynki publiczne łupkowy błękit, świątynie złoto, warsztaty brąz, magazyny i handel zielona patyna, gospodarstwa strzecha, wojsko szary kamień; ściany domów elity i budynków publicznych z niebiesko-szarego kamienia; place i sanktuaria z barwnymi posadzkami.
  2. Ciepłe światło i paleta: paleta `building.gdshader` (34 kolory w 64 miejscach, nasycona, popołudniowa), miękkie przejście światła w cień, chłodny niebieskawy cień, plamy koloru jak od pędzla.
  3. Dachy łukowe i strome: dachy dwuspadowe o 1,4 raza wyższe od rzutu (`ROOF_STEEP`), połać ugięta o 7,5% swojej długości, kalenica ugięta w środku; przybudówki z dachem jednospadowym od wyższej ściany.
  4. Ręczna nieregularność: każdy model wygięty jednym gładkim polem (`Builder._wonk`: przechył, pęcznienie ścian, falujący dach), razem z rekwizytami.
  5. Przerysowana greckość: akroteria, antefiksy, meandry, kominy z terakoty, wieńce nad drzwiami, malowane naczynia, kolumny z entazą; o rozmiar większe niż w archeologii.
  5a. Gęstość ozdób według zamożności: dzielnice ludu proste, centrum i dzielnice elity gęste (kolumnady, posągi, fontanny, sadzawki, ogrody).
  6. Życie przy domu: zieleń na wolnym gruncie, bluszcz, kwiaty w skrzynkach i donicach, pranie, dobra, których dom potrzebuje, widoczne według zapasu.
  7. Bez dziur i przenikania: rekwizyty nie wchodzą w bryły, dachy nie wchodzą w ściany innych części, szczyty domknięte pod łukiem, końce dachówek zamknięte zaprawą, nic nie wisi w powietrzu bez podparcia (bryła stoi na ziemi lub na innej bryle, rekwizyt dotyka czegoś, co stoi); eksport przerywa się przy kolizji i przy braku podparcia (`check_props`, dowód w `tools/blender/test_checks.py`).
  8. Różnorodność: dom ma historię rodziny (2-3 na typ, `docs/ASSETY.md`), trwałą przez awanse; w mieście obrót i lekka różnica skali kolejnych domów nadają dynamikę.
  9. Stany budynku i kolejność budowy (przewodnik rozdz. 13): budowa w kolejności z placu budowy (cokół, mury warstwami, więźba, dachówki rzędami, stolarka, na końcu wykończenie i dobytek), wiek, trzy stopnie uszkodzenia i trzy fazy pożaru w shaderze budynku; schronienia najniższego poziomu mniejsze od działki i różnych kształtów.
  10. Zawalenie: każdy budynek ma wypieczony upadek i ruinę (ostatnia klatka), według materiałów (R-019): elementy w całości, mur od dołu, opadanie luźne bez rozprysku i bez skoków, pył w kolorze materiału; kontrola liczbami przy eksporcie (`BO_RUIN_DEBUG=1`).
  11. Towar widoczny z góry (przewodnik rozdz. 14): w budynku magazynowym każda grupa towaru leży na swoim polu, widoczna z góry, a stan zapełnienia pola (ładunki) czyta się jednym spojrzeniem; stała kolejność towarów na polach.
- Uzasadnienie: spójny klimat miasta przy wielu budowlach robionych przez różne sesje i agentów; punkty 3, 4 i 7 mają kontrolę w kodzie.
- Przewodnik: `docs/STYL-BUDOWLI.md` (liczby, kroki budowy, znane błędy, historie każdej kategorii budynków).
- Wpływ na: `tools/blender/bo_asset.py`, `bo_detail.py`, `bo_story.py`, `models.py`, `game/shaders/building.gdshader`, `game/scenes/boot.gd`, `docs/ASSETY.md`, `docs/08-OPRAWA.md`.
- Historia: 2026-11-28 utworzona; 2026-11-28 punkt 7 z kontrolą podparcia (`check_props`), przewodnik; 2026-11-28 punkty 9 i 10 (stany, kolejność budowy, zawalenie, pył); 2026-11-28 punkt 11 (towar widoczny z góry, spichlerz)

### R-019 [OPRAWA] Materiały: wymiary, gęstość, ciężar, kształt i fizyka
- Status: obowiązuje
- Źródło: decyzje właściciela 2026-11-28 („płytki cieńsze, drewno grubsze, cegły grube”; „dodaj do materiałów ciężar i kolizję podczas zawalania”; „te zasady fizyki, wymiarów, gęstości, wagi i kształty będą dotyczyć wszystkich materiałów z gry … niech będzie to globalną zasadą przy budowie wszystkich budynków”)
- Treść: Każdy materiał gry (każdy kolor palety budynków) ma wpis w jednej tabeli `tools/blender/bo_materials.py`: klasę zachowania, grubość w metrach, gęstość w kg/m³, czy jest powłoką, kształt elementu. Każdy budynek jest budowany według tej tabeli (deski, cegły i płyty do grubości materiału, dachówki z tabeli) i zawala się według niej (elementy w całości, powłoki z podłożem, płaty tkanin i strzechy, masa, opór powietrza, zderzenia, bez skaczących kawałków). Nowy materiał bez wpisu zatrzymuje kontrolę.
- Uzasadnienie: jeden klimat i jedna fizyka dla wszystkich budowli przy pracy wielu sesji; liczby sprawdzalne w kodzie.
- Przewodnik: `docs/STYL-BUDOWLI.md` rozdz. 12 (tabele, zasady kształtu).
- Kontrola: `tools/checks/check_models.py` (wpis dla każdego koloru palety), `BO_RUIN_DEBUG=1` przy eksporcie (wysokość stosu, największy skok, kawałki w ruchu).
- Wpływ na: `tools/blender/bo_materials.py`, `bo_asset.py`, `bo_collapse.py`, `bo_detail.py`, `docs/STYL-BUDOWLI.md`, `docs/ASSETY.md`.
- Historia: 2026-11-28 utworzona

### R-020 [OPRAWA] Animacja pracy w pętli
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-11-28 („Dźwigowi dodaj drewniany mechanizm, kołowrót i niech wykonuje pracę w animacji w pętli przenosząc worki. Animacja w pętli będzie nową regułą w budowaniu dla aplikowalnych budynków”)
- Treść: Każdy budynek z pracą widoczną z zewnątrz ma animację tej pracy w pętli (6-12 s), odtwarzaną, gdy budynek ma pracowników, od własnego miejsca pętli; ruch płynny i z sensem pracy, mechanizm działa widocznie (koła, liny, ramiona); bez pracowników części stoją.
- Uzasadnienie: miasto ma wyglądać na żywe, a gracz widzi z daleka, który budynek pracuje (oryginał pokazuje pracę nakładkami z animacją, S-008).
- Przewodnik: `docs/STYL-BUDOWLI.md` rozdz. 15 (zakres, mechanizm, kontrola).
- Kontrola: `tools/checks/check_models.py` (plik pętli), `game/tests/test_ui.gd` (materiał z pętlą).
- Wpływ na: `tools/blender/bo_loop.py`, `bo_asset.py` (`loop`, `loop_anim`), `models.py`, `game/shaders/building.gdshader`, `game/scenes/boot.gd`.
- Historia: 2026-11-28 utworzona

### R-021 [ROZGRYWKA] Gaje i złoża bogów wewnątrz sanktuarium
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-12-05 („Bramy Hadesa – wewnątrz sanktuarium znajdują się skały ze srebrem […] Kuźnia Hefajstosa – w obrębie świątyni umieszczone są 4 złoża rudy miedzi […] Gaj Ateny – na terenie świątyni rośnie mały gaj drzew oliwnych […] Gaj Dionizosa – wewnątrz kompleksu znajdują się 4 krzewy winorośli […] Sad Hery – przed frontem w obrębie sanktuarium wyrastają 2 kępy drzew pomarańczowych”); wzorzec S-008 (`sanctuaries/*.txt`, `esanctuary.cpp`: pola specjalne w planie sanktuarium).
- Treść: Winorośl Dionizosa, oliwki Ateny, pomarańcze Hery, srebro Hadesa i miedź Hefajstosa leżą na polach specjalnych wewnątrz działki sanktuarium, na jej brzegu. W budowie pola należą do sanktuarium; po ukończeniu wychodzą z niego: pole złoża zostaje gołą skałą rudy, na polu gaju rośnie roślina, budynek należący do sanktuarium (`parent`), zbierana przez chatę zbieraczy jak każda inna. Rozbiórka rośliny burzy całe sanktuarium; rozbiórka sanktuarium zabiera jego rośliny, złoże zostaje. Łąka Demeter zostaje wokół sanktuarium.
- Uzasadnienie: zgodność z grą referencyjną (R-001); dar boga jest częścią jego świątyni.
- Kontrola: `core/tests/test_blessings.cpp` („The groves and the ore lie inside the sanctuary”, „A turned sanctuary turns its special tiles”).
- Wpływ na: `data/gods_rules.json` `sanctuary_special_tiles`, `core/src/blessings.cpp`, `core/src/city.cpp` (rozbiórka), `tools/blender/bo_sanctuary.py` (`SPECIAL`, posadzka bez tych pól), `docs/STYL-BUDOWLI.md` rozdz. 78.
- Historia: 2026-12-05 utworzona

### R-022 [OPRAWA] Murek nie kończy się ostro
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-12-06 („Z tego suchości reguła do gry: niech żaden murek nie kończy się ostro, tylko pięknym zdobieniem”, odczytane jako „zrób z tego regułę”, przy bramie świętej oliwki Ateny).
- Treść: Każdy wolnostojący murek (ogrodzenie, mur z wotami, mur źródła, parapet, murek zagrody) kończy każdy wolny koniec zdobieniem: filarem z cokołem, gzymsem i rozetą, zwieńczonym palmetą, szyszką albo urną; przy przejściu filary niosą belkę bramy albo stoją po obu stronach z własnym zwieńczeniem. Koniec murka schodzący do ściany budynku, do wieży albo do drugiego murka (narożnik) nie jest wolny. Mury obronne z wieżami i blankami (rozdz. 69) mają własne zakończenia.
- Uzasadnienie: ostro ucięty koniec ciosów wygląda na niedokończony; zakończenie zdobieniem to wzór greckich ogrodzeń, bram i ant.
- Przewodnik: `docs/STYL-BUDOWLI.md` rozdz. 3 pkt 13c; funkcja `bo_detail.wall_end` (filar ze zwieńczeniem `palmette`, `pine`, `urn` albo bez, gdy niesie belkę), `bo_detail.palmette_plate`; w sanktuariach `bo_sanctuary._wall_ends`.
- Kontrola: przegląd oczami (lista z rozdz. 3), modele sprzed reguły w `docs/BACKLOG.md`.
- Wpływ na: `tools/blender/bo_detail.py`, `bo_sanctuary.py`, modele z murkami (`bo_corral.py`, `bo_podium.py` i inne z listy w BACKLOG).
- Historia: 2026-12-06 utworzona

### R-023 [OPRAWA] Sanktuarium wyróżnia się na tle miasta
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-12-10 („Robimy przegląd sanktuariów. Zdecydowanie mają się wyróżniać na tle miasta”; wybór trzech środków: wysokość, kolor dachów, mur i brama; próba na Hermesie przyjęta: „Tak”).
- Treść: (1) Kalenica świątyni sanktuarium leży co najmniej 10,5 m nad gruntem, ok. 1,4 raza dom poziomu 7 (7,4 m): w sanktuariach na płaskiej działce świątynia na krepidomie z czterech stopni po 0,4 m, ściany 7,4 m (`LOFTY`); w sanktuariach tarasowych wysokość daje taras. Posąg boga przy wejściu stoi na filarze (cokół 4,6 m, Hermes 5,2 m) i sięga ponad dachy domów. (2) W sanktuarium nie ma terakoty, dachówki domów: świątynia złota, portyki, kuźnia, brama w dachówce boga; mur ma pas w kolorze boga (`STYLE`). (3) Działkę otacza mur temenosu 2,0 m (ciosy, pas w kolorze boga, marmurowy gzyms, biały meander na licach od kamery) z bramą (propylonem) od frontu: dwa filary, dwie kolumny doryckie, belka, dach dwuspadowy w dachówce boga; filary kończą mur (R-022).
- Uzasadnienie: zestawienie 15 sanktuariów w dwóch pierścieniach domów poziomu 5-7 z kamery gry: świątynie miały 4-6 m, portyki tę samą terakotę co domy, obrys zasłaniały domy; wyróżniała się tylko cytadela.
- Przewodnik: `docs/STYL-BUDOWLI.md` rozdz. 78 pkt 25; `bo_sanctuary.LOFTY`, `STYLE`, `temenos`, `_propylon`.
- Kontrola: przegląd oczami wśród domów (zestawienie z kamery gry), wysokość z pomiaru modelu.
- Wpływ na: `tools/blender/bo_sanctuary.py`, `models.py`, modele 14 sanktuariów greckich; Cytadela Posejdona bez zmian (pierścienie wody i kopuła już ją wyróżniają).
- Historia: 2026-12-10 utworzona

### R-024 [ROZGRYWKA] Kaplica tylko dla boga z sanktuarium w mieście
- Status: obowiązuje
- Źródło: decyzja właściciela 2026-12-10 („Pytanie 28: kaplice można wybrać i postawić tylko dla bogów z posiadanych świątyń”), odpowiedź na pytanie 28; instrukcja P:28 („Shrine” dla konkretnego boga).
- Treść: Każdą z trzech kaplic Atlantydy (mała, kaplica, wielka) gracz stawia dla jednego boga, wybranego spośród bogów, których sanktuarium stoi w mieście. Bez sanktuarium kaplicy postawić nie można. Bóg zostaje zapisany w budynku na stałe. Sanktuarium w budowie już się liczy; utrata sanktuarium po postawieniu kaplicy jej nie usuwa (właściciel 2026-12-10: „Tak, jest w porządku”).
- Uzasadnienie: zgodność z grą referencyjną (R-001), kaplica czci boga, którego miasto już ma.
- Kontrola: `core/tests/test_atlantis.cpp` („shrines: only for a god whose sanctuary the city has”), `game/tests/test_ui.gd` (przycisk boga).
- Wpływ na: `data/buildings.json` (`for_god`), komenda `PlaceBuilding` (`god`, zapis v53), `core/src/sanctuary.cpp` `shrine_gods`, `core/src/simulation_world.cpp` `apply_place`, `Building.monument` (bóg kaplicy), gdext `get_shrine_gods`, `is_for_god`, `game/scenes/ui/build_ui.gd` (przycisk boga), posąg boga na kaplicy (`bo_shrine.statue_model`, 42 modele `shrine_<rozmiar>_statue_<bóg>`, `boot.gd` `_put_statue`, gdext `dedication`), `docs/STYL-BUDOWLI.md` rozdz. 79.
- Historia: 2026-12-10 utworzona

### R-025 [OPRAWA] Postać: najpierw całe ciało, potem ubranie
- Status: obowiązuje
- Źródło: decyzje właściciela 2026-12-11 („Tak przejść na Quaternius”; „Najpierw dodaj całą postać, a później daj jej ubranie aby uniknąć przerw w modelu”; „oddzielny styl modelowania z przewodnikiem wypracowany dla reszty modeli”).
- Treść: Ludzie spacerujący mają ciało Quaternius UBC (S-016, CC0) w całości, skórowane na dwie kości; ubranie, włosy, obuwie i rekwizyty to nasze warstwy nad skórą, bez wycinania ciała. Ruch z klipów Mixamo (S-015) wypiekany do pętli (R-017). Szczegóły, spis postaci i lista odbioru: `docs/STYL-POSTACI.md`.
- Uzasadnienie: sztywne części dawały szczeliny na stawach, wycinanie ciała pod ubraniem przerwy w modelu (STYL-POSTACI rozdz. 8).
- Kontrola: lista odbioru STYL-POSTACI rozdz. 9; `test_ui.gd` (wierzchołki na dwóch kościach); przeglądarka postaci (`tools/people`), widok „Kości”.
- Wpływ na: `tools/blender/bo_people.py`, `game/shaders/building.gdshader` (druga kość w UV2.y), `boot.gd` `PEOPLE_WALKERS`, `tools/people/`.
- Historia: 2026-12-11 utworzona
