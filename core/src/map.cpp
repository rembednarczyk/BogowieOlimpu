#include "bo/core/map.h"

namespace bo::core {
namespace {

struct TerrainInfo {
    std::string_view id;
    bool buildable;
    bool walkable;
    char symbol;
};

constexpr std::array<TerrainInfo, static_cast<std::size_t>(Terrain::Count)> kTerrain = {{
    {"grassland", true, true, '.'},
    {"meadow", true, true, ','},
    {"forest", false, false, 'T'},
    {"marsh", false, true, 'm'},
    {"beach", false, true, 'b'},
    {"rock", false, false, '#'},
    {"copper_ore_rock", false, false, 'c'},
    {"silver_ore_rock", false, false, 's'},
    {"marble_quarry", false, false, 'q'},
    {"water", false, false, '~'},
    {"orichalc_ore_rock", false, false, 'o'},
    {"black_marble_quarry", false, false, 'k'},
}};

}  // namespace

std::string_view terrain_id(Terrain t) { return kTerrain[static_cast<std::size_t>(t)].id; }
bool terrain_buildable(Terrain t) { return kTerrain[static_cast<std::size_t>(t)].buildable; }
bool terrain_walkable(Terrain t) { return kTerrain[static_cast<std::size_t>(t)].walkable; }

void TileMap::generate_random_bytes(Pcg32& rng) {
    for (auto& t : tiles_) {
        t.random_byte = static_cast<std::uint8_t>(rng.next_u32() & 0xFFU);
    }
}

std::optional<TileMap> parse_text_map(const std::vector<std::string>& rows, std::string& error,
                                      const std::vector<std::string>& elevation) {
    if (rows.empty() || rows.front().empty()) {
        error = "map.empty";
        return std::nullopt;
    }
    const auto width = static_cast<std::int32_t>(rows.front().size());
    TileMap map(width, static_cast<std::int32_t>(rows.size()));
    for (std::size_t y = 0; y < rows.size(); ++y) {
        if (static_cast<std::int32_t>(rows[y].size()) != width) {
            error = "map.ragged_row";
            return std::nullopt;
        }
        for (std::size_t x = 0; x < rows[y].size(); ++x) {
            Tile& tile = map.at({static_cast<std::int32_t>(x), static_cast<std::int32_t>(y)});
            const char c = rows[y][x];
            if (c == 'E' || c == 'S') {
                tile.terrain = c == 'E' ? Terrain::Grassland : Terrain::Water;
                tile.road = c == 'E';
                tile.feature = static_cast<std::uint8_t>(c == 'E' ? TileFeature::LandEntry : TileFeature::SeaEntry);
                continue;
            }
            if (c == 'w' || c == 'i' || c == 'M') {
                tile.terrain = Terrain::Grassland;
                tile.feature = static_cast<std::uint8_t>(c == 'w'   ? TileFeature::WolfSpawn
                                                         : c == 'i' ? TileFeature::InvasionPoint
                                                                    : TileFeature::MonsterPoint);
                continue;
            }
            const std::string_view kFeatures = "hdfu";
            if (kFeatures.find(c) != std::string_view::npos) {
                const auto f = kFeatures.find(c);
                tile.terrain = f < 2 ? Terrain::Grassland : Terrain::Water;
                tile.feature = static_cast<std::uint8_t>(f + 1);
                continue;
            }
            const std::string_view kRamps = "^>v<";
            if (kRamps.find(c) != std::string_view::npos) {
                tile.terrain = Terrain::Grassland;
                tile.ramp = static_cast<std::uint8_t>(kRamps.find(c) + 1);
                continue;
            }
            const std::string_view kHalf = "12345678";  // half slopes (S-009): lower halves N E S W, then upper
            if (kHalf.find(c) != std::string_view::npos) {
                tile.terrain = Terrain::Grassland;
                tile.ramp = static_cast<std::uint8_t>(kHalf.find(c) + 5);
                continue;
            }
            if (c == '=' || c == 'x') {
                tile.terrain = Terrain::Grassland;
                tile.road = true;
                tile.roadblock = c == 'x';
                continue;
            }
            bool found = false;
            for (std::size_t i = 0; i < kTerrain.size(); ++i) {
                if (kTerrain[i].symbol == c) {
                    tile.terrain = static_cast<Terrain>(i);
                    found = true;
                    break;
                }
            }
            if (!found) {
                error = std::string("map.unknown_symbol:") + c;
                return std::nullopt;
            }
        }
    }
    if (!elevation.empty()) {
        if (elevation.size() != rows.size()) {
            error = "map.elevation_size";
            return std::nullopt;
        }
        for (std::size_t y = 0; y < elevation.size(); ++y) {
            if (elevation[y].size() != rows[y].size()) {
                error = "map.elevation_size";
                return std::nullopt;
            }
            for (std::size_t x = 0; x < elevation[y].size(); ++x) {
                const char c = elevation[y][x];
                const int v = c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1;
                if (v < 0) {
                    error = std::string("map.bad_elevation:") + c;
                    return std::nullopt;
                }
                map.at({static_cast<std::int32_t>(x), static_cast<std::int32_t>(y)}).elevation = static_cast<std::uint8_t>(v);
            }
        }
    }
    // A half slope comes in pairs (S-009): every lower half has its upper half next to it the way it rises, at
    // its level, rising the same way, and every upper half its lower half behind it.
    for (std::int32_t y = 0; y < map.height(); ++y) {
        for (std::int32_t x = 0; x < map.width(); ++x) {
            const Tile& t = map.at({x, y});
            if (t.ramp < 5) {
                continue;
            }
            const bool lower = t.ramp < 9;
            const auto d = static_cast<Dir>(t.ramp - (lower ? 5 : 9));
            const TilePos other = step({x, y}, lower ? d : opposite(d));
            if (!map.in_bounds(other) || map.at(other).ramp != (lower ? t.ramp + 4 : t.ramp - 4) ||
                map.at(other).elevation != t.elevation) {
                error = "map.half_slope_unpaired";
                return std::nullopt;
            }
        }
    }
    return map;
}

}  // namespace bo::core
