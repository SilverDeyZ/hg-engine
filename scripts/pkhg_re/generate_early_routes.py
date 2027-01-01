#!/usr/bin/env python3
"""Generate scoped land encounter data, a regional dex and a pilot coverage register."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PERIODS = ("morning", "day", "night")
PLAN = json.loads((HERE / "early_routes.json").read_text())
BASELINE = json.loads((HERE / "regional_dex_baseline.json").read_text())
WEIGHTS = PLAN["weights"]
R8 = json.loads((HERE / "r8_cherrygrove.json").read_text())
R9 = json.loads((HERE / "r9_violet.json").read_text())
# R6: append further families to the existing R5 index, never renumber earlier entries.
WATER_ROCK_SOURCES = {
    "ENCDATA_T20_NEW_BARK_TOWN": ("New Bark Town", ("oldRodSlots", "goodRodSlots", "superRodSlots")),
    "ENCDATA_T21_CHERRYGROVE_CITY": ("Cherrygrove City", ("oldRodSlots", "goodRodSlots", "superRodSlots")),
    "ENCDATA_R30_ROUTE_30": ("Route 30", ("oldRodSlots", "goodRodSlots", "superRodSlots")),
    "ENCDATA_R31_ROUTE_31": ("Route 31", ("oldRodSlots", "goodRodSlots", "superRodSlots")),
    "ENCDATA_T22_VIOLET_CITY": ("Violet City", ("oldRodSlots", "goodRodSlots", "superRodSlots")),
    "ENCDATA_D42R0102_DARK_CAVE_ROUTE_31_ENTRANCE": ("Dark Cave (Route 31 entrance)", ("oldRodSlots", "goodRodSlots", "superRodSlots", "rockSmashSlots")),
    "ENCDATA_R32_ROUTE_32": ("Route 32", ("oldRodSlots", "goodRodSlots", "superRodSlots", "rockSmashSlots")),
    "ENCDATA_D24R0101_RUINS_OF_ALPH_OUTSIDE": ("Ruins of Alph", ("oldRodSlots", "goodRodSlots", "superRodSlots", "rockSmashSlots")),
    "ENCDATA_T24_CIANWOOD_CITY": ("Cianwood City", ("rockSmashSlots",)),
    "ENCDATA_D50R0101_CLIFF_CAVE": ("Cliff Cave", ("rockSmashSlots",)),
}
METHOD_NAMES = {"oldRodSlots": "Old Rod", "goodRodSlots": "Good Rod", "superRodSlots": "Super Rod", "rockSmashSlots": "Rock Smash"}

def water_rock_sources(source, sources=WATER_ROCK_SOURCES):
    """Read final configured data, retaining direct method/area provenance."""
    locations = defaultdict(list)
    blocks = dict(re.findall(r"\[(ENCDATA_\w+)\]\s*=\s*\{(.*?)(?=\n    \[ENCDATA_|\Z)", source, re.S))
    for ident, (area, methods) in sources.items():
        b = blocks[ident]
        for method in methods:
            m = re.search(r"\." + method + r"\s*=\s*\{(.*?)\n        \},", b, re.S)
            assert m, (area, method)
            mons = re.findall(r"SPECIES_([A-Z0-9_]+)", m.group(1))
            assert len(mons) == (2 if method == "rockSmashSlots" else 5), (area, method, mons)
            for mon in dict.fromkeys(mons):
                if mon != "NONE":
                    locations[mon].append({"area": area, "method": METHOD_NAMES[method]})
        if "goodRodSlots" in methods:
            n = re.search(r"\.nightFish\s*=\s*SPECIES_([A-Z0-9_]+)", b)
            if n and n.group(1) != "NONE":
                locations[n.group(1)].append({"area": area, "method": "Good/Super Rod (night)"})
    return locations


def read(p): return (ROOT / p).read_text()
def put(path, text, check):
    if check:
        assert path.read_text() == text, f"Stale generated file: {path}"
    else:
        path.write_text(text)

def data(extra_species=()):
    order = re.search(r"sPokedexSort_NationalNum\[\]\s*=\s*\{(.*?)\};", read("data/PokedexSort.c"), re.S).group(1)
    allowed = re.findall(r"SPECIES_([A-Z0-9_]+)", order)[:721]
    assert len(set(allowed)) == 721 and allowed[-1] == "VOLCANION"
    # R8 only expands the scoped Gen 6 register with three explicitly
    # approved Gen 7 families. No earlier regional index changes.
    national = re.findall(r"SPECIES_([A-Z0-9_]+)", order)
    assert set(extra_species) <= set(national)
    names = set(allowed) | set(extra_species)
    evo = defaultdict(list)
    parents = defaultdict(list)
    for species, block in re.findall(r"\[SPECIES_([A-Z0-9_]+)\]\s*=\s*\{(.*?)(?=\n    \[SPECIES_|\Z)", read("data/Evolutions.c"), re.S):
        if species not in names: continue
        for method, param, dest in re.findall(r"\{\s*(EVO_[A-Z0-9_]+),\s*([^,]+),\s*SPECIES_([A-Z0-9_]+)\s*\}", block):
            if dest not in names or method == "EVO_NONE": continue
            if dest not in [x["destination"] for x in evo[species]]:
                evo[species].append({"method": method,"parameter":param.strip(),"destination":dest})
                parents[dest].append(species)
    return names, evo, parents

def family(species, evo, parents):
    seen = set()
    result = []
    def walk(n):
        if n in seen: return
        seen.add(n)
        result.append(n)
        for e in evo[n]: walk(e["destination"])
    def root(n, trail):
        if n in trail: raise ValueError("evolution cycle")
        if not parents[n]: return [n]
        return [r for p in parents[n] for r in root(p,trail|{n})]
    for r in root(species,set()): walk(r)
    assert species in result
    return result

def generate(check):
    assert WEIGHTS == [10]*8 + [5]*4 and sum(WEIGHTS)==100
    names, evo, parents = data(R8["gen7_family_species"])
    s = read("data/Encounters.c")
    first = {}
    for route in PLAN["routes"]:
        num, ident, levels = route["route"], route["id"], route["levels"]
        assert len(levels)==12 and max(levels)<PLAN["level_cap_target"] and min(levels)>=2
        assert all(len(route[p])==12 and len(set(route[p]))==12 for p in PERIODS)
        assert all(set(route[p])==set(route["day"]) for p in PERIODS), "Pilot must be collectible at every time of day"
        for mon in route["day"]:
            assert mon in names, "Unsupported generation/species: "+mon
            first.setdefault(mon, num)
        pat = r"(\["+ident+r"\]\s*=\s*\{.*?\.landSlots\s*=\s*\{)(.*?)(\n        \},\n        \.hoennSoundSpecies)"
        found = re.search(pat,s,re.S)
        assert found,ident
        body = "\n            .levels = {\n                "+", ".join(map(str,levels))+"\n            },"
        for period in PERIODS:
            body+="\n            .species"+period.title()+" = {\n"+ "".join("                SPECIES_"+mon+",\n" for mon in route[period])+"            },"
        s=s[:found.start()]+found.group(1)+body+found.group(3)+s[found.end():]
    # Separate append-only coastal town: slot repetition deliberately yields
    # the exact 20/20/20/20/10/10 approval under the custom 10x8 + 5x4 weights.
    from collections import Counter
    slots=R8["slots"]
    assert R8["weights"]==WEIGHTS and len(slots)==len(R8["levels"])==12
    assert set(slots)<=names and min(R8["levels"])==3 and max(R8["levels"])==5
    rates=Counter()
    for mon,rate in zip(slots,WEIGHTS):rates[mon]+=rate
    assert dict(rates)==R8["approved_distribution"]
    assert slots[2:6]==[R8["radio"][0]]*2+[R8["radio"][1]]*2
    pat=r"(\["+R8["id"]+r"\]\s*=\s*\{)(.*?)(?=\n    \[ENCDATA_|\Z)"
    found=re.search(pat,s,re.S);assert found
    body=found.group(2)
    body,n=re.subn(r"\.rateWalk = \d+,",f".rateWalk = {R8['walk_rate']},",body);assert n==1
    land="\n            .levels = {\n                "+", ".join(map(str,R8["levels"]))+"\n            },"
    for period in PERIODS:
        land+="\n            .species"+period.title()+" = {\n"+"".join("                SPECIES_"+mon+",\n" for mon in slots)+"            },"
    body,n=re.subn(r"(\.landSlots\s*=\s*\{).*?(\n        \},\n        \.hoennSoundSpecies)",lambda m:m.group(1)+land+m.group(2),body,flags=re.S);assert n==1
    # Native radio replaces slots 2,3 and 4,5 unconditionally. Ensure those
    # substitutions reproduce these slots rather than produce SPECIES_NONE.
    for sound in ("hoennSoundSpecies","sinnohSoundSpecies"):
        body,n=re.subn(r"(\."+sound+r"\s*=\s*\{).*?(\n        \},)",lambda m:m.group(1)+"\n"+"".join("            SPECIES_"+mon+",\n" for mon in R8["radio"]).rstrip("\n")+m.group(2),body,flags=re.S);assert n==1
    s=s[:found.start(2)]+body+s[found.end(2):]
    violet_slots=R9["slots"]
    assert R9["weights"]==WEIGHTS and len(violet_slots)==len(R9["levels"])==12
    assert set(violet_slots)<=names and min(R9["levels"])==13 and max(R9["levels"])==16
    rates=Counter()
    for mon,rate in zip(violet_slots,WEIGHTS):rates[mon]+=rate
    assert dict(rates)==R9["approved_distribution"]
    assert violet_slots[2:6]==[R9["radio"][0]]*2+[R9["radio"][1]]*2
    pat=r"(\["+R9["id"]+r"\]\s*=\s*\{)(.*?)(?=\n    \[ENCDATA_|\Z)"
    found=re.search(pat,s,re.S);assert found
    body=found.group(2)
    body,n=re.subn(r"\.rateWalk = \d+,",f".rateWalk = {R9['walk_rate']},",body);assert n==1
    land="\n            .levels = {\n                "+", ".join(map(str,R9["levels"]))+"\n            },"
    for period in PERIODS:
        land+="\n            .species"+period.title()+" = {\n"+"".join("                SPECIES_"+mon+",\n" for mon in violet_slots)+"            },"
    body,n=re.subn(r"(\.landSlots\s*=\s*\{).*?(\n        \},\n        \.hoennSoundSpecies)",lambda m:m.group(1)+land+m.group(2),body,flags=re.S);assert n==1
    # Native radio replaces slots 2,3 and 4,5 unconditionally. Ensure those
    # substitutions reproduce these slots rather than produce SPECIES_NONE.
    for sound in ("hoennSoundSpecies","sinnohSoundSpecies"):
        body,n=re.subn(r"(\."+sound+r"\s*=\s*\{).*?(\n        \},)",lambda m:m.group(1)+"\n"+"".join("            SPECIES_"+mon+",\n" for mon in R9["radio"]).rstrip("\n")+m.group(2),body,flags=re.S);assert n==1
    s=s[:found.start(2)]+body+s[found.end(2):]
    put(ROOT/"data/Encounters.c",s,check)
    dex=[]
    registry={}
    for mon in PLAN.get("starters", []):
        assert mon in names
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            registry[member]={"family_first_pilot_route":"New Bark Town (starter choice)","direct_pilot_route":None,"family":f,"evolutions":evo[member]}
    for mon, route in first.items():
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            if member not in registry:
                registry[member]={"family_first_pilot_route":route,"direct_pilot_route":first.get(member),"family":f,"evolutions":evo[member]}
    for mon in BASELINE:
        if mon not in dex: dex.append(mon)
    # The initial order above remains stable. New fishing and Rock Smash families are appended.
    extra = water_rock_sources(s)
    for mon, locs in extra.items():
        assert mon in names, ("R6 species outside regional scope", mon)
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            if member not in registry:
                registry[member]={"family_first_pilot_route":locs[0]["area"],"direct_pilot_route":None,"family":f,"evolutions":evo[member]}
    for mon, locs in extra.items():
        registry[mon]["additional_direct_sources"]=locs
    # Every later revision is a second append pass: R6 indices do not move
    # even when a later source adds a method for a species already listed.
    r7_plan = json.loads((HERE / "r7_registry_sources.json").read_text())
    later = water_rock_sources(s, {
        ident: (v["area"], tuple(v["methods"])) for ident, v in r7_plan["encounters"].items()
    })
    for mon, locs in r7_plan["statics"].items():
        later[mon].extend(locs)
    for mon, locs in later.items():
        assert mon in names, ("R7 species outside regional scope", mon)
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            if member not in registry:
                registry[member]={"family_first_pilot_route":locs[0]["area"],"direct_pilot_route":None,"family":f,"evolutions":evo[member]}
        registry[mon].setdefault("additional_direct_sources",[]).extend(locs)
    for mon in dict.fromkeys(slots):
        loc={"area":"Cherrygrove City","method":"Grass"}
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            if member not in registry:
                registry[member]={"family_first_pilot_route":"Cherrygrove City","direct_pilot_route":None,"family":f,"evolutions":evo[member]}
        registry[mon].setdefault("additional_direct_sources",[]).append(loc)
    # R9: after *all* R8 families, append newly available Violet urban families.
    for mon in dict.fromkeys(violet_slots):
        loc={"area":"Violet City","method":"Grass"}
        f=family(mon,evo,parents)
        for member in f:
            if member not in dex: dex.append(member)
            if member not in registry:
                registry[member]={"family_first_pilot_route":"Violet City","direct_pilot_route":None,"family":f,"evolutions":evo[member]}
        registry[mon].setdefault("additional_direct_sources",[]).append(loc)
    assert len(dex)==len(set(dex)) and set(BASELINE)<=set(dex)
    text = '''#ifdef POKEDEX_DATAGEN
#include "../include/pokedex_archive_data.h"
#else
#include "../include/types.h"
#include "../include/config.h"
#endif
#include "../include/constants/species.h"

// Generated by scripts/pkhg_re/generate_early_routes.py from the pilot register.
// Hoenn starters lead the dex; original non-pilot entries are retained after early families.
const u16 RegionalDex[] =
{
'''
    for i,mon in enumerate(dex,1): text+=f"    [SPECIES_{mon}] = {i},\n"
    text+="};\n"
    put(ROOT/"data/RegionalDex.c",text,check)
    report={"note":"Chapter 1 land tables plus R6 fishing/Rock Smash, R7 exploration, R8 Cherrygrove coastal grass and R9 Violet City urban grass. Hoenn starter families are listed first; the player receives just one. Existing R8 dex numbers are preserved; new urban families are appended. Family access is not proof that evolution conditions are already available.","regional_dex_entries":len(dex),"land_direct_species":len(set(first)|set(slots)|set(violet_slots)),"direct_species":len(set(first)|set(extra)|set(later)|set(slots)|set(violet_slots)),"family_species":len(registry),"entries":registry}
    put(HERE/"early_registry.json",json.dumps(report,indent=2,ensure_ascii=False)+"\n",check)
    print(f"{len(PLAN['routes'])} areas; {len(first)} direct species; {len(registry)} family species; regional dex: {len(dex)} entries.")
    for r in PLAN["routes"]:
        print(f"Route {r['route']}: levels {min(r['levels'])}-{max(r['levels'])}, 12 species per period")
    return dex
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    generate(parser.parse_args().check)
