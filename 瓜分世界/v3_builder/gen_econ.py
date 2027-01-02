"""1938 economy: pops, literacy and wealth, buildings (with private owners), market balance, land and
resources, military plan, tax / wage levels and treasuries. Data: data/econ_*.json. Replaces the pop and
building output of gen_states_pops_econ (its history/states writer is still used).

Model in one paragraph: every market (overlord plus subjects) gets the buildings its estimated demand
needs (pop needs at the target standard of living, building inputs, army and fleet upkeep), placed in the
member countries by manufacturing share, industry mix, resources and land; whoever has no wage job is a
peasant, and arable_land is raised until the subsistence farms can hold them.
"""
import collections
import glob
import json
import math
import os
import re

import guafen_config as cfg
import genlib
import catalog
import state_assignments as sa
import gen_states_pops_econ as base
import gen_politics as politics
import econ_defs
import econ_pops
import econ_world
from genlib import words, get

REPLACES = ("gen_states_pops_econ",)


def main():
    own = json.load(open(os.path.join(cfg.WORK_DIR, "ownership.json"), encoding="utf-8"))
    base.write_states(own, sa.load_mod_state_regions())

    defs = econ_defs.Defs()
    states, countries, resources = econ_pops.load_tables()
    pop = econ_pops.reconcile(own, states)
    text, blocks = econ_pops.write_pops(defs, own, states, pop)
    genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "common", "history", "pops", "00_guafen_pops.txt"), text)
    print(f"Wrote 00_guafen_pops.txt ({blocks} pop groups, world pop {sum(pop.values()) / 1e9:.3f}B)")

    world = econ_world.World(defs, own, states, countries, resources, pop)
    world.plan_military()
    world.build_economy()
    world.settle_budgets()
    world.settle_land()
    world.write()
    world.report()


if __name__ == "__main__":
    main()
