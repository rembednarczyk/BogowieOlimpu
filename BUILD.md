# Budowanie i testy

Wymagania: CMake ≥ 3.22, Ninja, GCC 13 lub Clang, Python 3, Godot 4.7.2, Blender 4.5 LTS (potok assetów),
Mesa lavapipe + Xvfb (zrzuty w kontenerze). W chmurze instaluje je skrypt startowy środowiska (`docs/SILNIK.md`).

## Rdzeń symulacji (C++, bez Godota)

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
```

```bash
cmake --build build && ctest --test-dir build -j 4 --output-on-failure
```

```bash
python3 tools/checks/check_core.py .
```

## Rozszerzenie Godota i projekt gry

```bash
git submodule update --init third_party/godot-cpp
```

```bash
cmake -S . -B build-gd -G Ninja -DCMAKE_BUILD_TYPE=Debug -DBO_BUILD_GDEXT=ON -DBO_BUILD_TESTS=OFF && cmake --build build-gd
```

```bash
python3 tools/sync_game_data.py . && godot --headless --path game --import  # dane, przygody i katalogi tekstów (game/i18n)
```

```bash
godot --headless --path game --script res://tests/test_simulation.gd
godot --headless --path game --script res://tests/test_ui.gd
godot --headless --path game --script res://tests/test_shaders.gd
godot --headless --path game --script res://tests/test_layout.gd
```

Demo i bramka całej rozgrywki: `python3 tools/make_demo.py` generuje `scenarios/demo.json` i `scenarios/demo_build.json`; test "demo gate" w `core/tests/test_demo.cpp` musi wygrać demo przed 7. rokiem i pokazać każdą mechanikę z listy `kMechanics` (bieg do 10 lat; mapa 120×100: miasto w rzędach 0-59, za cieśniną w rzędach 60-99 pusta łąka na zrzuty pokazowe modeli, `screenshot.gd` `SHOWCASES`; dzielnica wschodnia od dnia 960). `BO_DEMO_HILL=1` liczy co tik spacerujących na drogach wzgórza (x 82 i 90, wiersze 4-10; od 2026-11-29 blokady w wierszu 10, bramka sprawdza raz dziennie zero spacerujących w wierszach 4-9): tiki na wzgórzu, wszystkie tiki spacerów tego rodzaju i liczbę różnych spacerujących, narastająco co rok. Demo bogów (przygoda z kolonią, DECYZJE 2026-11-27): `python3 tools/make_demo_gods.py`, test "demo gate: gods" (`core/tests/test_demo_gods.cpp`, oba epizody i zwycięstwo, `BO_DEMO_LOG=1` raport co pół roku, `BO_DEMO_HOUSE`, `BO_DEMO_INV`, `BO_DEMO_SAVE_AT`). Demo Atlantydy: `python3 tools/make_demo_atlantis.py`, test "demo gate: Atlantis" (`core/tests/test_demo_atlantis.cpp`, wygrana przed 8. rokiem, potem gospodarka dodatku, do 10 lat, `BO_DEMO_LOG=1` raport co pół roku). Demo wojska Atlantydy: `python3 tools/make_demo_atlantis_army.py`, test "demo gate: Atlantean army" (`core/tests/test_demo_atlantis_army.cpp`, do 4 lat, `BO_DEMO_LOG=1`). Demo bogów Atlantydy: `python3 tools/make_demo_atlantis_gods.py`, test "demo gate: Atlantean gods" (`core/tests/test_demo_atlantis_gods.cpp`, do 8 lat). Demo elity Atlantydy: `python3 tools/make_demo_atlantis_elite.py`, test "demo gate: Atlantean elite" (`core/tests/test_demo_atlantis_elite.cpp`, do 10 lat). Demo herosów: `python3 tools/make_demo_heroes.py`, test "demo gate: heroes" (`core/tests/test_demo_heroes.cpp`, do 10 lat; `BO_DEMO_LOG=1` drukuje braki wymagań obu herosów). Demo cudów Atlantydy (każdy pomnik dodatku, ósmy przycisk demo): `python3 tools/make_demo_atlantis_wonders.py`, test "demo gate: Atlantean wonders" (`core/tests/test_demo_atlantis_wonders.cpp`, do 12 lat, `BO_DEMO_LOG=1` drukuje braki materiałów każdego pomnika i zapasy magazynów); `test_ui.gd` sprawdza, że każdy typ budynku z modelem stawia autopilot któregoś dema. Zrzut fontann (pracujące, suche, z daleka): `screenshot.gd ... build_view=14`. Zrzut magazynów (4 stany zapełnienia, 3 historie, z daleka): `screenshot.gd ... build_view=15`. Zrzut blokad drogi z demo: `screenshot.gd ... build_view=16`. Zrzut agor i stoisk: `screenshot.gd ... build_view=17`. Ich ruiny i ruiny blokad: `screenshot.gd ... build_view=17 ruins=1`. Przegląd wszystkich modeli wszystkimi kontrolami eksportu bez zatrzymywania na pierwszym naruszeniu (wiersze `FAIL`, ruiny pominięte, bo nie są powtarzalne, B-031): `BO_KEEP_GOING=1 BO_SKIP_RUINS=1 blender -b --factory-startup --python tools/blender/models.py -- <katalog>`; porównanie plików z `game/models` pokazuje modele nieaktualne wobec kodu. Audyt kolizji, powłok bez podparcia i materiałów poza miejscem, bez eksportu: `BO_AUDIT=1 blender -b --factory-startup --python tools/blender/models.py -- <katalog>` (wiersze `AUDIT`, `COATS`, `DOMAIN`; `BO_AUDIT=2` z położeniem elementów). Spis materiałów budynków po zmianie modelu: `python3 tools/checks/check_models.py . --write-materials`. Zrzut gospodarstw (3 uprawy w fazach 0-5, połowa obsady, bez obsady): `screenshot.gd ... build_view=18`. Zrzut pętli żurawia studziennego (6 chwil: wylewanie, obrót, spoczynek, zanurzenie, powrót) i ruin gospodarstw: `screenshot.gd ... build_view=19`; przybliżenie na jedno gospodarstwo: `zoom=1.6 at=3.6,48.6` (`at=` we współrzędnych widoku, przed przesunięciem na drugi brzeg). Zrzut biur utrzymania (3 historie w pracy, z daleka, ruiny): `screenshot.gd ... build_view=20`. Zrzut strażnic (3 historie z proporcem w pętli, z daleka, ruiny): `screenshot.gd ... build_view=21`. Zrzut lecznic (3 historie z kotłem w pętli i źródłem, z daleka, ruiny): `screenshot.gd ... build_view=22`. Zrzut chat myśliwych (3 historie z tasakiem w pętli, z daleka, ruiny): `screenshot.gd ... build_view=23`. Zrzut chat łowieckich dodatku (jelenie, wózki z dziczyzną i wieprzowiną): `screenshot.gd ... build_view=24`. Zrzut łowisk (3 historie: łódź na pochylni w etapie 1 i 3 z drewnem obok, przy pomoście z rybami): `screenshot.gd ... build_view=25`; łowisko w mieście: `screenshot.gd ... zoom=2.8 at=19.5,49.5`; zrzut nabrzeży jeżowców (3 historie z 1, 3 i 5 koszami, z daleka, ruiny): `screenshot.gd ... build_view=26`; zrzut chat sadowników i drzew pomarańczowych (3 historie z 1, 3 i 5 skrzyniami, z daleka, ruiny; drzewa w fazach 0-5): `screenshot.gd ... build_view=27`; zrzut chat ogrodników, drzew oliwnych i winorośli: `screenshot.gd ... build_view=28`; zrzut tłoczni oliwy (3 historie, oliwki i oliwa, z daleka, ruiny): `screenshot.gd ... build_view=29`; zrzut winiarni (3 historie, winogrona i wino, z daleka, ruiny): `screenshot.gd ... build_view=30`; zrzut kamieniarni (3 historie z blokiem 8, 6 i 4 płyt i 1, 3 i 4 ładunkami marmuru, z daleka, ruiny): `screenshot.gd ... build_view=34`; zrzut tartaków (3 historie z 1, 2 i 3 kursami kłód i 1, 3 i 4 ładunkami tarcicy, z daleka, ruiny): `screenshot.gd ... build_view=35`; zrzut odlewni (3 historie z 1, 2 i 3 koszami rudy i 1, 3 i 4 ładunkami brązu, z daleka, ruiny): `screenshot.gd ... build_view=36`; zrzut mennic (3 historie z 50, 200 i 300 jednostkami srebra, z daleka, ruiny): `screenshot.gd ... build_view=37`; zrzut pracowni rzeźbiarskich (3 historie z 1, 3 i 4 ładunkami brązu i 0, 1 i 2 posągami, z daleka, ruiny): `screenshot.gd ... build_view=38`; zrzut zbrojowni (3 historie z 1, 2 i 3 ładunkami brązu i 1, 2 i 4 zbrojami, z daleka, ruiny): `screenshot.gd ... build_view=39`; zrzut obserwatoriów (3 historie w trzech chwilach obrotu sfery armilarnej, z daleka, ruiny): `screenshot.gd ... build_view=40`; zrzut gildii rzemieślników (3 historie w trzech chwilach podnoszenia bębna, z daleka, ruiny): `screenshot.gd ... build_view=41`; zrzut warsztatów czarnego marmuru (3 historie z blokiem 8, 6 i 4 płyt i 1, 3 i 4 ładunkami, z daleka, ruiny): `screenshot.gd ... build_view=42`; zrzut rafinerii orichalku (3 historie z 1, 2 i 3 kursami rudy i 1, 3 i 4 ładunkami orichalku, z daleka, ruiny): `screenshot.gd ... build_view=43`; zrzut stadnin (3 historie z 1, 3 i 4 workami, wybiegi na wschodzie, południu i zachodzie z 1, 4 i 6 końmi, z daleka, ruina): `screenshot.gd ... build_view=44`; zrzut wytwórni rydwanów (3 historie z 1, 2 i 3 sztukami drewna i koni i 1, 3 i 4 rydwanami, z daleka, ruina): `screenshot.gd ... build_view=45`; zrzut kolegiów (3 historie w trzech chwilach obrotu cyrkla, z daleka, ruiny): `screenshot.gd ... build_view=54`; zrzut podiów (3 historie w trzech chwilach zegara wypływowego, z daleka, ruiny): `screenshot.gd ... build_view=55`; zrzut gimnazjonów (3 historie w trzech chwilach wahnięcia worka, z daleka, ruiny): `screenshot.gd ... build_view=56`; zrzut szkół dramatu (3 historie w trzech chwilach obrotu periaktów, z daleka, ruiny): `screenshot.gd ... build_view=57`; zrzut teatrów (3 historie w trzech chwilach obrotu periaktów, z daleka, ruiny): `screenshot.gd ... build_view=58`; zrzut stadionów (3 historie z hysplexem zamkniętym, w spadku i opuszczonym, z daleka, ruiny): `screenshot.gd ... build_view=59`; zrzut bibliotek (3 historie w trzech chwilach przewijania zwoju, z daleka, ruiny): `screenshot.gd ... build_view=60`; zrzut uniwersytetów (3 historie w trzech chwilach obiegu planet w modelu nieba, z daleka, ruiny): `screenshot.gd ... build_view=61`; zrzut laboratoriów (3 historie w trzech chwilach obrotu koła wodnego, kół zębatych i kuli Herona, z daleka, ruiny): `screenshot.gd ... build_view=62`; zrzut warsztatów wynalazców (3 historie w trzech chwilach pętli koła wiatrowego, skrzydeł i gołębia, z daleka, ruiny): `screenshot.gd ... build_view=63`; zrzut muzeów (2 historie w dwóch chwilach obrotu tarczy z kołami zębatymi, z daleka, ruiny): `screenshot.gd ... build_view=64`; zrzut hipodromu (pętla 8 stadionów z kładką, kawałki i obroty jak w grze, obok ta sama pętla z daleka): `screenshot.gd ... build_view=65`; zrzut domów elity (pusta działka i 4 poziomy z kompletem dóbr, z daleka, ruiny): `screenshot.gd ... build_view=66`; zrzut łaźni (3 historie z płynącą wodą, z daleka): `screenshot.gd ... build_view=67`; zrzut murów, wież i bramy (obwód murów z bramą, wieżami i podwójnym murem, kawałki i obroty jak w grze; trzy wieże i brama Atlantydy z widokami z daleka): `screenshot.gd ... build_view=68`; zrzut ozdób greckich (rząd na budynek: kolumna, park, ławka, ogród kwiatowy, altana, labirynt, staw; trzy historie i widok z daleka): `screenshot.gd ... build_view=69`; zrzut bulwaru, alei i pomników pamiątkowych (pola obrócone do drogi jak w grze, trzy historie pomnika i widoki z daleka): `screenshot.gd ... build_view=70`; zrzut dziewięciu historii pomnika pamiątkowego z widokami z daleka: `screenshot.gd ... build_view=72`; zrzut kolumn połączonych łukami (kolumnada w trzech porządkach, rząd północ-południe, widok z daleka): `screenshot.gd ... build_view=73`; zrzut domów herosa (sala czekająca i osiem sal herosów, widoki z daleka): `screenshot.gd ... build_view=74`; zrzut Gaju Dionizosa w fazach budowy (fundament, 45 %, 75 %, prawie gotowe, gotowe, z daleka): `screenshot.gd ... build_view=75`; Schronienia Hermesa tak samo: `build_view=76`; sanktuarium Afrodyty: `build_view=77`; sanktuarium Aresa: `build_view=78`; Hefajstosa: `build_view=79`; Artemidy: `build_view=80`; Apollina: `build_view=81`; Ateny: `build_view=82`; Atlasa: `build_view=83`; Demeter: `build_view=84`; Hery: `build_view=85`; Hadesa: `build_view=86`; Posejdona: `build_view=87`; Zeusa: `build_view=88`; Cytadeli Posejdona: `build_view=89`; zrzut ozdób atlantydzkich (rząd na budynek: poidełko, dwa obeliski, park wodny, ogród z muszli, zegar słoneczny, rzeźba delfinów, planetarium, źródło, ogród topiarny, krąg kamienny; trzy historie i widok z daleka): `screenshot.gd ... build_view=71`; zrzut stoczni trier (3 historie ze stępką, wręgami i poszyciem; gotowa triera, po wodowaniu, z daleka, ruina): `screenshot.gd ... build_view=46`; zrzut zgrzeblarni i owiec (3 historie z belami, z daleka, ruiny; owce w 3 stanach runa): `screenshot.gd ... build_view=31`; zrzut mleczarni i kóz (3 historie z parami serów, z daleka, ruiny; kozy wydojona i z pełnym wymieniem): `screenshot.gd ... build_view=32`; zrzut zagród bydła i bydła (3 historie z 1, 3 i 5 udźcami, z daleka, ruiny; bydło w 3 maściach i byk): `screenshot.gd ... build_view=33` (po zmianie w `gdext/` przebuduj `cmake --build build-gd`). Zrzut warstw pomników: `screenshot.gd ... build_view=6 demo=atlantis_army`. Modele budynków (`game/models/*.glb` w Git LFS: po klonowaniu `git lfs install && git lfs pull`): `blender -b --factory-startup --python tools/blender/models.py` (wynik powtarzalny poza ruinami, B-031; `game/models/*.glb` i `provenance.json`), kontrola `python3 tools/checks/check_models.py .` i dopasowanie widoku z daleka `python3 tools/checks/check_lod_fit.py .` (obie w CI) i dowód kontroli eksportu `blender -b --factory-startup --python tools/blender/test_checks.py`; przewodnik stylu: `docs/STYL-BUDOWLI.md`. Test układu (`test_layout.gd`): przyciski co najmniej 48 dp, na ekranie, bez nakładania i bez uciętych napisów w sześciu rozmiarach od 640x360 dp do 1920x1080. Zrzut w dp telefonu: `screenshot.gd ... --resolution 2772x1280 ... dpi=447` (Xiaomi 15T Pro). Zrzut widoku specjalnego: `screenshot.gd ... frames=400 speed=3000 view=water` (nazwy widoków w `boot.gd` `OVERLAY_VIEWS`). Raport roczny przy strojeniu:

```bash
BO_DEMO_LOG=1 ./build/core/bo_core_tests -tc="demo gate*"
```

Podglądy przy strojeniu (zmienne środowiska): `BO_DEMO_LOG=2` (zrzut budynków i domów elity co rok), `BO_DEMO_MAP=1` (mapa na końcu), `BO_DEMO_APPEAL=x0,y0,x1,y1` (atrakcyjność pól), `BO_DEMO_ELITE=1` (domy elity co miesiąc), `BO_DEMO_VENUES=1` (stadiony, gimnazja, zawodnicy), `BO_DEMO_MONTHLY=rok`, `BO_DEMO_TRACE=typ`, `BO_DEMO_YEARS=n`, `BO_DEMO_INV=1` (najazdy i kompanie co 64 dni), `BO_DEMO_REJECT=1` (odrzucone komendy z dniem), `BO_DEMO_HOUSE=x,y` (budynek z kafla co miesiąc: ryzyka, nastrój, obchody). Lista `kMechanics` obejmuje też łańcuchy produkcji `kChains` (każdy dobra w magazynie) i najwyższe poziomy domów zwykłych i elity (`core/tests/demo_probes.h`).

## Katalog budynków (artefakt)

```bash
python3 tools/catalog/build_catalog.py . <katalog_wyjściowy>
```

Generator pakuje z `game/models` każdy budynek (z bliska, z daleka, ruina z upadkiem, pętla pracy) i składa strony z `tools/catalog/index.template.html`. Części katalogu są w `tools/catalog/parts.json`. Budynek raz przypisany zostaje w swojej części. Nowy budynek trafia do ostatniej części, a gdy nie mieści się w 240 MB i 500 plikach (limit wersji artefaktu to 256 MB i 511 plików), generator zakłada nową część. Każdą część `<wyjście>/partN/` publikujemy jako osobny artefakt: `index.html` z `models/` w paczkach do 64 MB i 255 plików pod ten sam adres. Adres nowej części wpisujemy do `parts.json`, generujemy ponownie i publikujemy jeszcze raz same strony `index.html` wszystkich części, żeby miały linki do siebie nawzajem. Próba bez zmiany rejestru: `BO_CATALOG_PARTS=<kopia parts.json> BO_CATALOG_MB=<mniejszy limit>`.

Postacie z generatora kart (`docs/STYL-POSTACI.md` rozdz. 12): eksport do `game/models` zapisuje `game/models/people.json` (rola → osoby z modelem, krokiem, cyklem i kartą), kontrola `python3 tools/checks/check_people.py .` (w CI: skrót kart i model każdej karty). Przeglądarka postaci (osobno od katalogu budynków, `docs/STYL-POSTACI.md` rozdz. 11): `python3 tools/people/build_viewer.py . <wyjście>/postacie.html <wyjście>`, publikacja pod adresem z `tools/people/README.md`. Postacie wymagają przy eksporcie `BO_MIXAMO` i `BO_QUATERNIUS` (paczki poza repo). Pomiar chwytu rekwizytów bez eksportu (`docs/STYL-POSTACI.md` rozdz. 6 pkt 8, ok. 20 s na 98 osób, zapadka na liczbach naruszeń): `BO_MIXAMO=... BO_QUATERNIUS=... blender -b --factory-startup --python tools/blender/grips.py -- [rola lub model ...]` (`BO_GRIPS_JSON=<plik>` zapisuje rekordy; `BO_GRIPS_SHOTS=<katalog>` pod `xvfb-run -a` renderuje po trzy zbliżenia na chwyt, `BO_GRIPS_DIST=<m>` odległość kamery). Dłoń przy rekwizycie ma zadanie w `bo_person.HANDS` (`tools/blender/bo_hands.py`: chwyt i palce według zadania, `docs/STYL-POSTACI.md` rozdz. 6 pkt 10); bez niego `grips.py` drukuje `GRIPS FAIL` i kończy błędem.

## Zrzut ekranu (renderer Mobile, Vulkan programowy)

```bash
xvfb-run -a -s "-screen 0 1280x720x24" godot --path game --rendering-driver vulkan --rendering-method mobile --resolution 1280x720 --script res://tests/screenshot.gd -- out=/tmp/shot.png frames=10
```

## Android (arm64-v8a, renderer Mobile na Vulkanie)

Wymagania (instaluje skrypt startowy środowiska): JDK 17, Android SDK w `/opt/tools/android-sdk` (platform-tools, build-tools 35.0.1, platforms android-35, NDK 28.2.13676358), szablony eksportu Godota 4.7.2 w `~/.local/share/godot/export_templates/4.7.2.stable`. Ścieżki SDK, JDK i klucza debug są w ustawieniach edytora Godota (`~/.config/godot/editor_settings-4.7.tres`, klucze `export/android/*`).

Biblioteka rdzenia i wiązania dla arm64 (wynik: `game/bin/libbo_gdext.android.so`, strony 16 KB):

```bash
cmake -S . -B build-android -G Ninja -DCMAKE_BUILD_TYPE=Release -DBO_BUILD_GDEXT=ON -DBO_BUILD_TESTS=OFF -DCMAKE_TOOLCHAIN_FILE=/opt/tools/android-sdk/ndk/28.2.13676358/build/cmake/android.toolchain.cmake -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DGODOTCPP_TARGET=template_debug && cmake --build build-android
```

APK debug (preset `Android` w `game/export_presets.cfg`, podpis kluczem debug edytora):

```bash
python3 tools/sync_game_data.py . && godot --headless --path game --export-debug "Android" ../build-android/bogowie-olimpu.apk
```

Instalacja na telefonie z włączonym debugowaniem USB:

```bash
adb install -r build-android/bogowie-olimpu.apk
```

Klucze wydania nie trafiają do repo: eksport wydania czyta je ze zmiennych `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `GODOT_ANDROID_KEYSTORE_RELEASE_USER`, `GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD`.

## Prototyp tłumu E4

Bramka liczb deterministycznych (wywołania rysowania i instancje; FPS pod llvmpipe to raport); `out=` zapisuje zrzut zbliżenia:

```bash
xvfb-run -a -s "-screen 0 1280x720x24" godot --path game --rendering-driver vulkan --rendering-method mobile --resolution 1280x720 --script res://tests/bench_check.gd
```

Na telefonie: Raport, przycisk „Test wydajności”; przyciski 800 / 3000 / 6000 postaci, Animacja, Zbliżenie.

## Złoty hash

`core/tests/test_golden.cpp`. Dwa scenariusze: sam kalendarz i finanse oraz miasto 32×32 (drogi, blokada, las, łąka, 4 budynki usługowe, agora ze stoiskiem, bulwar, cofnięta droga, spacerujący, 2 lata). Zmieniany wyłącznie ręcznie; commit, który go zmienia, nazywa regułę, która go zmieniła (`docs/PRAKTYKI.md`, rozdz. 3).
