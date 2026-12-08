#!/usr/bin/env python3
"""Checks a combat balance sheet for numbers that contradict each other.

Usage: budget_check.py <sheet.json>

The sheet (format in ../references/sheet.md) names an anchor kit entry, the enemies and
their tiers, each tier's time-to-kill budget, the player's health, mitigation and healing,
the threats and their time-to-die budgets, the kit's frames, and optional growth curves.
The script derives DPS, TTK, TTD, cost per time unit and frame shares from the raw
numbers, then compares each with its budget.

Exit 0: every derived number sits inside its budget.
Exit 1: at least one violation, each printed on a line starting with FAIL.
Exit 2: the sheet can't be read or breaks a rule of the format.
"""

import json
import math
import sys

RULES = ("hits_times_cycle", "first_hit_free")
# Float error in a scaled hit can put HP / damage a hair above a whole number, and ceil
# would then count one hit too many.
EPSILON = 1e-9


class SheetError(Exception):
    pass


def need(obj, key, where):
    if not isinstance(obj, dict):
        raise SheetError(f"{where}: expected an object")
    if key not in obj:
        raise SheetError(f"{where}: missing '{key}'")
    return obj[key]


def number(value, where, minimum=None, above=None):
    """A finite number, at or above minimum, or strictly above above."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise SheetError(f"{where}: expected a finite number, got {value!r}")
    if minimum is not None and value < minimum:
        raise SheetError(f"{where}: must be {minimum:g} or more")
    if above is not None and value <= above:
        raise SheetError(f"{where}: must be above {above:g}")
    return float(value)


def items(value, where):
    if not isinstance(value, list):
        raise SheetError(f"{where}: expected a list")
    return value


def band(value, where):
    if not (isinstance(value, list) and len(value) == 2):
        raise SheetError(f"{where}: a band is [low, high] with low <= high")
    low, high = number(value[0], where), number(value[1], where)
    if low > high:
        raise SheetError(f"{where}: a band is [low, high] with low <= high")
    return low, high


def inside(value, low_high):
    return low_high[0] <= value <= low_high[1]


def off_frame(got, target, tolerance):
    # Relative to the target, except at a share of 0 (a support frame), where the
    # tolerance is absolute: otherwise any chip damage would fail it.
    allowed = tolerance if target == 0 else target * tolerance
    return abs(got - target) > allowed


class Entry:
    """One weapon, skill or attack, with its numbers per hit and per cycle."""

    def __init__(self, raw):
        self.name = need(raw, "name", "kit entry")
        where = f"kit '{self.name}'"
        # 0 is a support entry. Only the anchor is a divisor, and check() refuses 0 there.
        self.damage = number(need(raw, "damage", where), f"{where} damage", minimum=0)
        self.cycle = number(need(raw, "cycle", where), f"{where} cycle", above=0)
        hits = raw.get("hits_per_cycle", 1)
        if isinstance(hits, bool) or not isinstance(hits, int) or hits < 1:
            raise SheetError(f"{where} hits_per_cycle: expected a whole number, 1 or more")
        self.hits = hits
        self.targets = number(raw.get("targets", 1), f"{where} targets", above=0)
        self.cost = number(raw.get("cost", 0), f"{where} cost", minimum=0)
        self.frame = raw.get("frame")
        crit = number(raw.get("crit_chance", 0), f"{where} crit_chance", minimum=0)
        multiplier = number(raw.get("crit_multiplier", 1), f"{where} crit_multiplier", minimum=1)
        # The clamp matters here, in an expected value. A Random() < chance roll needs
        # none: a chance of 1.4 succeeds every time either way.
        self.expected_hit = self.damage * (1 + min(crit, 1.0) * (multiplier - 1))

    def dps(self):
        return self.expected_hit * self.hits / self.cycle

    def effective_dps(self):
        return self.dps() * self.targets

    def cost_rate(self):
        return self.cost * self.hits / self.cycle

    def ttk(self, hp, rule):
        # Uses the hit without crits, so the TTK is the one the player can count on.
        hits_needed = math.ceil(hp / self.damage - EPSILON)
        cycles = math.ceil(hits_needed / self.hits)
        if rule == "first_hit_free":
            return (cycles - 1) * self.cycle
        return cycles * self.cycle


def check(sheet):
    out, fails = [], []
    if not isinstance(sheet, dict):
        raise SheetError("the sheet must be a JSON object")
    unit = sheet.get("unit", "s")
    rule = sheet.get("ttk_rule", "hits_times_cycle")
    if rule not in RULES:
        raise SheetError(f"ttk_rule must be one of {RULES}")

    raw_kit = need(sheet, "kit", "sheet")
    if not isinstance(raw_kit, list) or not raw_kit:
        raise SheetError("kit: expected a list with at least one entry")
    kit = {}
    for raw in raw_kit:
        entry = Entry(raw)
        if entry.name in kit:
            raise SheetError(f"kit: two entries are named '{entry.name}'")
        kit[entry.name] = entry
    anchor_name = need(sheet, "anchor", "sheet")
    if anchor_name not in kit:
        raise SheetError(f"anchor '{anchor_name}' is not in the kit")
    anchor = kit[anchor_name]
    if anchor.damage <= 0:
        raise SheetError(f"anchor '{anchor_name}' damage: must be above 0")
    tiers = sheet.get("tiers", {})
    frames = sheet.get("frames", {})
    if not isinstance(tiers, dict) or not isinstance(frames, dict):
        raise SheetError("tiers and frames: expected objects")

    out.append(f"anchor {anchor.name}: {anchor.dps():.1f} DPS per {unit}")
    for enemy in items(sheet.get("enemies", []), "enemies"):
        name = need(enemy, "name", "enemy")
        hp = number(need(enemy, "hp", f"enemy '{name}'"), f"enemy '{name}' hp", above=0)
        tier = enemy.get("tier")
        ttk = anchor.ttk(hp, rule)
        line = f"  {name} ({hp:g} HP): anchor TTK {ttk:.2f} {unit}"
        if tier is None:
            fails.append(f"{name}: no tier, so its TTK has no budget to check")
        else:
            if tier not in tiers:
                raise SheetError(f"enemy '{name}': tier '{tier}' has no budget")
            budget = band(need(tiers[tier], "ttk", f"tier '{tier}'"), f"tier '{tier}'")
            line += f", {tier} budget {budget[0]:g}-{budget[1]:g}"
            if not inside(ttk, budget):
                fails.append(f"{name}: anchor TTK {ttk:.2f} {unit} is outside the {tier} budget {budget[0]:g}-{budget[1]:g}")
        out.append(line)

    for entry in kit.values():
        share = entry.dps() / anchor.dps()
        line = (f"kit {entry.name}: {entry.dps():.1f} DPS, share {share:.2f}, "
                f"effective {entry.effective_dps() / anchor.dps():.2f} at {entry.targets:g} targets, "
                f"cost {entry.cost_rate():.2f} per {unit}")
        out.append(line)
        if entry.frame is None:
            if entry is not anchor:
                fails.append(f"{entry.name}: no frame, so its power isn't checked")
            continue
        if entry.frame not in frames:
            raise SheetError(f"kit '{entry.name}': frame '{entry.frame}' isn't defined")
        frame = frames[entry.frame]
        target = number(need(frame, "share", f"frame '{entry.frame}'"), f"frame '{entry.frame}' share", minimum=0)
        tolerance = number(frame.get("tolerance", 0.1), f"frame '{entry.frame}' tolerance", minimum=0)
        if off_frame(share, target, tolerance):
            fails.append(f"{entry.name}: share {share:.2f} is off frame '{entry.frame}' ({target:g} +/- {tolerance:.0%})")
        if "effective" in frame:
            wanted = number(frame["effective"], f"frame '{entry.frame}' effective", minimum=0)
            got = entry.effective_dps() / anchor.dps()
            if off_frame(got, wanted, tolerance):
                fails.append(f"{entry.name}: effective share {got:.2f} is off frame '{entry.frame}' ({wanted:g} +/- {tolerance:.0%})")
        if "cost" in frame:
            cost_band = band(frame["cost"], f"frame '{entry.frame}' cost")
            if not inside(entry.cost_rate(), cost_band):
                fails.append(f"{entry.name}: cost {entry.cost_rate():.2f} per {unit} is outside frame '{entry.frame}' band {cost_band[0]:g}-{cost_band[1]:g}")

    player = sheet.get("player")
    if sheet.get("threats") and player is None:
        raise SheetError("threats need a 'player' to take the damage")
    if player is not None:
        max_hp = number(need(player, "max_hp", "player"), "player max_hp", above=0)
        mitigation = number(player.get("mitigation", 0), "player mitigation", minimum=0)
        if mitigation >= 1:
            raise SheetError("player: mitigation is a share in [0, 1); 1 or more is immunity")
        heal = number(player.get("heal_rate", 0), "player heal_rate", minimum=0)
        ehp = max_hp / (1 - mitigation)
        out.append(f"player: {ehp:.0f} effective HP, heals {heal:g} per {unit}")
        for threat in items(sheet.get("threats", []), "threats"):
            name = need(threat, "name", "threat")
            dps = number(need(threat, "dps", f"threat '{name}'"), f"threat '{name}' dps", minimum=0)
            ttd_budget = band(need(threat, "ttd", f"threat '{name}'"), f"threat '{name}'")
            hit = threat.get("largest_hit")
            cap = number(threat.get("hit_cap", 0.65), f"threat '{name}' hit_cap", above=0)
            if hit is not None:
                hit = number(hit, f"threat '{name}' largest_hit", minimum=0)
                if hit * (1 - mitigation) > cap * max_hp:
                    fails.append(f"{name}: one hit takes {hit * (1 - mitigation) / max_hp:.0%} of max HP, above the {cap:.0%} cap for an untelegraphed hit")
            # Healing offsets damage after mitigation, so mitigate the threat first.
            net = dps * (1 - mitigation) - heal
            if net <= 0:
                fails.append(f"{name}: healing ({heal:g}) matches or beats the damage taken ({dps * (1 - mitigation):.2f}) per {unit}, so the player never dies to it")
                out.append(f"  {name}: no TTD, sustain wins")
                continue
            ttd = max_hp / net
            out.append(f"  {name}: TTD {ttd:.2f} {unit}, budget {ttd_budget[0]:g}-{ttd_budget[1]:g}")
            if not inside(ttd, ttd_budget):
                fails.append(f"{name}: TTD {ttd:.2f} {unit} is outside its budget {ttd_budget[0]:g}-{ttd_budget[1]:g}")

    curve = sheet.get("curve")
    if curve is not None:
        levels = items(need(curve, "levels", "curve"), "curve levels")
        player_dps = items(need(curve, "player_dps", "curve"), "curve player_dps")
        enemy_hp = items(need(curve, "enemy_hp", "curve"), "curve enemy_hp")
        tier = need(curve, "tier", "curve")
        if not len(levels) == len(player_dps) == len(enemy_hp) >= 2:
            raise SheetError("curve: levels, player_dps and enemy_hp need the same length, 2 or more")
        if tier not in tiers:
            raise SheetError(f"curve: tier '{tier}' has no budget")
        budget = band(need(tiers[tier], "ttk", f"tier '{tier}'"), f"tier '{tier}'")
        for level, dps, hp in zip(levels, player_dps, enemy_hp):
            # The anchor's damage per hit and cycle scaled to this level's DPS, so the
            # sheet's ttk_rule counts the hits here as it does for the enemies.
            scale = number(dps, f"curve level {level} player_dps", above=0) / anchor.dps()
            scaled = Entry({"name": anchor.name, "damage": anchor.damage * scale,
                            "cycle": anchor.cycle, "hits_per_cycle": anchor.hits})
            ttk = scaled.ttk(number(hp, f"curve level {level} enemy_hp", above=0), rule)
            out.append(f"curve level {level}: {tier} TTK {ttk:.2f} {unit}")
            if not inside(ttk, budget):
                fails.append(f"curve level {level}: {tier} TTK {ttk:.2f} {unit} leaves the budget {budget[0]:g}-{budget[1]:g}")

    return out, fails


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2])
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            sheet = json.load(f)
        out, fails = check(sheet)
    except (OSError, json.JSONDecodeError, SheetError) as error:
        print(f"ERROR {error}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Exit 1 must mean FAIL lines only, so a shape the checks above missed is still
        # a format error.
        print(f"ERROR the sheet has a shape the checker can't read ({type(error).__name__}: {error})")
        return 2
    print("\n".join(out))
    for line in fails:
        print(f"FAIL {line}")
    print(f"{len(fails)} violation(s)" if fails else "all budgets hold")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
