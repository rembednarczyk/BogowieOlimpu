// Lasting gifts of the gods (core/src/blessings.cpp; Z:119-122; assumptions L-131).
#include <algorithm>

#include "bo/core/blessings.h"
#include "bo/core/simulation.h"
#include "doctest/doctest.h"
#include "helpers.h"

using namespace bo::core;

TEST_CASE("Athena: the city's soldiers strike harder; her grove of four olive trees grows by the sanctuary (Z:120, L-131)") {
    auto plain = bo::test::with_god("");
    auto sim = bo::test::with_god("athena");
    Walker soldier;
    soldier.job = WalkerJob::Soldier;
    Walker invader;
    invader.job = WalkerJob::Invade;
    CHECK(blessed_attack(plain.state(), plain.catalog(), soldier, 8) == 8);
    CHECK(blessed_attack(sim.state(), sim.catalog(), soldier, 8) == 10);  // 125 %
    CHECK(blessed_attack(sim.state(), sim.catalog(), invader, 8) == 8);   // only the city's own
    std::size_t trees = 0;
    for (const auto& [id, b] : sim.state().city.buildings.items) {
        if (b.type == "olive_tree") {
            ++trees;
            CHECK(sim.state().city.map.at(b.origin).terrain == Terrain::Meadow);
        }
    }
    CHECK(trees == 4);
}

TEST_CASE("Hermes: traders come more often and walk faster, and so do the deliverymen (Z:122, L-131)") {
    auto plain = bo::test::with_god("");
    auto sim = bo::test::with_god("hermes");
    CHECK(blessed_trader_interval(plain.state().city, plain.catalog(), 30) == 30);
    CHECK(blessed_trader_interval(sim.state().city, sim.catalog(), 30) == 20);
    CHECK(blessed_speed(plain.state().city, plain.catalog(), 1000) == 1000);
    CHECK(blessed_speed(sim.state().city, sim.catalog(), 1000) == 1500);
}

TEST_CASE("Ares: his dragon eats an invader every eight days (Z:121, L-131)") {
    auto sim = bo::test::with_god("ares");
    sim.mutable_state().city.map.at({59, 20}).feature = static_cast<std::uint8_t>(TileFeature::InvasionPoint);
    sim.issue(StartInvasion{"greek", 20});
    sim.step(1);
    REQUIRE(sim.state().military.invasion.active);
    auto fallen = [&sim] {
        std::size_t n = 0;
        for (const WalkerId id : sim.state().military.invasion.invaders) {
            n += sim.state().walkers.items.at(id).hp <= 0 ? 1 : 0;
        }
        return n;
    };
    const auto every = static_cast<std::uint64_t>(sim.catalog().blessings.dragon_every_days);
    auto& st = sim.mutable_state();
    if (st.time.total_days() % every == 0) {
        sim.run_days(1);
    }
    feed_dragon(st, sim.catalog());  // not the dragon's day
    CHECK(fallen() == 0);
    while (st.time.total_days() % every != 0) {
        for (std::uint64_t t = 0; t < kTicksPerDay; ++t) st.time.advance();
    }
    feed_dragon(st, sim.catalog());
    CHECK(fallen() == 1);
    const auto count = sim.state().military.invasion.invaders.size();
    sim.step(1);  // the eaten one leaves the invasion with the day's finished walkers (no zombie invader)
    CHECK(sim.state().military.invasion.invaders.size() < count);
    auto none = bo::test::with_god("athena");  // no Ares, no dragon
    none.mutable_state().city.map.at({59, 20}).feature = static_cast<std::uint8_t>(TileFeature::InvasionPoint);
    none.issue(StartInvasion{"greek", 20});
    none.step(1);
    while (none.state().time.total_days() % every != 0) {
        for (std::uint64_t t = 0; t < kTicksPerDay; ++t) none.mutable_state().time.advance();
    }
    feed_dragon(none.mutable_state(), none.catalog());
    std::size_t n = 0;
    for (const WalkerId id : none.state().military.invasion.invaders) {
        n += none.state().walkers.items.at(id).hp <= 0 ? 1 : 0;
    }
    CHECK(n == 0);
}

namespace {
std::size_t tiles_of(const Simulation& sim, Terrain t) {
    std::size_t n = 0;
    for (const Tile& tile : sim.state().city.map.tiles()) {
        n += tile.terrain == t ? 1 : 0;
    }
    return n;
}
}  // namespace

TEST_CASE("Hades, Hephaestus, Demeter: silver ore, copper ore and meadow by the new sanctuary (Z:119-121, L-131)") {
    const auto meadow = tiles_of(bo::test::with_god(""), Terrain::Meadow);
    CHECK(tiles_of(bo::test::with_god("hades"), Terrain::SilverOre) == 4);
    CHECK(tiles_of(bo::test::with_god("hephaestus"), Terrain::CopperOre) == 4);
    CHECK(tiles_of(bo::test::with_god("demeter"), Terrain::Meadow) > meadow + 10);
    CHECK(tiles_of(bo::test::with_god("athena"), Terrain::SilverOre) == 0);
}

TEST_CASE("Zeus raises every leader's opinion a month; Aphrodite makes the city lovelier (Z:119, Z:122, L-131)") {
    auto sim = bo::test::with_god("zeus");
    TradePartner p;
    p.id = "corinth";
    p.relation = "ally";
    p.diplomacy.opinion = 50;
    sim.mutable_state().trade.partners.push_back(p);
    sim.run_days(kDaysPerMonth);
    CHECK(sim.state().trade.partners[0].diplomacy.opinion == 50 + sim.catalog().blessings.zeus_opinion);
    auto plain = bo::test::with_god("");
    auto lovely = bo::test::with_god("aphrodite");
    CHECK(blessed_appeal(plain.state().city, plain.catalog()) == 0);
    CHECK(blessed_appeal(lovely.state().city, lovely.catalog()) == lovely.catalog().blessings.aphrodite_appeal);
    CHECK(blessed_fishing_ticks(plain.state().city, plain.catalog(), 300) == 300);
    CHECK(blessed_fishing_ticks(bo::test::with_god("poseidon").state().city, plain.catalog(), 300) == 201);  // Poseidon: 67 %
}

TEST_CASE("Hades's Cerberus kills an invader; Artemis hunts down a wolf (Z:120-121, L-131)") {
    auto sim = bo::test::with_god("hades");
    sim.mutable_state().city.map.at({59, 20}).feature = static_cast<std::uint8_t>(TileFeature::InvasionPoint);
    sim.issue(StartInvasion{"greek", 20});
    sim.step(1);
    REQUIRE(sim.state().military.invasion.active);
    auto& st = sim.mutable_state();
    while (st.time.total_days() % static_cast<std::uint64_t>(sim.catalog().blessings.cerberus_every_days) != 0) {
        for (std::uint64_t t = 0; t < kTicksPerDay; ++t) st.time.advance();
    }
    const auto acts = advance_blessings(st, sim.catalog());
    CHECK(std::count(acts.begin(), acts.end(), std::make_pair(std::string("hades"), std::string("cerberus"))) == 1);
    std::size_t gone = 0;
    for (const WalkerId id : st.military.invasion.invaders) {
        gone += st.walkers.items.at(id).phase == WalkerPhase::Done ? 1 : 0;
    }
    CHECK(gone == 1);

    auto hunt = bo::test::with_god("artemis");
    Walker wolf;
    wolf.id = hunt.state().walkers.next_id;
    wolf.type = "wolf";
    hunt.mutable_state().walkers.next_id++;
    hunt.mutable_state().walkers.items.emplace(wolf.id, wolf);
    auto& hs = hunt.mutable_state();
    while (hs.time.total_days() % static_cast<std::uint64_t>(hunt.catalog().blessings.hunt_every_days) != 0) {
        for (std::uint64_t t = 0; t < kTicksPerDay; ++t) hs.time.advance();
    }
    advance_blessings(hs, hunt.catalog());
    CHECK(hs.walkers.items.at(wolf.id).phase == WalkerPhase::Done);
}

TEST_CASE("Poseidon's Kraken sinks an enemy ship with the soldiers aboard (Z:119, L-131)") {
    auto sim = bo::test::with_god("poseidon");
    auto& st = sim.mutable_state();
    Walker ship;
    ship.id = st.walkers.next_id++;
    ship.type = "transport";
    ship.job = WalkerJob::Invade;
    ship.hp = 100;
    ship.aboard = 32;
    st.walkers.items.emplace(ship.id, ship);
    st.military.invasion.active = true;
    st.military.invasion.invaders.push_back(ship.id);
    while (st.time.total_days() % static_cast<std::uint64_t>(sim.catalog().blessings.kraken_every_days) != 0) {
        for (std::uint64_t t = 0; t < kTicksPerDay; ++t) st.time.advance();
    }
    const auto acts = advance_blessings(st, sim.catalog());
    CHECK(std::count(acts.begin(), acts.end(), std::make_pair(std::string("poseidon"), std::string("kraken"))) == 1);
    CHECK(st.walkers.items.at(ship.id).phase == WalkerPhase::Done);
    CHECK(st.walkers.items.at(ship.id).aboard == 0);
}

namespace {
const Building& sanctuary_of(const Simulation& sim) {
    for (const auto& [id, b] : sim.state().city.buildings.items) {
        if (b.sanctuary) {
            return b;
        }
    }
    FAIL("no sanctuary");
    return sim.state().city.buildings.items.begin()->second;
}
}  // namespace

TEST_CASE("The groves and the ore lie inside the sanctuary, on its plot's edge (owner 2026-12-05; S-008, L-131)") {
    const auto& cat = bo::test::catalog();
    for (const auto& [type, p] : cat.sanctuaries) {  // every plan fits its plot and lies on its edge
        if (p.special.empty()) {
            continue;
        }
        INFO(type);
        const auto& fp = *cat.building_stats.at(type).footprint;
        const std::size_t want = !p.grove.empty() ? static_cast<std::size_t>(cat.blessings.grove_plants * p.groves)
                                                  : static_cast<std::size_t>(cat.blessings.ore_tiles);
        CHECK(p.special.size() == want);
        for (const auto& [x, y] : p.special) {
            CHECK(x >= 0);
            CHECK(x < fp.width);
            CHECK(y >= 0);
            CHECK(y < fp.height);
            CHECK((x == 0 || y == 0 || x == fp.width - 1 || y == fp.height - 1));
        }
    }
    for (const std::string god : {"dionysus", "athena", "hera", "hades", "hephaestus"}) {
        INFO(god);
        auto sim = bo::test::with_god(god);
        const Building& s = sanctuary_of(sim);
        REQUIRE(s.sanctuary->complete);
        const SanctuaryParams& p = sim.catalog().sanctuaries.at(s.type);
        REQUIRE_FALSE(p.special.empty());
        std::size_t plants = 0;
        for (const auto& [id, b] : sim.state().city.buildings.items) {
            plants += b.type == p.grove ? 1 : 0;
        }
        CHECK(plants == (p.grove.empty() ? 0 : p.special.size()));  // none planted outside
        for (const TilePos t : sanctuary_special_tiles(s, p)) {
            CHECK(t.x >= s.origin.x);
            CHECK(t.x < s.origin.x + s.width);
            CHECK(t.y >= s.origin.y);
            CHECK(t.y < s.origin.y + s.height);
            CHECK(std::find(s.tiles.begin(), s.tiles.end(), t) == s.tiles.end());
            const Tile& tile = sim.state().city.map.at(t);
            if (!p.grove.empty()) {
                REQUIRE(tile.building != kNoBuilding);
                const Building& plant = sim.state().city.buildings.items.at(tile.building);
                CHECK(plant.type == p.grove);
                CHECK(plant.parent == s.id);
            } else {
                CHECK(tile.building == kNoBuilding);
                CHECK(tile.terrain == (god == "hades" ? Terrain::SilverOre : Terrain::CopperOre));
            }
        }
    }
}

TEST_CASE("A turned sanctuary turns its special tiles; razing a plant razes the sanctuary and its grove (owner 2026-12-05)") {
    Building s;
    s.origin = {10, 5};
    s.width = 6;  // dionysus 10 x 6 turned a quarter
    s.height = 10;
    s.rotation = 1;
    SanctuaryParams p;
    p.special = {{0, 1}, {9, 2}};
    const auto turned = sanctuary_special_tiles(s, p);
    REQUIRE(turned.size() == 2);
    CHECK(turned[0] == TilePos{11, 14});  // the unturned west edge comes to the south (boot.gd palace_turn)
    CHECK(turned[1] == TilePos{12, 5});

    auto sim = bo::test::with_god("dionysus");
    const Building& sanct = sanctuary_of(sim);
    const SanctuaryParams& params = sim.catalog().sanctuaries.at(sanct.type);
    const TilePos vine = sanctuary_special_tiles(sanct, params).front();
    sim.issue(Demolish{vine.x, vine.y});
    sim.step(1);
    for (const auto& [id, b] : sim.state().city.buildings.items) {
        CHECK_FALSE(b.sanctuary.has_value());
        CHECK(b.type != "grapevine");
    }
}
