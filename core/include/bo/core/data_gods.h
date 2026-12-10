// Module A4: game data of the gods (sanctuaries, blessings, help without a prayer), apart from data.h for its size.
#pragma once

#include <cstdint>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace bo::core {

// Sanctuary of a god (data/gods.json sanctuary_data, doc 21): marble in storage to lay the foundation, then
// the loads of marble, wood and sculptures the artisans build in.
struct SanctuaryParams {
    std::string god;
    std::int32_t initial_marble = 0;
    std::map<std::string, std::int32_t> materials;  // marble, wood, sculpture
    std::vector<std::string> sanctifies;            // building types the god blesses ("any": Zeus)
    std::string prayer;                             // gods.json prayer effect id
    std::int32_t prayer_cooldown_days = 96;         // gods_rules.json [ZAŁOŻENIE, L-053]
    bool oracle = false;                            // gods.json benefit "oracle": Zeus, Apollo (Z:124)
    std::int32_t levels = 2;  // a monument's layers, drawn as they go up (data/pyramids.json, S-008, L-128)
    bool monument = false;  // Atlantean monument (pyramids.json, P:26-28, L-128): no god, priests or limit of four
    std::int32_t oracle_silent_days = 192;          // gods_rules.json [ZAŁOŻENIE, L-126]
    std::string spontaneous;                        // gods.json spontaneous_help condition (Z:119-122, L-130)
    std::string grove;                              // plant of the god's grove: olive_tree, grapevine, orange_tree
    std::int32_t groves = 1;                        // Hera: two (P:21)
    std::string land;                               // what the land around becomes: silver, copper, meadow
    std::vector<std::pair<std::int32_t, std::int32_t>> special;  // grove/ore tiles on the plot's edge, unturned (R-021)
};

// Lasting gifts of the gods (data/gods_rules.json blessings; Z:119-122) [ZAŁOŻENIE, L-131].
struct BlessingParams {
    std::int32_t athena_attack_percent = 125;
    std::int32_t hermes_interval_percent = 67;
    std::int32_t hermes_speed_percent = 150;
    std::int32_t dragon_every_days = 8;
    std::int32_t grove_plants = 4;
    std::int32_t grove_reach = 3;
    std::int32_t ore_tiles = 4;            // Hades's silver, Hephaestus's copper (4_copper_ore_deposits)
    std::int32_t zeus_opinion = 1;         // a month, every city
    std::int32_t kraken_every_days = 4;
    std::int32_t cerberus_every_days = 8;
    std::int32_t hunt_every_days = 16;
    std::int32_t poseidon_fishing_percent = 67;  // of the days at sea
    std::int32_t aphrodite_appeal = 5;
    std::int32_t hera_groves = 2;          // two orange groves (P:21), of grove_plants each
    std::int32_t atlas_stone_percent = 150;  // stonecutters' pace (P:22)
    std::int32_t atlas_artisans = 2;       // artisans a guild sends at a time (P:22)
};

// When a god helps without a prayer (data/gods_rules.json spontaneous_help; Z:119-122) [ZAŁOŻENIE, L-130].
struct SpontaneousParams {
    std::int32_t low_food_loads = 8;       // food in the city's granaries below this: Poseidon, Demeter
    std::int32_t very_low_food_loads = 2;  // Artemis
    std::int64_t low_money = 500;          // Hades
    std::int32_t low_goods_loads = 2;      // olives and oil (Athena), wine (Dionysus)
    std::int32_t vacant_percent = 50;      // inhabited houses filled below this: Aphrodite
    std::int32_t request_days_left = 16;   // a request about to lapse: Hermes
};

}  // namespace bo::core
