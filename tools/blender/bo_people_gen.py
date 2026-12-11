"""The people generator (owner, 2026-12-11: "proponuję, aby postacie te tworzył deterministyczny generator - z ich
historią, wyglądem, płcią, wiekiem i statusem społecznym"; docs/STYL-POSTACI.md ch. 12, R-025).

A card for each person: the walker's role (docs/STYL-POSTACI.md ch. 4, the roster accepted 2026-12-11) and a number
k pick, from a seed of the two, the sex, the age, the social standing, the looks (skin, hair, beard, the colours of
the clothes, the footwear) and a short story. The same role and number give the same person on every machine and in
every run: the picks come from SHA-256 of "<role>:<k>:<what>", never from a clock or the process's hash seed. The
cards are pure data (no Blender): bo_people.build_person builds a model from one, tools/people/build_viewer.py shows
them, tools/checks/check_people.py keeps their hash (a change of the generator is a change of the golden hash, made by
hand with the reason).

The stories are for the people viewer and the docs; shown to the player they move to the language catalogues
(CLAUDE.md rule 7). Names: common ancient Greek personal names (general knowledge, public domain); nothing from the
reference game (R-002).
"""
import hashlib
import json

VARIANTS = 2  # people a role: the game picks one by the walker's id

# The roster (STYL-POSTACI ch. 4). sex: the sexes a role may have and the chance of a woman; age: years from-to;
# status: chances of poor, common, wealthy; wear: the clothes (a man's, a woman's); head: hats to pick from ("" none);
# prop: what is carried (bo_people.PROPS); clip: "walk", "hold" (a load in the hands), "run", "march" (shield and
# spear); bend: the body bent forward (degrees); job: the role in a story.
ROLES = {
    "water_bearer": dict(f=0.0, age=(17, 30), status=(0.5, 0.5, 0.0), wear=("chiton_short",), head=("",),
                         prop="hydria", clip="walk", job="nosi wodę z fontanny do domów"),
    "grower": dict(f=0.3, age=(18, 55), status=(0.5, 0.5, 0.0), wear=("chiton_short",), head=("straw_hat",),
                   prop="olive_basket", clip="hold", job="zbiera oliwki w gaju za miastem"),
    "athlete": dict(f=0.0, age=(17, 28), status=(0.1, 0.6, 0.3), wear=("loincloth",), head=("",),
                    prop="strigil", clip="run", job="trenuje w gimnazjonie"),
    "clerk": dict(f=0.0, age=(40, 66), status=(0.0, 0.6, 0.4), wear=("chiton_long", "himation"), head=("",),
                  prop="tablets", clip="walk", beard=1.0, job="ściąga podatki dla urzędu"),
    "disgruntled_citizen": dict(f=0.35, age=(20, 60), status=(0.8, 0.2, 0.0), wear=("exomis",), head=("",),
                                prop="", clip="walk", patched=True, job="ma dość wysokich cen i pustych spichrzy"),
    "healer": dict(f=0.3, age=(35, 65), status=(0.0, 0.7, 0.3), wear=("chiton_long",), head=("",),
                   prop="staff_bag", clip="walk", beard=0.9, job="leczy ziołami i chodzi do chorych"),
    "nobleman": dict(f=0.0, age=(30, 62), status=(0.0, 0.0, 1.0), wear=("chiton_long", "himation"), head=("",),
                     prop="staff", clip="walk", beard=1.0, job="zasiada w radzie miasta"),
    "outlaw": dict(f=0.0, age=(18, 40), status=(1.0, 0.0, 0.0), wear=("exomis",), head=("pilos",), dark=True,
                   barefoot=True, prop="club", clip="run", job="napada na spichrze i kupców"),
    "peddler": dict(f=1.0, age=(18, 60), status=(0.6, 0.4, 0.0), wear=("peplos",), head=("kerchief",),
                    prop="hip_basket", clip="walk", job="obnosi towar od domu do domu"),
    "superintendent": dict(f=0.0, age=(30, 58), status=(0.0, 0.7, 0.3), wear=("chiton_short",), head=("petasos",),
                           prop="rod", clip="walk", job="pilnuje stanu budynków i dróg"),
    "watchman": dict(f=0.0, age=(20, 45), status=(0.3, 0.7, 0.0), wear=("chiton_short", "cuirass_hide"),
                     head=("",), prop="spear_torch", clip="walk", job="gasi pożary i pilnuje porządku"),
    "arms_vendor": dict(f=0.0, age=(25, 60), status=(0.0, 0.7, 0.3), wear=("chiton_short", "apron_linen"),
                        head=("",), prop="shield_spears", clip="hold", job="sprzedaje broń na agorze"),
    "artisan": dict(f=0.0, age=(18, 60), status=(0.4, 0.6, 0.0), wear=("chiton_short", "apron_hide"),
                    head=("pilos",), prop="toolbox", clip="hold", job="naprawia i stawia budynki"),
    "deliveryman": dict(f=0.0, age=(17, 45), status=(0.7, 0.3, 0.0), wear=("exomis",), head=("",),
                        prop="shoulder_amphora", clip="walk", job="nosi towar z magazynów na agorę"),
    "food_vendor": dict(f=0.6, age=(18, 60), status=(0.3, 0.7, 0.0), wear=("chiton_short",), head=("", "kerchief"),
                        prop="bread_basket", clip="hold", job="sprzedaje chleb i jedzenie na agorze"),
    "fleece_vendor": dict(f=0.5, age=(20, 60), status=(0.3, 0.7, 0.0), wear=("chiton_short",), head=("",),
                          prop="wool_bale", clip="hold", job="sprzedaje runo na agorze"),
    "goatherd": dict(f=0.25, age=(14, 50), status=(0.8, 0.2, 0.0), wear=("exomis",), head=("",), barefoot=True,
                     prop="crook", clip="walk", job="pasie kozy na zboczach"),
    "horse_trainer": dict(f=0.0, age=(22, 55), status=(0.0, 0.7, 0.3), wear=("chiton_short",), head=("petasos",),
                          prop="bridle", clip="walk", job="ujeżdża i sprzedaje konie"),
    "oil_vendor": dict(f=0.4, age=(20, 60), status=(0.2, 0.8, 0.0), wear=("chiton_short",), head=("",),
                       prop="oil_amphora", clip="hold", job="sprzedaje oliwę na agorze"),
    "shepherd": dict(f=0.2, age=(14, 60), status=(0.8, 0.2, 0.0), wear=("exomis", "himation"), head=("petasos",),
                     prop="crook", clip="walk", job="pasie owce i strzyże je wiosną"),
    "wine_vendor": dict(f=0.3, age=(22, 60), status=(0.1, 0.7, 0.2), wear=("chiton_short",), head=("",),
                        prop="wine_jug", clip="hold", job="sprzedaje wino na agorze"),
    "priest": dict(f=0.4, age=(30, 70), status=(0.0, 0.5, 0.5), wear=("chiton_long",), head=("wreath",), white=True,
                   prop="phiale", clip="walk", beard=0.9, job="składa ofiary w sanktuarium"),
    "philosopher": dict(f=0.0, age=(35, 72), status=(0.2, 0.6, 0.2), wear=("himation",), head=("",), plain=True,
                        prop="scroll", clip="walk", beard=1.0, job="naucza na podium"),
    "actor": dict(f=0.0, age=(20, 50), status=(0.1, 0.7, 0.2), wear=("chiton_long",), head=("",), bright=True,
                  prop="mask", clip="walk", job="gra w teatrze"),
    "competitor": dict(f=0.0, age=(17, 30), status=(0.1, 0.6, 0.3), wear=("loincloth",), head=("",), barefoot=True,
                       prop="discus", clip="run", job="startuje w igrzyskach"),
    "stonecutter": dict(f=0.0, age=(18, 55), status=(0.6, 0.4, 0.0), wear=("exomis", "apron_hide"), head=("",),
                        prop="hammer_chisel", clip="walk", job="łupie marmur w kamieniołomie"),
    "miner": dict(f=0.0, age=(16, 50), status=(1.0, 0.0, 0.0), wear=("loincloth",), head=("cap",), barefoot=True,
                  prop="pickaxe", clip="walk", job="kopie rudę w kopalni"),
    "lumberjack": dict(f=0.0, age=(18, 55), status=(0.7, 0.3, 0.0), wear=("exomis",), head=("",),
                       prop="axe", clip="walk", job="ścina drzewa w lesie"),
    "hunter": dict(f=0.0, age=(18, 50), status=(0.4, 0.6, 0.0), wear=("chiton_short", "leg_wraps"),
                   head=("petasos",), prop="javelin", clip="walk", job="poluje na zwierzynę"),
    "fisherman": dict(f=0.0, age=(16, 65), status=(0.8, 0.2, 0.0), wear=("loincloth",), head=("pilos",),
                      barefoot=True, prop="net_basket", clip="hold", job="łowi ryby z łodzi"),
    "urchin_gatherer": dict(f=0.3, age=(14, 45), status=(0.9, 0.1, 0.0), wear=("loincloth",), head=("",),
                            barefoot=True, prop="urchin_basket", clip="hold", job="wyławia jeżowce przy brzegu"),
    "sentry": dict(f=0.0, age=(20, 40), status=(0.0, 1.0, 0.0), wear=("chiton_short", "cuirass_linen"),
                   head=("helmet",), prop="spear_shield", clip="march", job="strzeże pałacu"),
    "scholar": dict(f=0.0, age=(28, 70), status=(0.0, 0.6, 0.4), wear=("himation",), head=("",),
                    prop="scrolls", clip="walk", beard=1.0, job="pisze i uczy na uniwersytecie"),
    "astronomer": dict(f=0.0, age=(35, 72), status=(0.0, 0.5, 0.5), wear=("chiton_long", "himation"),
                       head=("",), dark=True, prop="armillary", clip="hold", beard=0.9,
                       job="liczy ruchy gwiazd w obserwatorium"),
    "inventor": dict(f=0.0, age=(25, 65), status=(0.1, 0.7, 0.2), wear=("chiton_short", "apron_linen"),
                     head=("",), prop="gear", clip="hold", job="buduje maszyny w warsztacie"),
    "curator": dict(f=0.3, age=(35, 70), status=(0.0, 0.6, 0.4), wear=("chiton_long",), head=("",),
                    prop="tablet", clip="walk", job="opiekuje się zbiorami muzeum"),
    "rancher": dict(f=0.0, age=(20, 60), status=(0.5, 0.5, 0.0), wear=("exomis",), head=("petasos",),
                    prop="stick", clip="walk", job="hoduje bydło w zagrodzie"),
    "metallurgist": dict(f=0.0, age=(18, 55), status=(0.6, 0.4, 0.0), wear=("loincloth", "apron_hide"),
                         head=("",), prop="ore_basket", clip="hold", job="wytapia metal w rafinerii"),
    "tender": dict(f=0.3, age=(18, 60), status=(0.5, 0.5, 0.0), wear=("chiton_short",), head=("straw_hat",),
                   prop="orange_basket", clip="hold", job="zbiera pomarańcze w sadzie"),
    "hippodrome_handler": dict(f=0.0, age=(16, 45), status=(0.5, 0.5, 0.0), wear=("chiton_short",), head=("",),
                               prop="bridle", clip="walk", job="prowadzi konie na hipodrom"),
    "hostler": dict(f=0.0, age=(16, 50), status=(0.6, 0.4, 0.0), wear=("chiton_short",), head=("",),
                    prop="bridle", clip="walk", job="dogląda koni w stajni"),
    "chariot_vendor": dict(f=0.0, age=(25, 60), status=(0.0, 0.6, 0.4), wear=("chiton_short",), head=("",),
                           prop="wheel", clip="hold", job="sprzedaje rydwany"),
    "plagued_citizen": dict(f=0.4, age=(18, 70), status=(0.8, 0.2, 0.0), wear=("chiton_long",), head=("",),
                            grey=True, prop="", clip="walk", bend=24, job="choruje i szuka pomocy"),
    "immigrant": dict(f=0.4, age=(16, 50), status=(0.6, 0.4, 0.0), wear=("chiton_short", "himation"),
                      head=("petasos",), prop="bundle", clip="walk", job="przybywa szukać pracy w mieście"),
    "emigrant": dict(f=0.4, age=(16, 60), status=(0.7, 0.3, 0.0), wear=("chiton_short", "himation"), head=("",),
                     prop="bundle", clip="walk", job="opuszcza miasto"),
    "rabble": dict(f=0.0, age=(17, 50), status=(0.9, 0.1, 0.0), wear=("exomis",), head=("",), barefoot=True,
                   prop="club_wicker", clip="march", job="stanął do obrony miasta"),
    "hoplite": dict(f=0.0, age=(20, 45), status=(0.0, 0.6, 0.4), wear=("chiton_short", "cuirass_linen", "greaves"),
                    head=("helmet_crest",), prop="spear_shield", clip="march", job="walczy w szyku hoplitów"),
    "archer": dict(f=0.0, age=(17, 40), status=(0.4, 0.6, 0.0), wear=("chiton_short",), head=("cap",),
                   prop="bow_quiver", clip="walk", job="strzela z łuku w oddziale"),
    "spearman": dict(f=0.0, age=(18, 40), status=(0.3, 0.7, 0.0), wear=("chiton_short", "cuirass_hide"),
                     head=("",), prop="spear_small_shield", clip="march", job="walczy włócznią w oddziale"),
}

# A woman's clothes for a man's (ancient Greek dress: women in long chitons or the peplos; the work-a-day ones short
# or girded up, here long, which reads as a woman from the game's camera).
WOMAN_WEAR = {"chiton_short": "chiton_long", "exomis": "chiton_long", "loincloth": "chiton_long",
              "apron_hide": "apron_linen"}

NAMES_M = ("Nikias", "Kleon", "Dion", "Lysias", "Theron", "Myron", "Philon", "Kallias", "Demos", "Ariston",
           "Glaukos", "Hippon", "Lykon", "Menon", "Sostratos", "Timon", "Xanthos", "Zenon", "Euthymos", "Pasion",
           "Kritias", "Bion", "Charmides", "Eudoros", "Polemon", "Straton", "Thrasyllos", "Agathon")
NAMES_F = ("Theano", "Melissa", "Kleo", "Lysistrate", "Myrrhine", "Phila", "Nikarete", "Agariste", "Thaleia",
           "Korinna", "Eirene", "Hegeso", "Glykera", "Philinna", "Arete", "Chloe", "Doris", "Iole")

STATUS = ("poor", "common", "wealthy")
STATUS_PL = {"poor": "ubogi", "common": "zwykły", "wealthy": "zamożny"}
# Clothes by standing (bo_materials.py: undyed wool for the poor, linen and plant dyes for the common, purple and
# madder red for the wealthy).
COLOURS = {"poor": ("wool_grey", "wool_grey", "linen"),
           "common": ("linen", "linen", "sage_cloth", "sky_cloth", "saffron_cloth", "cloth"),
           "wealthy": ("purple_cloth", "cloth", "sky_cloth", "saffron_cloth")}

ORIGIN = ("{Urodził|Urodziła} się w tym mieście", "{Przybył|Przybyła} tu z wybrzeża", "Pochodzi z górskiej wioski",
          "{Wychował|Wychowała} się w porcie", "Jest z rodziny osadników z wyspy", "{Przyszedł|Przyszła} tu za pracą")
ORIGIN_WEALTHY = ("{Urodził|Urodziła} się w tym mieście", "Jest z rodziny osadników z wyspy",
                  "{Przybył|Przybyła} tu z bogatego miasta na wybrzeżu", "Pochodzi z rodu właścicieli winnic")
LIFE = {
    "poor": ("Żyje z dnia na dzień", "Dzieli izbę z bratem i jego rodziną", "Spłaca dług u kupca zboża",
             "Zimą sypia przy piecu piekarza"),
    "common": ("{Ma żonę i dwoje dzieci|Ma męża i troje dzieci}", "Oszczędza na własny warsztat",
               "Co miesiąc odkłada obola na ofiarę", "Mieszka w domu z małym podwórzem"),
    "wealthy": ("Ma dom z dziedzińcem blisko agory", "Jego ród od trzech pokoleń zasiada w radzie",
                "Finansuje chór na święto", "Utrzymuje kilka rodzin z dzierżawy ziemi"),
}
WISH = ("Marzy o podróży do wyroczni", "Wieczorami słucha rapsodów na agorze", "Zawsze ma przy sobie amulet od matki",
        "Chce, żeby syn uczył się w kolegium", "Nie opuścił żadnego święta od lat", "Kłóci się z sąsiadem o miedzę",
        "Zna każdą plotkę z agory", "Chodzi co rano do fontanny przed świtem")


def _pick(role, k, what):
    """A number in [0, 1) for this role, person and pick: the first 8 bytes of SHA-256."""
    h = hashlib.sha256(f"{role}:{k}:{what}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def _choose(role, k, what, options, weights=None):
    x = _pick(role, k, what)
    if weights is None:
        return options[min(int(x * len(options)), len(options) - 1)]
    total = sum(weights)
    acc = 0.0
    for o, w in zip(options, weights):
        acc += w / total
        if x < acc:
            return o
    return options[-1]


def _sex_text(text, sex):
    """'{his|her}' -> the form for the sex (Polish verbs agree with it)."""
    out, i = "", 0
    while i < len(text):
        if text[i] == "{":
            j = text.index("}", i)
            m, f = text[i + 1:j].split("|")
            out += m if sex == "m" else f
            i = j + 1
        else:
            out += text[i]
            i += 1
    return out


def _years(n):
    last, tens = n % 10, n % 100
    return "%d %s" % (n, "lata" if 2 <= last <= 4 and not 12 <= tens <= 14 else "lat")


def person(role, k):
    """The card of person k of a role."""
    r = ROLES[role]
    sex = "f" if _pick(role, k, "sex") < r["f"] else "m"
    lo, hi = r["age"]
    age = lo + int(_pick(role, k, "age") * (hi - lo + 1))
    band = "young" if age < 26 else "adult" if age < 46 else "old"
    status = _choose(role, k, "status", STATUS, r["status"])
    wear = [WOMAN_WEAR.get(w, w) if sex == "f" else w for w in r["wear"]]
    if sex == "f" and "chiton_long" in wear and _pick(role, k, "peplos") < 0.5 and "himation" not in wear:
        wear[wear.index("chiton_long")] = "peplos"
    head = _choose(role, k, "head", r["head"])
    if sex == "f" and head in ("", "cap", "pilos") and _pick(role, k, "kerchief") < 0.4:
        head = "kerchief"
    # the looks
    skin_w = (0.3, 0.55, 0.15) if sex == "f" and status != "poor" else (0.12, 0.58, 0.3)
    skin = _choose(role, k, "skin", ("skin_light", "skin", "skin_dark"), skin_w)
    grey = band == "old" or (age >= 40 and _pick(role, k, "grey") < 0.35)
    hair = "hair_grey" if grey else _choose(role, k, "hair", ("hair", "hair_brown"), (0.75, 0.25))
    if sex == "f":
        style = _choose(role, k, "style", ("buns", "long"), (0.6, 0.4))
    else:
        style = _choose(role, k, "style", ("short", "parted", "buzzed"), (0.5, 0.3, 0.2))
    beard_p = r.get("beard", {"young": 0.1, "adult": 0.55, "old": 0.9}[band])
    beard = sex == "m" and _pick(role, k, "beard") < beard_p
    if r.get("white"):
        colours = ("linen", "linen")
    elif r.get("grey"):
        colours = ("wool_grey", "wool_grey")
    elif r.get("dark"):
        colours = ("dark_cloth", _choose(role, k, "c2", ("dark_cloth", "wool_grey")))
    elif r.get("plain"):
        colours = (_choose(role, k, "c1", ("wool_grey", "linen")), "linen")
    elif r.get("bright"):
        colours = (_choose(role, k, "c1", ("saffron_cloth", "cloth", "sky_cloth", "purple_cloth")), "linen")
    else:
        pal = COLOURS[status]
        colours = (_choose(role, k, "c1", pal), _choose(role, k, "c2", pal))
    barefoot = r.get("barefoot", False) or (status == "poor" and _pick(role, k, "feet") < 0.6)
    lo_h, hi_h = (1.54, 1.68) if sex == "f" else (1.64, 1.80)  # m (general knowledge: skeletons of classical
    # Greece, men about 1.70 m, women about 1.57 m)
    height = round(lo_h + (hi_h - lo_h) * _pick(role, k, "height") - (0.03 if age >= 60 else 0.0), 3)
    names = NAMES_F if sex == "f" else NAMES_M
    name = _choose(role, k, "name", names)
    story = "%s, %s, %s. %s. %s. %s." % (
        name, _years(age), r["job"], _sex_text(_choose(role, k, "origin", ORIGIN_WEALTHY if status == "wealthy" else ORIGIN), sex),
        _sex_text(_choose(role, k, "life", LIFE[status]), sex), _choose(role, k, "wish", WISH))
    if sex == "f":
        story = story.replace("Jego ród", "Jej ród")
    return dict(role=role, k=k, model="walker_%s_%d" % (role, k), name=name, sex=sex, age=age, band=band, height=height,
                status=status, wear=wear, head=head, skin=skin, hair=hair, style=style, beard=beard,
                colours=list(colours), barefoot=barefoot, prop=r["prop"], clip=r["clip"], bend=r.get("bend", 0) +
                (8 if band == "old" and age >= 60 else 0), patched=r.get("patched", False) or status == "poor",
                story=story)


def cards():
    return [person(role, k) for role in ROLES for k in range(VARIANTS)]


def digest():
    return hashlib.sha256(json.dumps(cards(), sort_keys=True, ensure_ascii=False).encode()).hexdigest()


if __name__ == "__main__":
    for c in cards():
        print("%-34s %s %2d %-7s %-11s %-6s %-8s %s" % (c["model"], c["sex"], c["age"], c["status"], c["skin"],
                                                     c["style"], c["head"] or "-", "+".join(c["wear"])))
        print("    " + c["story"])
    print("digest", digest())
