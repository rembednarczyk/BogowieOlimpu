// World commands of the Simulation (D4: gifts, requests, help, armies abroad; Z:167-178) and placing a building
// with its conditions (hero's hall, earned monuments, shrines), apart from simulation.cpp for its size.
#include <algorithm>

#include "bo/core/military.h"
#include "bo/core/monsters.h"
#include "bo/core/oracle.h"
#include "bo/core/sanctuary.h"
#include "bo/core/scenario.h"
#include "bo/core/simulation.h"
#include "bo/core/world.h"

namespace bo::core {

// PlaceBuilding: a hall only for a hero needed (Z:130), a commemorative monument only once earned (Z:155), a
// shrine only for a god with a sanctuary in the city (P:28, R-024); the monument's kind or the shrine's god is
// kept in the building for its model (v52, v53).
void Simulation::apply_place(const PlaceBuilding& c, std::uint32_t index) {
    CityState& city = state_.city;
    if (c.type == "heros_hall" && !hero_needed(state_)) {
        emit(CommandRejected{index, "build.no_hero_needed"});
        return;
    }
    auto& earned = state_.scenario.monuments;
    const auto monument = std::find_if(earned.begin(), earned.end(), [](const auto& kv) { return kv.second > 0; });
    if (c.type == "commemorative_monument" && monument == earned.end()) {
        emit(CommandRejected{index, "build.no_monument_earned"});
        return;
    }
    const auto bt = catalog_.buildings.find(c.type);
    const bool for_god = bt != catalog_.buildings.end() && bt->second.for_god;
    if (for_god) {
        const auto gods = shrine_gods(city, catalog_);
        if (std::find(gods.begin(), gods.end(), c.god) == gods.end()) {
            emit(CommandRejected{index, gods.empty() ? "build.shrine_no_sanctuary" : "build.shrine_bad_god"});
            return;
        }
    }
    const auto before = city.buildings.next_id;
    apply_build(place_building(city, catalog_, state_.difficulty, c.type, {c.x, c.y}, c.rotation), index, {c.x, c.y}, false);
    if (city.buildings.next_id == before) {
        return;
    }
    if (c.type == "commemorative_monument") {
        city.buildings.items.at(before).monument = monument->first;
        --monument->second;
    } else if (for_god) {
        city.buildings.items.at(before).monument = c.god;
    }
}

// World commands (D4): gifts, requests, armies abroad.
void Simulation::apply_world_command(const Command& command, std::uint32_t index) {
    std::string err;
    if (const auto* o = std::get_if<ConsultOracle>(&command)) {  // Z:124 (here for simulation.cpp's size)
        OracleSpoke spoke;
        err = consult_oracle(state_, catalog_, o->building, spoke);
        if (err.empty()) {
            emit(spoke);
        }
    } else if (const auto* g = std::get_if<GiftToCity>(&command)) {
        err = give_gift(state_, catalog_, g->city, g->good, g->amount);
    } else if (const auto* r = std::get_if<RequestFromCity>(&command)) {
        err = request_from_city(state_, catalog_, r->city, r->good);
    } else if (const auto* h = std::get_if<RequestMilitaryHelp>(&command)) {
        CombatEvents ev;
        err = request_military_help(state_, catalog_, h->city, h->strike, h->target, ev.spawned);
        emit_combat(ev);
        if (err.empty()) {
            emit(MilitaryHelpGiven{h->city, h->strike});
        }
    } else if (const auto* d = std::get_if<DispatchArmy>(&command)) {
        err = dispatch_army(state_, catalog_, d->city, d->raid, d->good, d->companies, d->ships);
    } else if (const auto* f = std::get_if<FulfillRequest>(&command)) {
        const auto city = f->request < state_.scenario.requests.size() ? state_.scenario.requests[f->request].city : 0U;
        err = fulfill_request(state_, catalog_, f->request);
        if (err.empty()) {
            emit(RequestClosed{city, true});
        }
    }
    if (!err.empty()) {
        emit(CommandRejected{index, err});
    }
}

}  // namespace bo::core
