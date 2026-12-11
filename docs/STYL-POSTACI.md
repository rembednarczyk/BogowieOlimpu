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
| Wzrost mężczyzny | 1,75 m do czubka głowy (UBC 1,81 m × 0,967) | `bo_people.HEIGHT`, `UBC_TOP` |
| Wzrost kobiety | 1,65 m `[ZAŁOŻENIE]` do pomiaru ciała kobiety | do ustalenia przy pierwszej postaci kobiecej |
| Działka modelu | 2 × 2 pola, środek postaci w (1, 1) | `bo_people.MIDDLE`, `boot.gd WALKER_MIDDLE` |
| Kierunek | twarzą w +x (wschód); gra obraca jak łodzie (`boat_heading`) | `boot.gd _sync_walkers` |
| Podeszwy | na ziemi: ciało UBC podniesione o 10 mm (w pakiecie stopy 9,5 mm pod ziemią) | `_ubc_load` |
| Biodra | UBC 0,949 m, Mixamo 1,043 m: ruch bioder skalowany 0,91 | `_ubc_pose` |

## 3. Kroki budowy

Kod: `tools/blender/bo_people.py`, model w `tools/blender/models.py` z budynkiem `"walker"` (działka 2 × 2, widok z daleka `_lod1`).

1. **Ciało** (`_ubc_load`): wczytanie glTF z `BO_QUATERNIUS`, bez obiektu pomocniczego `Icosphere`, brwi i oczu; dziesiątkowanie do 25% trójkątów (z bliska) i 8% (z daleka); podniesienie o 10 mm.
2. **Wagi** (`_ubc_bone`, `skin`): wagi pakietu zsumowane po naszych kościach (palce do dłoni, obojczyk do klatki, `ball_leaf` do `ball`), dwie największe, druga zapisana, gdy ma co najmniej 2% (`SKIN_MIN`).
3. **Skóra** (`ubc_body`, `@makes("person")`): wszystkie trójkąty ciała, materiał `skin`, włosy krótkie malowane na głowie nad linią włosów (`hair`). Każdy narożnik ściany dostaje kości swojego wierzchołka (`_skin_faces`), więc wierzchołek rusza się tak samo w każdej ścianie.
4. **Ubranie** (`@makes("cloth", "hide")`), warstwami od skóry na zewnątrz (rozdz. 5): powłoki tułowia na tych samych kościach co skóra, spódnice i szaty jako rury otwarte u dołu, z wagami do bioder i ud, pas, obuwie.
5. **Włosy dłuższe, broda, nakrycie głowy**: bryły na kości `Head`, sztywne (głowa nie zgina się wewnątrz).
6. **Rekwizyt** (rozdz. 6): sztywny na kości, która go niesie (`Head`, `hand_l`, `hand_r`, `spine_03` dla tego, co na plecach).
7. **Ruch** (rozdz. 7): klip Mixamo, ewentualne trzymanie (`hold`), przeniesienie na UBC (`_ubc_pose`), pętla przez `b.loop_anim`, `b.stride`.
8. **Gra**: wpis w `boot.gd` `PEOPLE_WALKERS` (spacerujący → model), `WALKER_STRIDE` i `WALKER_CYCLE` z liczb wydrukowanych przez eksport (`WALKER ... cycle 1.033 s, stride 0.820 tiles`).
9. **Eksport i kontrole**: `BO_MIXAMO=<paczki> BO_QUATERNIUS=<pakiet> blender -b --factory-startup --python tools/blender/models.py -- game/models walker_<rola>`, potem `check_models.py . --write-materials`, `check_lod_fit.py .`, `test_ui.gd`, `test_shaders.gd`.
10. **Obejrzenie**: przeglądarka postaci (rozdz. 11) i zrzut w grze `screenshot.gd ... build_view=90` (dla nowej postaci własny widok z 8 fazami kroku i 4 kierunkami).

## 4. Spis postaci

Ludzie z `data/walkers.json`. Wygląd i rekwizyt to nasz projekt z wiedzy ogólnej o strojach greckich (domena publiczna); spis przyjęty przez właściciela 2026-12-11 („Akceptuję spis”). Zmiana wiersza przy budowie postaci wymaga zgody właściciela. Klip to plik z paczek S-015 (`mx_action`, `mx_farm`, `mx_fem`, `mx_sword`). Przeglądarka postaci czyta tę tabelę (kolumny w tej kolejności).

| Spacerujący | Rola | Wygląd | Rekwizyt | Klip | Stan |
|---|---|---|---|---|---|
| `water_bearer` | Nosiwoda | młody mężczyzna, krótki chiton z pasem, sandały | hydria na głowie na zwiniętej szmatce | mx_action/walking, lewa ręka przy dzbanie | gotowa |
| `athlete` | Atleta | młody mężczyzna, przepaska na biodrach, nagi tors | strigil i aryballos przy pasie | mx_action/running | do zrobienia |
| `clerk` | Poborca | starszy mężczyzna z brodą, długi chiton, himation | woskowe tabliczki w lewej ręce | mx_action/walking | do zrobienia |
| `disgruntled_citizen` | Niezadowolony mieszkaniec | mężczyzna w szarej, łatanej exomis | – | mx_action/walking | do zrobienia |
| `healer` | Uzdrowiciel | mężczyzna z brodą, długi jasny chiton | laska i torba z ziołami | mx_action/walking | do zrobienia |
| `nobleman` | Arystokrata | mężczyzna z brodą, barwny himation z obszyciem | laska | mx_action/walking | do zrobienia |
| `outlaw` | Rabuś | ciemna exomis, filcowa czapka pilos, boso | pałka | mx_action/running | do zrobienia |
| `peddler` | Handlarka | kobieta, peplos, chusta na głowie | kosz na biodrze | mx_fem/walking | do zrobienia |
| `superintendent` | Nadzorca | krótki chiton, kapelusz petasos | pręt miarowy | mx_action/walking | do zrobienia |
| `watchman` | Strażnik | krótki chiton, skórzany pancerz | włócznia, pochodnia | mx_action/walking | do zrobienia |
| `arms_vendor` | Sprzedawca broni | krótki chiton, fartuch | tarcza i włócznie w ramionach | mx_farm/holding walk | do zrobienia |
| `artisan` | Rzemieślnik | krótki chiton, skórzany fartuch, pilos | skrzynka z narzędziami | mx_farm/holding walk | do zrobienia |
| `deliveryman` | Tragarz | exomis | amfora na ramieniu | mx_farm/holding walk | do zrobienia |
| `food_vendor` | Sprzedawca żywności | krótki chiton | kosz z chlebem | mx_farm/holding walk | do zrobienia |
| `fleece_vendor` | Sprzedawca runa | krótki chiton | bela wełny | mx_farm/holding walk | do zrobienia |
| `goatherd` | Kozopas | exomis z koziej skóry | kij pasterski | mx_action/walking | do zrobienia |
| `grower` | Ogrodnik | krótki chiton, słomkowy kapelusz | kosz z oliwkami | mx_farm/holding walk | gotowa |
| `horse_trainer` | Sprzedawca koni | krótki chiton, petasos | uzda | mx_action/walking | do zrobienia |
| `oil_vendor` | Sprzedawca oliwy | krótki chiton | amfora z oliwą | mx_farm/holding walk | do zrobienia |
| `shepherd` | Pasterz | wełniany himation, petasos | kij pasterski | mx_action/walking | do zrobienia |
| `wine_vendor` | Sprzedawca wina | krótki chiton | dzban wina | mx_farm/holding walk | do zrobienia |
| `priest` | Kapłan | długi biały chiton, wieniec | czara ofiarna | mx_action/walking | do zrobienia |
| `philosopher` | Filozof | himation bez chitonu, broda | zwój | mx_action/walking | do zrobienia |
| `actor` | Aktor | barwny długi chiton | maska w dłoni | mx_action/walking | do zrobienia |
| `competitor` | Zawodnik | przepaska na biodrach | dysk | mx_action/running | do zrobienia |
| `stonecutter` | Kamieniarz | exomis, fartuch | młot i dłuto | mx_action/walking | do zrobienia |
| `miner` | Górnik | przepaska, czapka | kilof na ramieniu | mx_action/walking | do zrobienia |
| `lumberjack` | Drwal | exomis | topór na ramieniu | mx_action/walking | do zrobienia |
| `hunter` | Myśliwy | krótki chiton, petasos, owijacze na łydkach | oszczep | mx_action/walking | do zrobienia |
| `fisherman` | Rybak | przepaska, pilos | sieć i kosz | mx_farm/holding walk | do zrobienia |
| `urchin_gatherer` | Zbieracz jeżowców | przepaska | kosz | mx_farm/holding walk | do zrobienia |
| `sentry` | Wartownik pałacu | lniany pancerz, hełm | włócznia i tarcza | mx_sword/sword and shield walk | do zrobienia |
| `scholar` | Uczony | himation, broda | zwoje pod pachą | mx_action/walking | do zrobienia |
| `astronomer` | Astronom | ciemny himation | mała sfera armilarna | mx_farm/holding walk | do zrobienia |
| `inventor` | Wynalazca | krótki chiton, fartuch | koło zębate | mx_farm/holding walk | do zrobienia |
| `curator` | Kustosz | długi chiton | tabliczka | mx_action/walking | do zrobienia |
| `rancher` | Hodowca bydła | exomis, petasos | kij | mx_action/walking | do zrobienia |
| `metallurgist` | Hutnik | skórzany fartuch | kosz rudy | mx_farm/holding walk | do zrobienia |
| `tender` | Sadownik | krótki chiton, słomkowy kapelusz | kosz pomarańczy | mx_farm/holding walk | do zrobienia |
| `hippodrome_handler` | Stajenny hipodromu | krótki chiton | uzda | mx_action/walking | do zrobienia |
| `hostler` | Stajenny | krótki chiton | uzda | mx_action/walking | do zrobienia |
| `chariot_vendor` | Sprzedawca rydwanów | krótki chiton | koło rydwanu | mx_farm/holding walk | do zrobienia |
| `plagued_citizen` | Chory mieszkaniec | szara szata, pochylony | – | mx_action/walking, głowa i ramiona opuszczone | do zrobienia |
| `immigrant` | Przybysz | podróżny himation, petasos | tobołek na kiju | mx_action/walking | do zrobienia |
| `emigrant` | Wychodźca | podróżny himation | tobołek na kiju | mx_action/walking | do zrobienia |
| `rabble` | Pospolite ruszenie | exomis | pałka i tarcza z wikliny | mx_sword/sword and shield walk | do zrobienia |
| `hoplite` | Hoplita | lniany pancerz, hełm z grzebieniem, nagolenniki | włócznia, okrągła tarcza | mx_sword/sword and shield walk | do zrobienia |
| `archer` | Łucznik | krótki chiton, czapka | łuk, kołczan na plecach | mx_action/walking | do zrobienia |
| `spearman` | Włócznik | lekki pancerz | włócznia, mała tarcza | mx_sword/sword and shield walk | do zrobienia |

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

## 6. Rekwizyty

1. Rekwizyt jest sztywny na jednej kości: na głowie `Head`, w ręce `hand_l` lub `hand_r`, na plecach `spine_03`, na ramieniu kość ramienia.
2. Rekwizyt niesiony w opuszczonej dłoni (kosz ogrodnika) budujemy wiszący pionowo tam, gdzie dłoń jest średnio w cyklu, i cofamy go do pozy spoczynkowej przez średnią macierz dłoni (`_mean_matrix`); wtedy wisi i kołysze się z dłonią.
3. Ręka trzymająca rekwizyt dostaje trzymanie (`hold`: kierunki ramienia, przedramienia i dłoni w układzie kości nadrzędnej, np. `JAR_HOLD` w układzie głowy), więc ręka idzie za tym, co trzyma.
4. Wymiary z rzeczy prawdziwej: hydria 0,4 m wysokości, brzusiec r = 0,155 m; włócznia hoplity ok. 2,5 m; tarcza ok. 0,9 m średnicy `[ZAŁOŻENIE]` do potwierdzenia przy hoplicie.
5. Rekwizyt ma pudełko (`b.prop`) i jest w `loop_allow` postaci; pętla nie wchodzi w cudze pudełka (`bo_loop.check`).

## 7. Ruch

1. **Klip**: z paczek S-015. Cykl chodu to klatki od pierwszej do ostatniej, ostatnia równa pierwszej (`walking`: 31 klatek przy 30 kl./s, 1,033 s).
2. **Przeniesienie na UBC** (`_ubc_pose`): każda kość UBC obraca się jak jej kość Mixamo (obrót od pozy spoczynkowej) po stałym obrocie C z kierunku kości UBC na kierunek kości Mixamo; stawy liczone łańcuchem po szkielecie UBC (`UBC_PARENT`); biodra ruchem bioder Mixamo w skali wysokości bioder. Mapa kości: `UBC_MAP` (20 kości).
3. **Ruch korzenia zdjęty**: prosta przez biodra od pierwszej do ostatniej klatki; kołysanie i podskok zostają. Krok na cykl (`b.stride`) idzie do `boot.gd WALKER_STRIDE`.
4. **Pętla**: 24 kl./s, jedna macierz 3 × 4 na kość na klatkę (`_loop.bin`, „BORU”); wierzchołek z drugą kością miesza dwie macierze.
5. **Stanie i praca** (do zrobienia): klip postoju (`idle`) jako druga pętla przy zatrzymaniu; dziś stojąca postać zatrzymuje się w fazie kroku.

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

## 9. Lista odbioru

Każda postać, punkt po punkcie, wynik w raporcie:

1. Ciało całe: liczba trójkątów ciała równa dziesiątkowanej siatce pakietu, nic nie wycięte (zasada 1).
2. Skórowanie: w przeglądarce postaci widok „Kości” pokazuje mieszanie barw na każdym stawie; `test_ui.gd` sprawdza ponad 500 wierzchołków na dwóch kościach.
3. Ubranie warstwami (rozdz. 5), bez skóry przebijającej tkaninę w żadnej z 8 faz kroku.
4. Spódnice i szaty otwarte u dołu, ruszają się z nogami.
5. Rola czytelna z kamery gry (zasada 6): zrzut `build_view` z postacią obok domu i fontanny.
6. Rekwizyt na kości, ręka trzyma go we wszystkich fazach kroku.
7. Podeszwy na ziemi, nic pod ziemią (`check_models.py`: 0 naruszeń).
8. Budżet: z bliska do 6 000 trójkątów, z daleka do 2 000 (nosiwoda: 5 805 i 1 848, ogrodnik: 5 629 i 1 888).
9. Widok z daleka (`_lod1`) z tymi samymi warstwami, mniej ścian; `check_lod_fit.py`: 0 naruszeń.
10. Materiały według rzeczy, `@makes` dla domen, spis materiałów `check_models.py . --write-materials`.
11. Pętla: krok i cykl w `boot.gd` równe wydrukowi eksportu; w przeglądarce w trybie „Po polach” stopy stoją na polach bez ślizgania.
12. Źródła w rejestrze pochodzenia (`provenance.json`: `note`, `animation`), surowe pliki poza repo.
13. `test_ui.gd` i `test_shaders.gd` przechodzą.
14. Postać dopisana w rozdz. 4 ze stanem „gotowa” i w historii (rozdz. 10).

## 10. Postacie gotowe

### Nosiwoda (`water_bearer`, model `walker_water_bearer`)

Mechanika: z fontanny, wędrowny, 27 pól zasięgu, 54,4 pola na miesiąc (Z:26, Z:91; `data/walkers.json`). Wzorzec rzeczywisty (wiedza ogólna, domena publiczna): attyckie hydrie z VI w. p.n.e. ze scenami przy miejskiej studni; dzban noszony na głowie na zwiniętej szmatce.

- Ciało: mężczyzna UBC, 1,75 m, skóra `skin`, krótkie włosy malowane `hair`.
- Ubranie: góra chitonu powłoką 12 mm nad tułowiem od 1,05 m, owalny pas 1,02-1,09 m na biodrach, spódnica do 0,58 m z wagami do ud, sandały.
- Rekwizyt: szmatka w wałek (`linen`) i hydria (`orange_clay`, 0,4 m, dwa uchwyty boczne i tylny) na `Head`; lewa ręka trzyma dzban (`JAR_HOLD`).
- Ruch: mx_action/walking, cykl 1,033 s, krok 0,820 pola (1,64 m).
- Trójkąty: 5 805 z bliska, 1 848 z daleka (po poprawkach chitonu z ogrodnikiem 2026-12-11).
- Odbiór: punkty 1-13 spełnione (2026-12-11; kontrole: `check_models` 0, `check_lod_fit` 0, `test_ui` i `test_shaders` przechodzą); punkt 5 na zrzucie `build_view=90`.
- Historia: 2026-12-10 ciało z naszych brył na szkielecie Mixamo; próba ciała Quaternius pociętego na sztywne części (szczeliny, błąd 1); 2026-12-11 przejście na Quaternius ze skórowaniem; to samo dnia ciało w całości z ubraniem warstwami (błąd 2).

### Ogrodnik (`grower`, model `walker_grower`)

Mechanika: z chaty ogrodników do drzew oliwnych i z powrotem, poza drogami, 54,4 pola na miesiąc (Z:26, Z:42; `data/walkers.json`). Wzorzec rzeczywisty (wiedza ogólna, domena publiczna): zbiór oliwek na wazach attyckich VI w. p.n.e., kosze i kapelusze od słońca; kosz taki jak w chacie ogrodników (`bo_growers.basket`).

- Ciało: mężczyzna UBC, 1,75 m, jak nosiwoda.
- Ubranie: chiton jak u nosiwody (wspólna funkcja `chiton`), szeroki kapelusz słomkowy (`straw`, rondo 0,22 m, na `Head`), sandały.
- Rekwizyt: okrągły kosz z trzciny (`thatch`, 0,12 m promienia, 0,18 m wysokości) z kopcem oliwek (`olive_ripe`, `olive`), z kabłąkiem w prawej dłoni (`hand_r`), wiszący według średniej macierzy dłoni (rozdz. 6 pkt 2).
- Ruch: mx_farm/holding walk (ręce nisko po bokach, jak przy ciężarze w obu dłoniach), cykl 1,367 s, krok 0,752 pola (1,50 m).
- Trójkąty: 5 629 z bliska, 1 888 z daleka.
- Odbiór: zob. raport 2026-12-11 (rozdz. 9 punkt po punkcie).
- Historia: 2026-12-11 pierwsza postać po nosiwodzie („Zrób rolnika”; rolnikiem w spisie jest ogrodnik). Wyższy krok klipu pokazał błędy 9 i 10; poprawki chitonu objęły też nosiwodę.

## 11. Przeglądarka postaci

Osobna strona dla postaci, obok katalogu budynków (`tools/catalog`). Pokazuje każdą gotową postać: z bliska i z daleka, chód w miejscu albo po polach (siatka przesuwa się o krok na cykl), kamerę z boku, z przodu i jak w grze, barwy albo kości, oraz spis postaci do zrobienia z rozdz. 4.

```
python3 tools/people/build_viewer.py . <wyjście>/postacie.html
```

Strona jest jednym plikiem z modelami w środku (ok. 0,7 MB na postać). Publikujemy ją jako artefakt pod stałym adresem (zapisany w `tools/people/README.md`) po każdej nowej lub zmienionej postaci.
