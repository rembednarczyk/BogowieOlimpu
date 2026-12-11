# Przewodnik stylu postaci

Właściciel 2026-12-11: „Zrób oddzielną przeglądarkę dla modeli i oddzielny styl modelowania z przewodnikiem, wypracowany dla reszty modeli”. Przewodnik obejmuje ludzi chodzących po mieście (spacerujący z `data/walkers.json`). Budynki, ozdoby, łodzie i zwierzęta stoją w `docs/STYL-BUDOWLI.md`. Styl i sposób budowy wypracowaliśmy przy nosiwodzie (rozdz. 10). Reguła: R-025.

Czytamy rozdziały 1-3 i 8-9 przed każdą nową postacią, rozdz. 4 dla jej wiersza i rozdz. 5-7 dla jej ubrania, rekwizytu i ruchu. Odbiór postaci to przejście listy z rozdz. 9 punkt po punkcie, wynik w raporcie.

## 1. Zasady

1. **Najpierw całe ciało, potem ubranie** (właściciel 2026-12-11: „najpierw dodaj całą postać, a później daj jej ubranie, aby uniknąć przerw w modelu”). Ciało wchodzi do modelu w całości, bez wycinania części zakrytych ubraniem i bez malowania ubrania na skórze. Ubranie to osobne warstwy nad skórą.
2. **Ciało z pakietu, reszta nasza.** Ciało: Quaternius Universal Base Characters (S-016, CC0), mężczyzna `Superhero_Male_FullBody.gltf` albo kobieta `Superhero_Female_FullBody.gltf`, z folderu `BO_QUATERNIUS` poza repo. Ubranie, włosy, broda, obuwie i rekwizyty budujemy skryptem z naszych brył. Nazwy, stroje i rekwizyty nie pochodzą z gry referencyjnej (R-002).
3. **Ciało zgina się, nie składa.** Każdy wierzchołek idzie za dwiema kośćmi o największej wadze z pakietu (mieszanie liniowe macierzy w `building.gdshader`). Sztywne części na kościach dają szczeliny na stawach (rozdz. 8, błąd 1).
4. **Ruch z Mixamo, wypiekany** (S-015, R-017). Klip z folderu `BO_MIXAMO` poza repo, przeniesiony na szkielet UBC, wypieczony do pętli pracy (`_loop.bin`). Do repo trafia tylko zbudowany model i pętla.
5. **Mechanika bez zmian.** Model niczego nie zmienia w rozgrywce: trasa, prędkość i zasięg spacerującego zostają z `data/walkers.json`. Sekunda pętli wynika z przebytej drogi, więc stopy nie ślizgają się przy żadnej prędkości gry.
6. **Rola widoczna z kamery gry.** Postać ma ok. 30 px wysokości przy zwykłym przybliżeniu. Rolę niesie sylwetka: rekwizyt (dzban, kosz, włócznia), nakrycie głowy i kolor stroju. Detal twarzy nie niesie niczego.

## 2. Skala i układ

| Wielkość | Wartość | Źródło |
|---|---|---|
| Pole gry | 2 m (`A.M = 0.5`) | `tools/blender/bo_asset.py` |
| Wzrost mężczyzny | 1,64-1,80 m według karty (ciało UBC 1,81 m skalowane do wzrostu) | `bo_people_gen.person`, `bo_people.UBC_TOPS` |
| Wzrost kobiety | 1,54-1,68 m według karty (ciało UBC 1,767 m; staw głowy 5 cm niżej niż u mężczyzny) | `bo_person.HEAD_DZ` |
| Wiek 60+ | 3 cm niżej, plecy pochylone o 8° | `bo_people_gen.person` (`bend`) |
| Działka modelu | 2 × 2 pola, środek postaci w (1, 1) | `bo_people.MIDDLE`, `boot.gd WALKER_MIDDLE` |
| Kierunek | twarzą w +x (wschód); gra obraca jak łodzie (`boat_heading`) | `boot.gd _sync_walkers` |
| Podeszwy | na ziemi: ciało UBC podniesione o 10 mm (w pakiecie stopy 9,5 mm pod ziemią) | `_ubc_load` |
| Biodra | UBC 0,949 m, Mixamo 1,043 m: ruch bioder skalowany 0,91 | `_ubc_pose` |

## 3. Kroki budowy

Kod: karta osoby z generatora `tools/blender/bo_people_gen.py` (rozdz. 12), budowa z karty w `tools/blender/bo_person.py` (`build`), ciało, pętla i chwyty w `tools/blender/bo_people.py`; modele w `tools/blender/models.py` z budynkiem `"walker"` (działka 2 × 2, widok z daleka `_lod1`), po jednym na kartę.

1. **Ciało** (`_ubc_load`): wczytanie glTF z `BO_QUATERNIUS`, bez obiektu pomocniczego `Icosphere`, brwi i oczu; dziesiątkowanie do 25% trójkątów (z bliska) i 8% (z daleka); podniesienie o 10 mm.
2. **Wagi** (`_ubc_bone`, `skin`): wagi pakietu zsumowane po naszych kościach (palce do dłoni, obojczyk do klatki, `ball_leaf` do `ball`), dwie największe, druga zapisana, gdy ma co najmniej 2% (`SKIN_MIN`).
3. **Skóra** (`ubc_body`, `@makes("person")`): wszystkie trójkąty ciała, materiał `skin`, włosy krótkie malowane na głowie nad linią włosów (`hair`). Każdy narożnik ściany dostaje kości swojego wierzchołka (`_skin_faces`), więc wierzchołek rusza się tak samo w każdej ścianie.
4. **Ubranie** (`@makes("cloth", "hide")`), warstwami od skóry na zewnątrz (rozdz. 5): powłoki tułowia na tych samych kościach co skóra, spódnice i szaty jako rury otwarte u dołu, z wagami do bioder i ud, pas, obuwie.
5. **Włosy dłuższe, broda, nakrycie głowy**: bryły na kości `Head`, sztywne (głowa nie zgina się wewnątrz).
6. **Rekwizyt** (rozdz. 6): sztywny na kości, która go niesie (`Head`, `hand_l`, `hand_r`, `spine_03` dla tego, co na plecach).
7. **Ruch** (rozdz. 7): klip Mixamo, ewentualne trzymanie (`hold`), przeniesienie na UBC (`_ubc_pose`), pętla przez `b.loop_anim`, `b.stride`.
8. **Gra**: eksport do `game/models` zapisuje `people.json` (rola → lista osób z modelem, krokiem, cyklem i kartą). `boot.gd` czyta go raz (`load_people`), wybiera osobę po id spacerującego (`person_model`: `id mod liczba osób roli`) i bierze krok i cykl modelu (`walker_stride`, `walker_cycle`).
9. **Eksport i kontrole**: `BO_MIXAMO=<paczki> BO_QUATERNIUS=<pakiet> blender -b --factory-startup --python tools/blender/models.py -- game/models walker_<rola>_<k> ...` (wszystkie 98 w ok. 30 s; `BO_KEEP_GOING=1` nie zatrzymuje się na pierwszym błędzie), potem `check_models.py . --write-materials`, `check_lod_fit.py .`, `check_people.py .`, `test_ui.gd`, `test_shaders.gd`.
10. **Obejrzenie**: przeglądarka postaci (rozdz. 11) i zrzut w grze `screenshot.gd ... build_view=90` (wszystkie osoby z `people.json` w rzędach po 14, twarzą na wschód, w 8 fazach kroku).

## 4. Spis postaci

Ludzie z `data/walkers.json`. Wygląd i rekwizyt to nasz projekt z wiedzy ogólnej o strojach greckich (domena publiczna); spis przyjęty przez właściciela 2026-12-11 („Akceptuję spis”). Zmiana wiersza przy budowie postaci wymaga zgody właściciela. Klip to plik z paczek S-015 (`mx_action`, `mx_farm`, `mx_fem`, `mx_sword`). Przeglądarka postaci czyta tę tabelę (kolumny w tej kolejności). Wiersz opisuje rolę; konkretne osoby roli (płeć, wiek, kolory, wzrost) daje generator (rozdz. 12), więc role kobiece i mieszane mają osoby obu płci według szansy w `ROLES`. Od 2026-12-11 wszystkie 49 ról ma po 2 osoby.

| Spacerujący | Rola | Wygląd | Rekwizyt | Klip | Stan |
|---|---|---|---|---|---|
| `water_bearer` | Nosiwoda | młody mężczyzna, krótki chiton z pasem, sandały | hydria na głowie na zwiniętej szmatce | mx_action/walking, lewa ręka przy dzbanie | gotowa |
| `athlete` | Atleta | młody mężczyzna, przepaska na biodrach, nagi tors | strigil i aryballos przy pasie | mx_action/running | gotowa |
| `clerk` | Poborca | starszy mężczyzna z brodą, długi chiton, himation | woskowe tabliczki w lewej ręce | mx_action/walking | gotowa |
| `disgruntled_citizen` | Niezadowolony mieszkaniec | mężczyzna w szarej, łatanej exomis | – | mx_action/walking | gotowa |
| `healer` | Uzdrowiciel | mężczyzna z brodą, długi jasny chiton | laska i torba z ziołami | mx_action/walking | gotowa |
| `nobleman` | Arystokrata | mężczyzna z brodą, barwny himation z obszyciem | laska | mx_action/walking | gotowa |
| `outlaw` | Rabuś | ciemna exomis, filcowa czapka pilos, boso | pałka | mx_action/running | gotowa |
| `peddler` | Handlarka | kobieta, peplos, chusta na głowie | kosz na biodrze | mx_fem/walking | gotowa |
| `superintendent` | Nadzorca | krótki chiton, kapelusz petasos | pręt miarowy | mx_action/walking | gotowa |
| `watchman` | Strażnik | krótki chiton, skórzany pancerz | włócznia, pochodnia | mx_action/walking | gotowa |
| `arms_vendor` | Sprzedawca broni | krótki chiton, fartuch | tarcza i włócznie w ramionach | mx_farm/holding walk | gotowa |
| `artisan` | Rzemieślnik | krótki chiton, skórzany fartuch, pilos | skrzynka z narzędziami | mx_farm/holding walk | gotowa |
| `deliveryman` | Tragarz | exomis | amfora na ramieniu | mx_farm/holding walk | gotowa |
| `food_vendor` | Sprzedawca żywności | krótki chiton | kosz z chlebem | mx_farm/holding walk | gotowa |
| `fleece_vendor` | Sprzedawca runa | krótki chiton | bela wełny | mx_farm/holding walk | gotowa |
| `goatherd` | Kozopas | exomis z koziej skóry | kij pasterski | mx_action/walking | gotowa |
| `grower` | Ogrodnik | krótki chiton, słomkowy kapelusz | kosz z oliwkami | mx_farm/holding walk | gotowa |
| `horse_trainer` | Sprzedawca koni | krótki chiton, petasos | uzda | mx_action/walking | gotowa |
| `oil_vendor` | Sprzedawca oliwy | krótki chiton | amfora z oliwą | mx_farm/holding walk | gotowa |
| `shepherd` | Pasterz | wełniany himation, petasos | kij pasterski | mx_action/walking | gotowa |
| `wine_vendor` | Sprzedawca wina | krótki chiton | dzban wina | mx_farm/holding walk | gotowa |
| `priest` | Kapłan | długi biały chiton, wieniec | czara ofiarna | mx_action/walking | gotowa |
| `philosopher` | Filozof | himation bez chitonu, broda | zwój | mx_action/walking | gotowa |
| `actor` | Aktor | barwny długi chiton | maska w dłoni | mx_action/walking | gotowa |
| `competitor` | Zawodnik | przepaska na biodrach | dysk | mx_action/running | gotowa |
| `stonecutter` | Kamieniarz | exomis, fartuch | młot i dłuto | mx_action/walking | gotowa |
| `miner` | Górnik | przepaska, czapka | kilof na ramieniu | mx_action/walking | gotowa |
| `lumberjack` | Drwal | exomis | topór na ramieniu | mx_action/walking | gotowa |
| `hunter` | Myśliwy | krótki chiton, petasos, owijacze na łydkach | oszczep | mx_action/walking | gotowa |
| `fisherman` | Rybak | przepaska, pilos | sieć i kosz | mx_farm/holding walk | gotowa |
| `urchin_gatherer` | Zbieracz jeżowców | przepaska | kosz | mx_farm/holding walk | gotowa |
| `sentry` | Wartownik pałacu | lniany pancerz, hełm | włócznia i tarcza | mx_sword/sword and shield walk | gotowa |
| `scholar` | Uczony | himation, broda | zwoje pod pachą | mx_action/walking | gotowa |
| `astronomer` | Astronom | ciemny himation | mała sfera armilarna | mx_farm/holding walk | gotowa |
| `inventor` | Wynalazca | krótki chiton, fartuch | koło zębate | mx_farm/holding walk | gotowa |
| `curator` | Kustosz | długi chiton | tabliczka | mx_action/walking | gotowa |
| `rancher` | Hodowca bydła | exomis, petasos | kij | mx_action/walking | gotowa |
| `metallurgist` | Hutnik | skórzany fartuch | kosz rudy | mx_farm/holding walk | gotowa |
| `tender` | Sadownik | krótki chiton, słomkowy kapelusz | kosz pomarańczy | mx_farm/holding walk | gotowa |
| `hippodrome_handler` | Stajenny hipodromu | krótki chiton | uzda | mx_action/walking | gotowa |
| `hostler` | Stajenny | krótki chiton | uzda | mx_action/walking | gotowa |
| `chariot_vendor` | Sprzedawca rydwanów | krótki chiton | koło rydwanu | mx_farm/holding walk | gotowa |
| `plagued_citizen` | Chory mieszkaniec | szara szata, pochylony | – | mx_action/walking, głowa i ramiona opuszczone | gotowa |
| `immigrant` | Przybysz | podróżny himation, petasos | tobołek na kiju | mx_action/walking | gotowa |
| `emigrant` | Wychodźca | podróżny himation | tobołek na kiju | mx_action/walking | gotowa |
| `rabble` | Pospolite ruszenie | exomis | pałka i tarcza z wikliny | mx_sword/sword and shield walk | gotowa |
| `hoplite` | Hoplita | lniany pancerz, hełm z grzebieniem, nagolenniki | włócznia, okrągła tarcza | mx_sword/sword and shield walk | gotowa |
| `archer` | Łucznik | krótki chiton, czapka | łuk, kołczan na plecach | mx_action/walking | gotowa |
| `spearman` | Włócznik | lekki pancerz | włócznia, mała tarcza | mx_sword/sword and shield walk | gotowa |

Poza tym przewodnikiem (zwierzę lub pojazd w głównej roli): `horseman`, `charioteer`, `ox_cart`, `trade_caravan`, `trade_ship` (gotowy jako łódź), `wolf`. Jeździec i woźnica dostaną ciało z tego przewodnika, gdy powstaną modele koni.

## 5. Ubranie

Warstwy od skóry na zewnątrz. Odsunięcie mierzone wzdłuż normalnych skóry; kości warstwy to kości skóry pod nią.

| Część | Budowa | Odsunięcie | Kości | Materiał |
|---|---|---|---|---|
| Góra chitonu, peplosu | powłoka trójkątów tułowia (`pelvis`, `spine_01..03`) od 1,05 m w górę (dolny brzeg pod pasem) | 12 mm (`CHITON_GAP`) | jak skóra | `linen` (wełna: osobny materiał przy pierwszej postaci) |
| Spódnica chitonu krótkiego | rura otwarta u dołu, dwustronna (spód 3 mm głębiej), od pasa do 0,58 m; góra owalna pod pasem (0,165 × 0,128 m), niżej okrągła | promień 0,165-0,27 m | biodra i udo swojej strony: waga uda rośnie od 5 cm nad stawem biodra do kolana i na boki, do 90% przy brzegu | `linen` |
| Szata długa (kobiety, kapłani, starsi) | rura jak spódnica do kostek | jak spódnica, szersza u dołu o krok | jak spódnica; poniżej kolana waga łydki zamiast uda `[ZAŁOŻENIE]` do próby | `linen` |
| Himation | powłoka tułowia i jednego ramienia, brzeg ukośny przez pierś | 20 mm (nad chitonem) | jak skóra | barwna tkanina |
| Pas | owalny pierścień w talii (1,02-1,09 m, 0,186 × 0,148 m) | 17 mm nad górą chitonu | `pelvis`, sztywny, razem z górą spódnicy | `hide` |
| Pancerz lniany, skórzany | powłoka tułowia | 15 mm nad chitonem | jak skóra | `linen` lub `hide` |
| Nagolenniki, owijacze | powłoka łydki | 6 mm | `calf_*` | `bronze`, `hide` |
| Sandały | podeszwa pod stopą i palcami, rzemienie opcjonalnie | podeszwa 6 mm | `foot_*`, `ball_*` | `hide` |
| Nakrycie głowy | bryła na głowie (petasos, pilos, hełm, chusta, wieniec) | nad włosami | `Head`, sztywne | `hide`, `bronze`, `linen`, `leaves` |

Zasady:
1. Ubranie nie zastępuje skóry pod spodem (zasada 1). Szczelina między warstwą a skórą zamyka się sama, bo warstwa ma te same kości.
2. Spódnica i szata są otwarte u dołu. Zamknięte denko przecina nogi w kroku (rozdz. 8, błąd 3).
3. Brzeg tkaniny od strony skóry prowadzimy po trójkątach ciała, nie po malowaniu: po dziesiątkowaniu granica malowania jest poszarpana.
4. Kolory stroju z palety (`bo_asset.PALETTE`); nowy kolor to nowy materiał z wierszem w `bo_materials.py`, w palecie `building.gdshader` (`PALETTE[N]`) i w rozdz. 12 `STYL-BUDOWLI.md` (materiał według rzeczy, pkt 8a).
5. Budowa w kodzie (`bo_person.clothes`): powłoki (`Person.shell`) to trójkąty ciała odsunięte wzdłuż normalnych, na kościach skóry; rury (`Person.tube`) to pierścienie wokół bioder według profilu płci (`PROFILE`: kobiece biodra 3 cm szersze), z wagami do miednicy i uda swojej strony. Fartuch to wycinek rury z przodu, łaty to trzy ściany spódnicy w drugim kolorze, himation to powłoka ukośna (`z < 1,325 + 0,875·x`) i spódnica.
6. Włosy dłuższe: powłoka nad głową według fryzury, kok jako elipsoida, długie włosy jako bryła na `Head`; pod hełmem, czapką, chustą i pilosem bez powłoki włosów (`COVERS`). Broda to powłoka dolnej części twarzy.

## 6. Rekwizyty

1. Rekwizyt jest sztywny na jednej kości: na głowie `Head`, w ręce `hand_l` lub `hand_r`, na plecach `spine_03`, na ramieniu kość ramienia.
2. Rekwizyt niesiony w opuszczonej dłoni (kosz ogrodnika) budujemy wiszący pionowo tam, gdzie dłoń jest średnio w cyklu, i cofamy go do pozy spoczynkowej przez średnią macierz dłoni (`_mean_matrix`); wtedy wisi i kołysze się z dłonią.
3. Ręka trzymająca rekwizyt dostaje trzymanie (`hold`: kierunki ramienia, przedramienia i dłoni w układzie kości nadrzędnej, np. `JAR_HOLD` w układzie głowy), więc ręka idzie za tym, co trzyma.
4. Wymiary z rzeczy prawdziwej: hydria 0,4 m wysokości, brzusiec r = 0,155 m; włócznia hoplity ok. 2,25 m (1,0 m pod dłonią, 1,25 m nad nią); tarcza hoplity 0,9 m średnicy (`_disc` promień 0,45 m), tarcza lekka 0,6 m `[ZAŁOŻENIE]` z wiedzy ogólnej o hoplonie.
5. Rekwizyt ma pudełko (`b.prop`) i jest w `loop_allow` postaci; pętla nie wchodzi w cudze pudełka (`bo_loop.check`).
6. Chwyty (`bo_person.HOLDS`, kierunki w układzie `Spine2`; przypisanie rekwizytu do chwytu: `PROP_HOLD`): `shoulder_r` (dłoń przy prawym barku: amfora, kilof, topór, wiązka), `forward_l` (przedramię wysunięte w talii: tabliczki, czara, zwoje), `hip_l` (ramię wokół kosza na lewym biodrze), `staff_r` (dłoń nieruchomo przed biodrem, kij pionowo: laska, pręt, kij pasterski, włócznia z pochodnią, oszczep, włócznia z tarczą), `jar` (nosiwoda, w układzie głowy). Rekwizyt bez chwytu wisi w dłoni, która macha (kosz, wiadro, pałka).
7. Kij długi trzymany w machającej dłoni przechyla się z ręką do ok. 45°; każdy kij stojący pionowo dostaje chwyt `staff_r` (rozdz. 8, błąd 15).
8. **Pomiar chwytu** (2026-12-11, `tools/blender/bo_grips.py`, `tools/blender/grips.py`): sama geometria, bez renderu, 98 osób w ok. 20 s. Każda część rekwizytu (ściany na jednej grupie pętli) i każda dłoń w co drugiej klatce chodu i pracy i co czwartej postoju: skóra dłoni przeniesiona do układu części, odległości do jej powierzchni z drzewa BVH (normalne przeliczone na kopii, bo rury i bryły obrotowe mają różny obrót ścian). Cztery liczby, każda z najgorszą chwilą (część pętli i sekunda, do obejrzenia w przeglądarce postaci):
   - `gap`: dłoń odstaje od rzeczy (najbliższa skóra, gdy żadna nie jest w środku); granica 10 mm.
   - `depth`: rzecz wchodzi w dłoń (najgłębsza skóra pod ścianą, tylko pod ścianą, nie za krawędzią otwartej rury, do 0,1 m); granica 15 mm.
   - `fist`: środek pięści (`Person.grip`) do powierzchni, ze znakiem (w środku ujemny): trzonek trzymany w pięści przechodzi przez nią; granica 15 mm.
   - `wrap`: na ile stopni wokół trzonka zamyka się dłoń (oś trzonka z najdłuższej krawędzi ściany przy chwycie, skóra do 12 mm od powierzchni i 50 mm wzdłuż osi, najszerszy łuk kierunków); dolna granica 200°. Liczy się razem z `depth`: płaska dłoń przebita trzonkiem też otacza go skórą z obu stron.
   Część, do której żadna dłoń nie zbliża się na 0,12 m (mediana w pętli), nie jest trzymana (kołczan na plecach). Mierzymy tylko części na kości dłoni; rzecz na innej kości (manierka u biodra, tarcza na przedramieniu, amfora na głowie) mierzymy tylko z dłonią otwartą (`OPEN`), która ją podtrzymuje. `fist` i `wrap` liczą się tylko dla dłoni zaciśniętej (`FIST`). Wynik: wiersz `GRIP` na część przy eksporcie i w `grips.py`, podsumowanie `GRIPS`; całość porównana z bazą (`grips.py BASE`, zapadka: liczby tylko spadają). Baza 2026-12-11 (112 trzymanych części): `gap` 16, `depth` 39, `fist` 30, `wrap` 37. Najgorsze: amfora oliwy i dzban wina (rzecz w dłoni na 82 i 67 mm), lewa dłoń nosiwody w dzbanie (60 mm) i odchodząca od niego w postoju (67 mm), kosze na łuku (dłoń zamknięta na 18°, kosz w dłoni 45-47 mm), wędzidło (52 mm), amfora na barku (dłoń odchodzi na 102 mm), tarcze na przedramieniu (38-40 mm od dłoni), strigil (393 mm).
9. **Pięść i trzonek przez nią** (2026-12-11, właściciel „Tak” na poprawę chwytów zgiętymi palcami):
   - Palce ciała UBC zginamy przed decymacją: modyfikator szkieletu zostaje, kości palców obracamy wokół ich osi x (`bo_people.CURLS`; dodatni kąt zamyka palce w obu dłoniach). Trzy ustawienia na dłoń: `fist` (stawy 50°, 60°, 40°; kciuk 10°, 25°, 20°), `relaxed` (15°, 20°, 12°) i `open` (proste). Ciało w pamięci podręcznej według (wzrost, płeć, dłonie).
   - Dłoń według rekwizytu: `bo_person.FIST` (rekwizyt → strony z pięścią), `OPEN` (dłoń płaska: czara, tabliczki, dysk, dzban na głowie, kosz u biodra), reszta `relaxed`.
   - Środek pięści `Person.grip`: 94 mm za nadgarstkiem wzdłuż przedramienia, 20 mm w bok, 37 mm pod stawem dłoni, czyli oś otworu na trzonek o promieniu 16 mm (skóra dłoni 21 mm pod stawem, zmierzone 2026-12-11).
   - Oś otworu pięści: oś y ciała w pozie spoczynkowej (`_hole`); trzonek i ucho idą wzdłuż niej.
   - Rzeczy niesione wiszą na uchu z prostą poprzeczką przez pięść (`_bail`, poprzeczka ±45 mm, potem w dół do rzeczy): kosze, sieć, amfora oliwy na sznurze wokół szyjki, bela wełny na sznurach, wędzidło na pasku, maska na sznurku, wiązka zwojów na sznurku. Dzban wina niesiony za własne ucho obok pięści (oś dzbana 0,17 m od chwytu). Amfora na barku: ucho bliższe w pięści, oś amfory wzdłuż otworu pięści. Pojedynczy zwój (r 16 mm) przez pięść. Tarcza na przedramieniu ma uchwyt z poprzeczką w pięści i dwiema wspornikami do tylnej ściany tarczy (`_shield_grip`); tarcza zwisająca z dłoni sprzedawcy broni trzymana za krawędź. Pałka cieńsza przy pięści (promień 15 mm), łuk środkiem w pięści, obręcz koła 20 mm.
   - Dłoń nosiwody na dzbanie: kierunki ręki w układzie głowy (`JAR_HOLD`) nie trzymały dłoni na dzbanie, bo bark jest na tułowiu, a głowa kiwa się w chodzie i w postoju inaczej (dłoń odchodziła na 67 mm albo wchodziła w dzban na 60 mm). Teraz staw dłoni stoi w stałym miejscu względem głowy (średnie położenie z chodu przesunięte o `JAR_REACH`, 58 mm ku dzbanowi), a ramię i przedramię zginają się do niego dwiema kośćmi z prawa cosinusów, łokieć w płaszczyźnie z klipu (`bo_people._reach`, `reach_ref`). Dłoń płasko na boku dzbana w każdej klatce: `gap` 5 mm, `depth` 8 mm.
   - Wynik (104 mierzone części): `gap` 0, `depth` 3, `fist` 0, `wrap` 5 (baza w `grips.py`). Zostały: dłoń przy koszu u biodra (`depth` 15-16 mm), dysk (`depth` 15 mm), wędzidło u 5 z 6 osób (`wrap` 180°: pasek 9 mm w pięści o otworze 16 mm, na zbliżeniach pięść zamknięta).
   - Zbliżenia do oceny okiem: `BO_GRIPS_SHOTS=<katalog> xvfb-run -a blender -b --factory-startup --python tools/blender/grips.py -- <model> ...` (trzy widoki wokół chwytu w najgorszej chwili, rekwizyt brązowy, reszta szara; `BO_GRIPS_DIST=<m>` odległość kamery, domyślnie 0,5).
   - Od pkt 10 palce i miejsce rzeczy w dłoni wynikają z zadania dłoni: `CURLS`, `FIST`, `OPEN` i `JAR_REACH` zastąpiły `bo_hands.GRASPS`, `bo_person.HANDS` i `STEADY_ON`.
10. **Zadanie dłoni, chwyt, palce, miejsce** (2026-12-11, właściciel: „Do generatora modeli dodaj jeszcze prawidłową fizjonomię człowieka - jak poprawnie trzyma przedmioty” i „Zastanów się jak człowiek opiera dłoń i trzyma dzban, po co człowiekowi dłoń”; moduł `tools/blender/bo_hands.py`, źródło S-018):
   - Dłoń ustawiamy według tego, co ma zrobić z rzeczą. Zadanie wybiera chwyt, chwyt wybiera zgięcie palców i miejsce rzeczy w dłoni. Wygląd rzeczy nie decyduje: ten sam dzban niesiony za ucho wisi w haku palców, ten sam dzban na głowie dłoń tylko podpiera.
   - Wzorzec: dwa wzorce chwytu dłoni, siłowy i precyzyjny (Napier 1956), i podział chwytów według zadania i przedmiotu (Cutkosky 1989), z nich też chwyt hakowy i płaska dłoń.
   - Pięć zadań (`bo_hands.TASKS`):

     | Zadanie | Chwyt | Palce (MCP, PIP, DIP; kciuk) | Zasada |
     |---|---|---|---|
     | `wield` (narzędzie, broń, kij) | siłowy `power` | 50°, 60°, 40°; kciuk 10°, 25°, 20° | trzonek w poprzek dłoni, cztery palce wokół, kciuk zamyka; otwór r 16 mm, 94 mm za stawem dłoni, 37 mm pod nim; skóra wokół trzonka 296° |
     | `carry` (ciężar wiszący: kosz, dzban za ucho, bela) | hakowy `hook` | 25°, 100°, 70°; kciuk 0°, 5°, 5° | kabłąk na zgiętych palcach za kłykciami, kciuk poza nim, ręka prosta, ciężar pod barkiem; kabłąk r 8 mm, 133 mm za stawem, 34 mm pod nim; 278° |
     | `steady` (rzecz niesiona przez inną kość: dzban na głowie, kosz na biodrze, dysk przy nodze) | podparcie `support` | według krzywizny rzeczy | dłoń leży na rzeczy po stronie, w którą by się przechyliła; palce i dłoń wzdłuż powierzchni; dłoń nie bierze ciężaru, pilnuje, żeby nie spadła |
     | `present` (czara, tabliczki) | otwarta dłoń `palm` | proste | rzecz na dłoni, ciężar na środku dłoni |
     | `free` | rozluźniona `relaxed` | 15°, 20°, 12° | dłoń lekko zgięta, macha w chodzie |

   - Podparcie: każdy paliczek jest cięciwą okręgu, którego dotyka skóra (promień rzeczy + 8,5 mm od kości do skóry), staw zgina się o połowę łuków dwóch paliczków, które łączy (`bo_hands.conform`); kciuk o połowę mniej, rozłożony obok palców. Dzban nosiwody r 155 mm: palce 6,6°, 11,9°, 10,6°; kosz u biodra r 150 mm: 6,8°, 12,2°, 11,0°; dysk r 110 mm: 9,1°, 16,4°, 14,7°.
   - Ułożenia dopasowane na walcu przez środek chwytu (2026-12-11): najszerszy łuk skóry wokół walca przy skórze w środku poniżej 1,5 mm. Pięść siłowa dla innych promieni (12 i 20 mm) dała tylko 125° i 90°, więc jest jedna pięść r 16 mm i rzeczy dopasowujemy do niej (rozdz. 6 pkt 9).
   - Tabela rekwizytów: `bo_person.HANDS` (rekwizyt → strona → zadanie, dla podparcia z promieniem). Dłoń bez wpisu jest wolna. Część rekwizytu na kości dłoni bez zadania tej dłoni: `grips.py` drukuje `GRIPS FAIL` i kończy błędem.
   - Dłoń podpierająca rzecz na innej kości zostaje na rzeczy w każdej klatce: staw dłoni stoi w stałym miejscu w układzie tej kości (średnie położenie z chodu przesunięte o wpis `bo_person.STEADY_ON`: strona, kość, przesunięcie), ramię i przedramię dochodzą do niego dwiema kośćmi (`bo_people._reach`, rozdz. 6 pkt 9). Dzban nosiwody: `Head`, (-50, -30, 0) mm, dłoń na brzuścu przed uchem do podnoszenia (z przesunięciem -58 mm w bok dłoń wchodziła w ucho na 35 mm). Kosz u biodra: `pelvis`, bez przesunięcia (dłoń w układzie `Spine2` odchodziła od kosza na miednicy na 11 mm i wchodziła w niego na 12 mm).
   - `fist` i `wrap` mierzymy dla chwytów zamkniętych (`bo_hands.CLOSED`: siłowy i hakowy), `gap` i `depth` dla wszystkich; rzecz na innej kości tylko z dłonią podpierającą lub otwartą.
   - Wynik (104 mierzone części, 40 rekwizytów): `gap` 0, `depth` 1, `fist` 0, `wrap` 0, najmniejsze objęcie 209° (baza w `grips.py`). Zostało: dysk zawodnika `depth` 13-15 mm na granicy (przesunięty o 4 mm od dłoni).

## 7. Ruch

1. **Klip**: z paczek S-015. Cykl chodu to klatki od pierwszej do ostatniej, ostatnia równa pierwszej (`walking`: 31 klatek przy 30 kl./s, 1,033 s).
2. **Przeniesienie na UBC** (`_ubc_pose`): każda kość UBC obraca się jak jej kość Mixamo (obrót od pozy spoczynkowej) po stałym obrocie C z kierunku kości UBC na kierunek kości Mixamo; stawy liczone łańcuchem po szkielecie UBC (`UBC_PARENT`); biodra ruchem bioder Mixamo w skali wysokości bioder. Mapa kości: `UBC_MAP` (20 kości).
3. **Ruch korzenia zdjęty**: prosta przez biodra od pierwszej do ostatniej klatki; kołysanie i podskok zostają. Krok na cykl (`b.stride`) idzie do `boot.gd WALKER_STRIDE`.
4. **Pętla**: 24 kl./s, jedna macierz 3 × 4 na kość na klatkę (`_loop.bin`, „BORU”); wierzchołek z drugą kością miesza dwie macierze.
5. **Postój** (2026-12-11): pętla osoby to chód (n klatek), jego pierwsza klatka jeszcze raz, postój (m klatek co 2/24 s, `IDLE_STEP`) i jego pierwsza klatka jeszcze raz; każda część gra w swoich klatkach, więc mieszanie dwóch klatek nie przechodzi z chodu w postój. Klip postoju według klipu chodu (`bo_person.IDLE_CLIPS`): `mx_fem/idle` (8,3 s; stopy 0,21 m, tułów skręca się o 3°, pasuje też do ciała mężczyzny) dla chodu, biegu i marszu, `mx_farm/holding idle` (6 s) dla niosących. Postoje z paczek Action i Sword to postawy bojowe (ciało bokiem, ugięte kolana, stopy 0,5-0,9 m) i nie nadają się do miasta. Ręka z chwytem stoi w postoju tak jak w chodzie: pełny obrót kości (z obrotem wokół własnej osi) względem klatki piersiowej, a dla kijów (`staff_r`) względem świata, bo marsz pochyla tułów. `people.json` podaje `frames`, `idle_at`, `idle`, `idle_frames`. Gra (`boot.gd person_second`): po 0,3 s bez ruchu (`WALKER_STILL`, także w pauzie) spacerujący gra postój, każdy od innego miejsca (`idle_second`).
6. **Praca** (2026-12-11): trzecia część pętli po postoju (`bo_person.WORK`), klatki co 1/24 s (`WORK_STEP`), na nogach i biodrach klipu postoju `mx_fem/idle`, z ramionami i pochyleniem kręgosłupa z naszego zamachu (`bo_person.SWINGS`, `bo_people.Clip(swing=...)`): kierunki kości ramion w kluczach (dół, wznos, góra z odchyleniem w tył, cios, dół) z wygładzeniem między nimi. Żaden klip Mixamo z paczek S-015 nie zamachuje się kilofem ani siekierą (cięcia z paczki Sword obracają tułów o 120-250° i robią krok, pomiar 2026-12-11). Zamachy: `pick` górnik (1,4 s, grot w ziemi krok przed stopami), `chop` drwal (1,3 s, ostrze w pniu na wysokości pasa), `hammer` kamieniarz (0,8 s, pochylony, lewa dłoń trzyma dłuto, prawa bije młotkiem). Trzonek kilofa i siekiery leży ok. 50° nad kierunkiem dłoni (tak jest zbudowany na barku), stąd klucze dłoni niżej, niż wskazuje grot. Kilof i siekiera jadą na dłoni (`hand_r`), nie na klatce: w chodzie i postoju dłoń trzyma je na barku jak wcześniej. Pracę ma tylko rola, którą symulacja zatrzymuje przy celu: `WalkerJob::Extract` (górnik, drwal, kamieniarz stoją obok skały lub drzewa `work_days_per_trip` dni, `core/src/extraction.cpp`). Nosiwoda nie staje (spacerujący po drogach), więc nie ma klipu pracy. `people.json` podaje `work_at`, `work`, `work_frames`; gdext `get_walkers` podaje kafel celu (`work_x`, `work_y`) przy wydobyciu. Gra (`boot.gd person_second`): faza `AtTarget` (5) i 0,3 s bez ruchu daje pracę (`work_second`), postać obrócona do skały lub drzewa (`work_heading`); w innej fazie stojący gra postój.

## 8. Znane błędy

| Nr | Błąd | Przyczyna | Zapobieganie |
|---|---|---|---|
| 1 | Szczeliny na stawach, poszarpany bark | ciało pocięte na sztywne części po jednej kości | skórowanie na dwie kości (zasada 3) |
| 2 | Przerwy w modelu, skóra widoczna przez ubranie | wycinanie ciała pod ubraniem, malowanie tułowia jako tkaniny | całe ciało, ubranie warstwą (zasada 1) |
| 3 | Nogi przecięte w kroku | spódnica zbudowana `lathe` z zamkniętym dnem | rura otwarta u dołu |
| 4 | Udo przebija spódnicę | spódnica sztywna na biodrach | wagi spódnicy do ud |
| 5 | Stopy pod ziemią (`check_models`) | pakiet ma podeszwy 9,5 mm pod zerem | stałe podniesienie o 10 mm, takie samo dla obu widoków |
| 6 | Inny krok w widoku z daleka | podniesienie liczone z dziesiątkowanej siatki | stała wartość podniesienia |
| 7 | Stopy ślizgają się w grze | krok w `boot.gd` inny niż wydrukowany przy eksporcie | `WALKER_STRIDE` z wydruku eksportu |
| 8 | `face already exists` przy budowie | ściana wewnętrzna na tych samych wierzchołkach co zewnętrzna | osobne wierzchołki spodu, 3 mm głębiej |
| 9 | Skóra biodra między pasem a spódnicą, udo przez przód spódnicy (ogrodnik, wyższy krok) | okrągła, ciasna góra spódnicy na owalnej talii; za małe wagi uda | owalna góra spódnicy, wagi uda do 90%, szerszy dół (0,27 m) |
| 10 | Tkanina wychodzi przez pas | pas sztywny na `spine_01`, spódnica pod nim na `pelvis`; góra chitonu za blisko pasa | pas na `pelvis`, 17 mm nad górą chitonu, dolny brzeg góry chitonu pod pasem |
| 11 | Rekwizyt niewidoczny albo odrzucony daleko od dłoni (włócznie, tarcze) | `mathutils`: `Vector(4D).normalized()` pomija w, średni kwaternion skalowany ok. ×188 | `_mean_matrix` normalizuje `Quaternion(...)`; po poprawce kosz starego ogrodnika minimalnie przesunięty |
| 12 | „Farba z materiału litego” w `check_models` (drzewce włóczni, wosk tabliczek) | rura tylko z pierścieniami końcowymi stykającymi się z grotem i okuciem; wosk 2 mm z drewna | pierścień środkowy w `_pole`; wosk z `black_paint` |
| 13 | Budżet trójkątów przekroczony (aktor z bliska 6 502 i 7 389, imigrant z daleka 2 044) | maska z pełnym detalem; 10 boków rury z daleka | maska bez detalu, 8 boków rury z daleka, ciało z daleka 6% trójkątów |
| 14 | Dłoń tragarza przy twarzy, amfora na głowie | przedramię chwytu `shoulder_r` zbyt w górę; amfora w osi barku | przedramię (0,3; -0,9; 0,3), amfora 0,1 m na zewnątrz, 0,12 m w górę, stałe pochylenie 0,45 rad |
| 15 | Kije, laski i włócznia strażnika kołyszą się do ok. 45° | kij w dłoni, która macha w klipie chodu | chwyt `staff_r` dla kijów (rozdz. 6 pkt 6) |
| 16 | Postój jak do walki: ciało bokiem, szeroki rozkrok, przysiad z tarczą | postoje z paczek Action i Sword (S-015) to postawy bojowe | `mx_fem/idle` i `holding idle`, wybrane pomiarem 11 postojów (stopy, skręt tułowia, ruch bioder) i okiem (rozdz. 7 pkt 5) |
| 17 | Kij i włócznia ukośnie w postoju | chwyt ustawia kierunek kości, obrót dłoni wokół osi i pochylenie tułowia biorą się z klipu | w postoju pełny obrót kości ręki z chodu: względem klatki piersiowej, dla kijów względem świata |
| 18 | Kilof górnika kończy cios poziomo na wysokości pasa | trzonek leży ok. 50° nad kierunkiem dłoni, klucz ciosu ustawiał dłoń jak trzonek | dłoń w ciosie prawie pionowo w dół (`_PICK`); poziomy cios został drwalowi (`_CHOP`, ostrze w pniu) |
| 19 | Dłoń płaska na trzonku, trzonek przebija dłoń | palce ciała UBC są proste i jadą z dłonią (sztywne), rekwizyt stawiany w punkcie chwytu bez pięści | poprawione 2026-12-11: zgięte palce (`CURLS`), trzonek i ucho przez otwór pięści (rozdz. 6 pkt 9); `depth` ponad 15 mm z 39 do 5 części, `wrap` poniżej 200° z 37 do 5 |

## 9. Lista odbioru

Każda postać, punkt po punkcie, wynik w raporcie:

1. Ciało całe: liczba trójkątów ciała równa dziesiątkowanej siatce pakietu, nic nie wycięte (zasada 1).
2. Skórowanie: w przeglądarce postaci widok „Kości” pokazuje mieszanie barw na każdym stawie; `test_ui.gd` sprawdza ponad 500 wierzchołków na dwóch kościach.
3. Ubranie warstwami (rozdz. 5), bez skóry przebijającej tkaninę w żadnej z 8 faz kroku.
4. Spódnice i szaty otwarte u dołu, ruszają się z nogami.
5. Rola czytelna z kamery gry (zasada 6): zrzut `build_view` z postacią obok domu i fontanny.
6. Rekwizyt na kości, ręka trzyma go we wszystkich fazach kroku; `grips.py` bez wzrostu ponad bazę (rozdz. 6 pkt 8). Każda dłoń przy rekwizycie ma zadanie w `bo_person.HANDS` (wield, carry, steady, present), palce według chwytu zadania, rzecz w miejscu chwytu (rozdz. 6 pkt 10); na zbliżeniach `BO_GRIPS_SHOTS` trzonek w pięści, kabłąk w haku palców, dłoń podpierająca płasko na rzeczy.
7. Podeszwy na ziemi, nic pod ziemią (`check_models.py`: 0 naruszeń).
8. Budżet: z bliska do 6 000 trójkątów, z daleka do 2 000; eksport przerywa budowę przy przekroczeniu (`bo_person.BUDGET`). Przykłady: atleta 3 691 i 1 371, poborca 5 199 i 1 996, hoplita 5 571 z bliska.
9. Widok z daleka (`_lod1`) z tymi samymi warstwami, mniej ścian; `check_lod_fit.py`: 0 naruszeń.
10. Materiały według rzeczy, `@makes` dla domen, spis materiałów `check_models.py . --write-materials`.
11. Pętla: krok i cykl w `people.json` równe wydrukowi eksportu; postój i praca (jeśli rola ją ma) w swoich klatkach (`test_ui.gd`); praca w przeglądarce w trybie „Praca” bez rekwizytu w ciele w kluczach zamachu (`test_ui.gd`: sekunda pętli z drogi, długość pętli równa cyklowi × 24); w przeglądarce w trybie „Po polach” stopy stoją na polach bez ślizgania.
12. Źródła w rejestrze pochodzenia (`provenance.json`: `note`, `animation`), surowe pliki poza repo.
13. `test_ui.gd` i `test_shaders.gd` przechodzą.
14. Rola w rozdz. 4 ze stanem „gotowa”; karty zgodne z generatorem (`check_people.py`: skrót kart, każda karta ma model).

## 10. Postacie gotowe

Od 2026-12-11 wszystkie postacie pochodzą z kart generatora (rozdz. 12): 49 ról po 2 osoby, 98 modeli `walker_<rola>_<k>` (z bliska, z daleka, pętla). Opis osoby (imię, wiek, wygląd, historia) jest w karcie (`game/models/people.json`) i w przeglądarce postaci; tu zostaje historia budowy.

- 2026-12-10: nosiwoda z naszych brył na szkielecie Mixamo; próba ciała Quaternius pociętego na sztywne części (błąd 1).
- 2026-12-11: przejście na Quaternius ze skórowaniem, ciało w całości z ubraniem warstwami (błąd 2); ogrodnik („Zrób rolnika”) pokazał błędy 9 i 10.
- 2026-12-11: właściciel „rób resztę, proponuję, aby postacie te tworzył deterministyczny generator, z ich historią, wyglądem, płcią, wiekiem i statusem społecznym”. Generator kart, ciało kobiety, budowa z karty (`bo_person.py`), 98 osób; błędy 11-15. Modele `walker_water_bearer` i `walker_grower` zastąpione przez osoby z kart.

- 2026-12-11: właściciel „Tak” na klip pracy przy celu. Zamachy górnika, drwala i kamieniarza (rozdz. 7 pkt 6, błąd 18); nosiwoda bez pracy, bo symulacja go nie zatrzymuje.
- 2026-12-11: właściciel „W modelach należy poprawić chwyt przedmiotów, opracuj wydajny sposób na mierzenie tego”, potem „Tak” na zgięte palce. Pomiar `grips.py` (rozdz. 6 pkt 8), pięści i ucha przez pięść (rozdz. 6 pkt 9, błąd 19); 98 osób wyeksportowanych ponownie.
- 2026-12-11: właściciel „Do generatora modeli dodaj jeszcze prawidłową fizjonomię człowieka - jak poprawnie trzyma przedmioty” i „Zastanów się jak człowiek opiera dłoń i trzyma dzban, po co człowiekowi dłoń”. Zadanie dłoni wybiera chwyt (`bo_hands.py`, rozdz. 6 pkt 10); 98 osób wyeksportowanych ponownie.

Przegląd 98 osób na arkuszach z boku i z przodu (2026-12-11, okiem): dzbany, kosze, kapelusze, peplos z chustą, himation, hoplici z włócznią, tarczą, grzebieniem i nagolennikami, kilof i topór na barku, amfora, koło, sfera armilarna, łuk i kołczan, wieńce, pochylony chory. Poprawiony po przeglądzie: kij w machającej dłoni (błąd 15).

## 11. Przeglądarka postaci

Osobna strona dla postaci, obok katalogu budynków (`tools/catalog`). Pokazuje każdą gotową postać: z bliska i z daleka, chód w miejscu albo po polach, postój, pracę przy celu (górnik, drwal, kamieniarz; siatka przesuwa się o krok na cykl), kamerę z boku, z przodu i jak w grze, barwy albo kości, oraz spis postaci do zrobienia z rozdz. 4.

```
python3 tools/people/build_viewer.py . <wyjście>/postacie.html <wyjście>
```

Lista po lewej to osoby (rola i imię), karta pokazuje wygląd słowami i historię osoby. Z trzecim argumentem modele idą obok strony jako pliki `m/<model>.txt` (base64 z widoku z bliska, z daleka i pętli w jednym pliku, ok. 0,4 MB na osobę): 98 osób to ok. 38 MB, ponad limit strony 16 MB, a artefakt serwuje tylko pliki tekstowe. Bez trzeciego argumentu modele są w stronie (do podglądu kilku osób). Publikujemy stronę z plikami `m/` jako artefakt pod stałym adresem (zapisany w `tools/people/README.md`) po każdej nowej lub zmienionej postaci.

## 12. Generator osób

Właściciel 2026-12-11: „proponuję, aby postacie te tworzył deterministyczny generator, z ich historią, wyglądem, płcią, wiekiem i statusem społecznym”. Kod: `tools/blender/bo_people_gen.py` (czyste dane, bez Blendera).

1. **Rola** (`ROLES`, 49 ról ze spisu rozdz. 4): szansa kobiety `f`, wiek od-do, szanse statusu (biedny, zwykły, zamożny), ubiór (męski; kobiecy z `WOMAN_WEAR`), nakrycia głowy do wyboru, rekwizyt, klip (`walk`, `hold`, `run`, `march`), zajęcie do historii i znaczniki: `beard`, `patched`, `dark`, `barefoot`, `white`, `plain`, `bright`, `grey`, `bend`.
2. **Osoba** (`person(role, k)`, `k` = 0..`VARIANTS`-1, dziś 2): każdy wybór to liczba z SHA-256 napisu `"<rola>:<k>:<co>"`, nigdy z zegara ani ziarna procesu. Wybory: płeć, wiek (pasmo młody do 25, dorosły do 45, stary), status, kolor skóry (3), włosy (czarne, brązowe, siwe od wieku), fryzura (kobiety kok lub długie, mężczyźni krótkie, z przedziałkiem, krótko ścięte), broda (szansa według wieku), kolory stroju według statusu (`COLOURS`), boso (biedni w 60%), wzrost (kobiety 1,54-1,68 m, mężczyźni 1,64-1,80 m, wiedza ogólna o szkieletach z Grecji klasycznej: mężczyźni ok. 1,70 m, kobiety ok. 1,57 m), imię z list imion greckich (domena publiczna), historia z czterech części (zajęcie, pochodzenie, życie według statusu, marzenie), z formami według płci.
3. **Stałość**: `check_people.py` trzyma skrót SHA-256 wszystkich kart (`GOLDEN`) i porównuje `people.json` z kartami generatora. Zmiana generatora zmienia skrót; nowy skrót wpisujemy ręcznie z powodem w commicie.
4. **Gra**: osoba roli to `people[rola][id mod liczba]` (`boot.gd person_model`), więc ten sam spacerujący wygląda tak samo po wczytaniu zapisu; symulacja niczego nie wie o osobach (zasada 5).
5. **Teksty**: historie i imiona są dla przeglądarki i dokumentów. Pokazane graczowi przejdą do katalogów języków (CLAUDE.md, zasada 7).
6. **Wynik 2026-12-11**: 98 osób, 83 mężczyzn i 15 kobiet (role z kobietami: handlarka, sprzedawcy, imigranci i inne według `f`), 41 biednych, 41 zwykłych, 16 zamożnych, wiek 17-70 lat.
7. **Rozmiar**: ok. 0,4 MB na osobę w `game/models` (z bliska, z daleka, pętla z postojem), ok. 40 MB dla 98 osób w paczce gry; pętle razem 12 MB, z czego postój ok. 10 MB.
