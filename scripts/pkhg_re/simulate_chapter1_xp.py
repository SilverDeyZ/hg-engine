"""Estimate First Flight's pre-Falkner XP from actual hg-engine data.

This models the scaled integer calculation in Task_DistributeExp_Extend,
before downstream vanilla trainer/item/trade multipliers. No Exp Share,
no evolution (base stats irrelevant to XP), no wild encounter XP.
A team of 3/4/6 with medium-fast growth is a comparison benchmark, not a
claim about actual play. Individual opponents are assigned to the lowest
level/XP party member, assuming one participant per KO. The starter begins
at level 5, captures at level 4, rival XP goes to starter before capture.
Wild Pidgey Lv2 vs Treecko Lv5 yielded 10 XP, matching gain().
Silver Torchic Lv5 vs Treecko Lv5 yielded 93 XP (62 * 1.5), confirming
the trainer multiplier for that fight. Use the 1.5x scenario as the
calibrated ordinary-trainer benchmark; Audino still requires measurement.
The 1x scenario remains a sensitivity comparison. Audino bouts bring
everyone to cap.
"""
import json
import re
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
YIELD = {species: int(xp) for species, xp in re.findall(
    r"\[SPECIES_(\w+)\s*\]\s*=\s*(\d+)",
    (ROOT / "data/BaseExperienceTable.c").read_text())}
TRAINERS = {t["id"]: t for t in json.loads(
    (ROOT / "scripts/pkhg_re/chapter1_trainers.json").read_text())["trainers"]}
# Main path encounter order; some trainers optional in a real playthrough.
MAIN = [8, 47, 249, 4, 51, 43, 52, 53, 55, 54, 290, 29, 50]
CAP = 15


def level(xp):
    return max(i for i in range(1, CAP + 1) if i**3 <= xp)


def gain(species, enemy_level, player_level):
    l = enemy_level
    top = (2*l+10)**2 * isqrt(2*l+10)
    bottom = (l+player_level+10)**2 * isqrt(l+player_level+10)
    return max(1, (YIELD[species]*l//5)*top//bottom)


def simulate(team_size, multiplier_num, multiplier_den):
    starter = 5**3
    def grant(xp, species, enemy_level):
        return min(CAP**3, xp + gain(species, enemy_level, level(xp))
                   * multiplier_num // multiplier_den)
    starter = grant(starter, "TORCHIC", 5)
    party = [starter] + [4**3]*(team_size-1)
    for tid in MAIN:
        for enemy in TRAINERS[tid]["party"]:
            idx = min(range(team_size), key=lambda i: party[i])
            party[idx] = grant(party[idx], enemy["species"], enemy["level"])
    before = [level(x) for x in party]
    xp_before = party[:]
    bouts = 0
    while min(party) < CAP**3:
        idx = min(range(team_size), key=lambda i: party[i])
        party[idx] = grant(party[idx], "AUDINO", 10)
        bouts += 1
    return {"team_size": team_size,
            "downstream_multiplier": multiplier_num/multiplier_den,
            "pre_falkner_levels": before, "pre_falkner_xp": xp_before,
            "audino_bouts_to_full_cap": bouts}


if __name__ == "__main__":
    assert gain("PIDGEY", 2, 5) == 10
    assert gain("TORCHIC", 5, 5) * 3 // 2 == 93
    assert gain("AUDINO", 10, 10) == 780
    assert gain("AUDINO", 10, 5) > gain("AUDINO", 10, 14)
    for n in (3, 4, 6):
        for num, den in ((1, 1), (3, 2)):
            print(json.dumps(simulate(n, num, den)))
