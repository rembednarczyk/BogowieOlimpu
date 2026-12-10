// Gate of the demo of the Atlantean wonders (tools/make_demo_atlantis_wonders.py; docs/PRAKTYKI.md ch. 4): the
// autopilot builds the city of the expansion's gods and then every monument of the expansion (P:26-28, L-128),
// so every building with a model stands in a demo (owner, 2026-12-10). BO_DEMO_LOG=1 prints a line every half year.
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>

#include "bo/core/build_order.h"
#include "bo/core/scenario.h"
#include "bo/core/simulation.h"
#include "demo_probes.h"
#include "doctest/doctest.h"
#include "helpers.h"

using namespace bo::core;
using bo::test::read_text;

namespace {

constexpr const char* kWonders[] = {
    "pyramid_of_the_pantheon", "observatory_kosmika", "pyramid_majestic", "altar_of_olympus", "temple_of_olympus",
    "museum_atlantika", "monument_to_the_sky_grand", "shrine_major", "pyramid_great", "monument_to_the_sky_standard",
    "shrine_standard", "pyramid_standard", "monument_to_the_sky_small", "shrine_minor",
};

}  // namespace

TEST_CASE("demo gate: Atlantean wonders, the autopilot builds every monument of the expansion") {
    std::string error;
    auto cfg = parse_scenario(read_text(std::string(BO_DATA_DIR) + "/../scenarios/demo_atlantis_wonders.json"), error);
    REQUIRE_MESSAGE(cfg, error);
    auto order = parse_build_order(read_text(std::string(BO_DATA_DIR) + "/../scenarios/demo_atlantis_wonders_build.json"), error);
    REQUIRE_MESSAGE(order, error);
    Simulation sim(bo::test::catalog(), *cfg);
    REQUIRE(sim.setup_error().empty());
    CHECK(sim.state().city.atlantean);
    const bool log = std::getenv("BO_DEMO_LOG") != nullptr;
    std::vector<std::string> refused;
    std::set<std::string> done;
    bool black_marble = false;
    const char* years = std::getenv("BO_DEMO_YEARS");
    const std::uint64_t cap = (years != nullptr ? std::strtoull(years, nullptr, 10) : 12) * kDaysPerMonth * kMonthsPerYear;
    for (std::uint64_t day = 0; day < cap; ++day) {
        for (const auto& c : due_commands(*order, sim, day)) {
            sim.issue(c);
        }
        sim.run_days(1);
        for (const auto& e : sim.drain_events()) {
            if (const auto* r = std::get_if<CommandRejected>(&e.event)) {
                refused.push_back(std::to_string(day) + ": " + r->reason_key);
            }
        }
        const WorldState& st = sim.state();
        for (const auto& [id, b] : st.city.buildings.items) {
            if (b.sanctuary && b.sanctuary->complete) {
                done.insert(b.type);
            }
            if (b.storage) {  // no caravan sells it here: only the yard's (P:9)
                const auto k = b.storage->loads.find("black_marble");
                black_marble = black_marble || (k != b.storage->loads.end() && k->second > 0);
            }
        }
        if (log && day % 96 == 95) {
            std::printf("day %llu: pop %u treasury %lld workers %u/%u |", static_cast<unsigned long long>(day),
                        city_population(st.city), static_cast<long long>(st.finance.treasury), st.labour.employed,
                        st.labour.workforce);
            for (const auto& [id, b] : st.city.buildings.items) {
                if (b.sanctuary && !b.sanctuary->complete) {
                    std::printf(" %s%s", b.type.c_str(), b.road_access ? "" : "(no road)");
                    for (const auto& [g, n] : b.sanctuary->needed) {
                        std::printf(" %s:%u", g.c_str(), n);
                    }
                }
                if (b.storage && !b.storage->loads.empty() && b.type != "granary") {
                    std::printf(" [");
                    for (const auto& [g, n] : b.storage->loads) {
                        std::printf(" %s:%u", g.c_str(), n);
                    }
                    std::printf("]");
                }
            }
            std::printf("\n");
        }
        if (st.scenario.won && black_marble) {
            break;
        }
    }
    for (const auto& r : refused) {
        MESSAGE("refused: " << r);
    }
    CHECK(refused.empty());
    CHECK(sim.state().scenario.won);
    CHECK_MESSAGE(black_marble, "the black marble yard never cut a block");
    for (const char* w : kWonders) {
        CHECK_MESSAGE(done.count(w) == 1, "the wonders demo never finished: " << std::string(w));
    }
    for (const auto& c : bo::test::demo::cut_off(sim)) {
        MESSAGE("cut off from the land entry: " << c);  // B-021
    }
    CHECK(bo::test::demo::cut_off(sim).empty());
}
