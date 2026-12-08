# Genre: horde, twin-stick and roguelite action

Titles: Risk of Rain 2, Vampire Survivors and the survivors-likes, Hades, Enter the Gungeon, Nex Machina, Helldivers. The player is one body against many, the run is the unit of progress, and power grows inside the run.

## Pace

- Real time, in seconds. Most of the time the player's attack is held down (auto-fire, or fire held), so the weapon's **cycle** is the pace, not an animation lock.
- Movement and positioning are the main defence. Healing is scarce, and a run is short (15–40 minutes [H]).

## Pipeline

- Most horde games use flat damage per hit × a per-run multiplier stack. Keep the stack in one place, with additive bonuses inside each bucket, so a late run doesn't multiply out of control (core.md, "Caps").
- **Proc coefficients.** In Risk of Rain 2, each attack has a coefficient that scales the chance of on-hit items firing. Chained effects (lightning that procs further items) carry low coefficients, so procs can't feed back forever [C].
  - Give every attack a coefficient in your configs as soon as on-hit items exist. Make it lower for fast, multi-hit or area attacks.
  - Cap the chain depth of procs that trigger procs.

## Weapon frames

This is where horde balance lives. Use core.md's frames. Typical frames:

| Frame | Single share | Targets | Drawback that pays for the power |
|---|---|---|---|
| Fallback (free, always there) | 0.2 [H] | 1 | none: it's the floor |
| Generalist (the anchor) | 1.0 | 1 | none |
| Burst | 0.8 | 1 | a gap between bursts, but the burst kills basic enemies |
| Beam, flamer | 1.1 | 1–2 | short reach, a high cost rate |
| Crowd (grenade, launcher) | 0.5 | 3 | travel time, a lob, a minimum range |
| Pierce (rail) | 0.6 | 2 (a line) | charge time |

The target counts come from the pack density at the blast radius, measured in a typical room, not in the best case. Re-measure them when the density changes.

## Starting budgets [H]

| Clock | Range | Why |
|---|---|---|
| Basic enemy TTK with the anchor | 0.2–0.6 s | A horde must melt, or the player drowns |
| Heavy enemy TTK | 1–3 s | One clear priority target in the swarm |
| Elite or mini-boss | 5–15 s | Long enough to dodge two or three of its patterns |
| Zone boss | 45–120 s, by phases | Phases carry the fight, not HP |
| TTD when caught in the open | 2–4 s | Positioning is the defence |
| TTD of a careful player in a full room | 15 s or more | Damage comes from mistakes, not from standing still |

## Sustain

- **Scarce, gated heals:** pickups, rooms between fights, shop items. The player regains health between fights, not during them.
- **On-kill heal or ammo,** as Doom does it (core.md, "Sustain"), turns aggression into survival. It needs a cap per second, or a big pack heals the player to full.
- **Runs scale on purpose.** Power inside the run is the point. Cap the multipliers that compound, and put the late-run test in the enemies (density, elites), not in raw HP alone.

## Encounters

- **Count by spawn budget,** not by monsters. A room gets a budget of points, and each enemy type costs points. Density per area (enemies per cell) gives every room size the same pressure.
- **Cap active enemies** for both readability and performance. Vampire Survivors caps the screen at 500 [C]. Pick your own cap per difficulty, and test it on the stress scene.
- **Cap attackers too:** a pool of attack tokens means only N enemies fire at once. Doom (2016) popularized this, and it's common in action games [C]. It stops a swarm from firing all at once from off screen.
- **Ramp difficulty inside a run.** A run-scaling stat (Vampire Survivors' Curse raises enemy health, speed and spawn rate together [C]) trades risk for reward: more enemies are also more XP.

## Failures

| Failure | Fix |
|---|---|
| The starter weapon beats the found ones (a crowd weapon priced as single-target) | Frames with a target count; check effective DPS, not hit damage |
| On-hit items chain without end | Proc coefficients and a chain-depth cap |
| Late-run multipliers make bosses melt in 1 s | Additive inside buckets; make phases a boss's lever |
| Enemy HP scaled to keep up with the late run kills new runs | Ramp density and elites; keep HP on the curve |
| Damage from off screen | Telegraphs and attacker tokens; a screen-edge warning for shots coming in |

## Sources

[Risk of Rain 2 wiki: Commando (proc coefficients)](https://riskofrain2.wiki.gg/wiki/Commando) · [Doom 2016 AI (tokens)](https://www.gamedeveloper.com/design/cyber-demons-the-ai-of-doom-2016-) · [Vampire Survivors wiki: Curse](https://vampire-survivors.fandom.com/wiki/Curse) · [Doom Eternal resource loop](https://gamedeveloper.com/design/the-aggressive-resource-management-of-i-doom-eternal-i-)
