# Genre: action RPG and character action (soulslike, action-adventure)

Titles: Dark Souls, Elden Ring, Monster Hunter, Devil May Cry, God of War, Zelda. One fight against one or a few enemies, read through animations. The player's skill is timing.

## Pace

- Real time, but the true unit is the **animation frame** (at 30 or 60 fps).
- Every attack has startup, active and recovery frames. A committed attack can't be cancelled, or can only be cancelled at set points.
- Defensive options (a roll, a parry, a block) have their own frame windows and costs.

## Pipeline

```
hit = (attack rating × motion value) − defence, or × (1 − absorption)
stagger: each hit adds poise damage; at the threshold the target staggers
stamina: attacks, rolls and blocks spend it; it regenerates after a delay
```

- **Motion values** (Monster Hunter's term) give each move a share of the weapon's power. Tune the weapon once, then each move as a share of it. These are the frames of this genre.
- **Poise and stagger** decide who interrupts whom. Poise numbers, and how they reach hyper armour, differ between games, and even within a series. Measure your own [C].

## Starting budgets [H]

Count in **hits and openings**, not seconds:

| Clock | Range |
|---|---|
| Basic enemy | 2–4 hits with the starting weapon |
| Elite (knight, large beast) | 6–12 hits, or 2–3 openings |
| Boss | 15–40 hits, or 8–15 openings, over 2–3 phases |
| Player: hits to die from a basic enemy | 4–8 |
| Player: hits to die from a boss's heavy attack | 2–4 (one at most, if it's a grab or a big telegraphed blow) |

**An opening** is a window after an enemy's attack in which the player can safely land one combo. A boss's length is openings × the damage per opening. Tune the openings first.

## Frame data [H]

- **Telegraph before a hit:** at least 400–600 ms of readable wind-up on an attack the player is meant to react to; less on a delayed attack that tests timing.
- **Roll invincibility** at about 13 frames at 30 fps in Dark Souls III is community-measured, and disputed [C]. Pick your own window, and keep the recovery on the roll so rolling can't be spammed.
- **Hit-stop:** a brief freeze on a hit sells its weight (Sakurai [O]). Scale it with the attack's power, and keep it short enough not to break dodge timing.

## Sustain

- **Charges with no regen during a fight** (Estus, potions): a fixed number per rest. The fight's budget is the charges × the heal per charge, plus max HP.
- **A heal takes time and can be punished** (an animation that leaves the player open). That's the gate, as much as the charges are.
- **A rally** (Bloodborne's regain) gives back some lost health if the player hits back quickly, which pays the player for staying aggressive.

## Encounters

- **Attack tokens or circling AI:** only one or two enemies commit at once, and the rest wait or circle [C].
- Add enemies before you add HP. A second enemy doubles the reading load, which is stronger than doubling HP.
- **Bosses:** phases change the move set. HP thresholds trigger the phases. TTK sets how long each phase lasts.

## Failures

| Failure | Fix |
|---|---|
| A boss that's a damage sponge | Fewer HP; more openings, each one punishing |
| Damage that can't be avoided in a timing game | Every big hit has a dodge or block answer and a readable wind-up |
| A dodge so safe that every attack is ignored | Recovery frames and a stamina cost on the roll |
| A heal that undoes a mistake at no cost | A heal animation and a limited number of charges |

## Sources

[Sakurai on hitstop (Famitsu column, translated)](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/) · [DS3 roll frames thread](https://steamcommunity.com/app/374320/discussions/0/1733210552690651176) · [DS3 combat (Fextralife)](https://darksouls3.wiki.fextralife.com/Combat) · [Doom 2016 AI (tokens)](https://www.gamedeveloper.com/design/cyber-demons-the-ai-of-doom-2016-)
