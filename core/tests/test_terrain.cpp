// Terrain height (L-099, S-009, S-005): levels, ramps, cliffs in movement, roads and construction.
#include "bo/core/city.h"
#include "bo/core/path.h"
#include "doctest/doctest.h"
#include "helpers.h"

using namespace bo::core;

namespace {

// Lower level on the left (x < 5), one level higher on the right; a ramp at (4, 2) leads up to the east.
CityState plateau(bool roads) {
    std::string err;
    CityState c;
    std::vector<std::string> rows(5, std::string(10, '.'));
    rows[2] = roads ? "====>=====" : "....>.....";
    const std::vector<std::string> heights(5, "0000011111");
    c.map = *parse_text_map(rows, err, heights);
    c.map.at({4, 2}).road = roads;  // a road dragged over a ramp becomes stairs (S-005)
    update_roads(c);
    return c;
}

}  // namespace

TEST_CASE("steps: same level, up and down a ramp; cliffs and the ramp's sides block") {
    const auto c = plateau(false);
    const TileMap& m = c.map;
    CHECK(m.can_step({0, 0}, Dir::East));
    CHECK_FALSE(m.can_step({4, 0}, Dir::East));  // cliff
    CHECK(m.can_step({4, 2}, Dir::East));        // up the ramp
    CHECK(m.can_step({5, 2}, Dir::West));        // down the ramp
    CHECK(m.can_step({3, 2}, Dir::East));        // onto the ramp from its own level
    CHECK_FALSE(m.can_step({5, 1}, Dir::West));  // the upper level does not reach the ramp's side
}

TEST_CASE("roads over a ramp become one network; without the ramp the cliff splits them (S-005)") {
    auto c = plateau(true);
    CHECK(c.map.at({0, 2}).road_network == c.map.at({9, 2}).road_network);
    const auto p = find_path(c, {{0, 2}, {9, 2}, PathMode::Road});
    REQUIRE(p);
    CHECK(p->size() == 9);
    std::string err;
    CityState flat_cliff;
    flat_cliff.map = *parse_text_map({"=========="}, err, {"0000011111"});
    update_roads(flat_cliff);
    CHECK(flat_cliff.map.at({0, 0}).road_network != flat_cliff.map.at({9, 0}).road_network);
    CHECK_FALSE(find_path(flat_cliff, {{0, 0}, {9, 0}, PathMode::Road}));
}

TEST_CASE("buildings stand on one level and not on ramps (assumption, L-099)") {
    const auto& cat = bo::test::catalog();
    auto c = plateau(false);
    CHECK(place_building(c, cat, Difficulty::Hero, "fountain", {4, 0}).reason == "build.uneven_ground");
    CHECK(place_building(c, cat, Difficulty::Hero, "fountain", {3, 2}).reason == "build.uneven_ground");
    CHECK(place_building(c, cat, Difficulty::Hero, "fountain", {6, 0}).ok());
    CHECK(place_road(c, cat, Difficulty::Hero, {4, 2}).ok());  // roads may run over ramps (stairs)
}

TEST_CASE("road access does not reach across a cliff") {
    std::string err;
    CityState c;
    c.map = *parse_text_map({"..=", "..=", "..."}, err, {"001", "001", "000"});
    update_roads(c);
    CHECK_FALSE(find_road_access(c, {0, 0}, 2, 2));
    c.map.at({2, 2}).road = true;  // same level, south-east corner is not on the perimeter edges
    c.map.at({1, 2}).road = true;
    update_roads(c);
    CHECK(*find_road_access(c, {0, 0}, 2, 2) == TilePos{1, 2});
}

namespace {

// A half slope (S-009: one level over two tiles) on row 2: its lower half at (3, 2), its upper half at (4, 2),
// both at level 0, rising to the east onto level 1 (x >= 5).
CityState half_slope(bool roads) {
    std::string err;
    CityState c;
    std::vector<std::string> rows(5, std::string(10, '.'));
    rows[2] = roads ? "===26=====" : "...26.....";
    const std::vector<std::string> heights(5, "0000011111");
    auto m = parse_text_map(rows, err, heights);
    REQUIRE_MESSAGE(m, err);
    c.map = *m;
    c.map.at({3, 2}).road = roads;  // a road over the half slope (as over a ramp, S-005)
    c.map.at({4, 2}).road = roads;
    update_roads(c);
    return c;
}

}  // namespace

TEST_CASE("half slope (S-009, L-099): one level over two tiles, walked and built over like a ramp") {
    const auto c = half_slope(false);
    const TileMap& m = c.map;
    CHECK(m.at({3, 2}).ramp == 6);   // lower half rising east
    CHECK(m.at({4, 2}).ramp == 10);  // upper half
    CHECK(m.can_step({2, 2}, Dir::East));        // onto the lower half from its level
    CHECK(m.can_step({3, 2}, Dir::East));        // lower half to upper half
    CHECK(m.can_step({4, 2}, Dir::East));        // up off the upper half
    CHECK(m.can_step({5, 2}, Dir::West));        // and down onto it
    CHECK(m.can_step({3, 2}, Dir::West));         // back off the low side: the same level
    CHECK_FALSE(m.can_step({5, 1}, Dir::West));  // the upper level does not reach the slope's side
    CHECK_FALSE(m.can_step({5, 3}, Dir::West));
    // Roads over it join the two levels; buildings do not stand on it.
    auto r = half_slope(true);
    CHECK(r.map.at({0, 2}).road_network == r.map.at({9, 2}).road_network);
    const auto p = find_path(r, {{0, 2}, {9, 2}, PathMode::Road});
    REQUIRE(p);
    CHECK(p->size() == 9);
    const auto& cat = bo::test::catalog();
    auto b = half_slope(false);
    CHECK(place_building(b, cat, Difficulty::Hero, "fountain", {3, 1}).reason == "build.uneven_ground");
    CHECK(place_building(b, cat, Difficulty::Hero, "fountain", {2, 2}).reason == "build.uneven_ground");
    CHECK(place_road(b, cat, Difficulty::Hero, {3, 2}).ok());
}

TEST_CASE("a half slope comes in pairs: an unpaired half is a map error") {
    std::string err;
    CHECK_FALSE(parse_text_map({"..2..."}, err, {"000011"}));
    CHECK(err == "map.half_slope_unpaired");
    CHECK_FALSE(parse_text_map({"..6..."}, err, {"000011"}));
    CHECK_FALSE(parse_text_map({"..27.."}, err, {"000011"}));  // upper half rising the other way
    CHECK_FALSE(parse_text_map({"..26.."}, err, {"000111"}));  // its halves on two levels
    CHECK(parse_text_map({"..26.."}, err, {"000011"}));
}
