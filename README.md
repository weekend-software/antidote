# Antidote

**Save the mankind — if you can.**

A short first-person survival shooter that runs right in your browser. One courier, one vial, one thousand meters of tunnel between the last hope for a cure and the hospital on the other side of a sealed city.

![Antidote title screen](docs/screenshots/01-menu.png)

## Story

2015. The city of Yeenotovsk.

Beneath its streets, the Zont Corporation ran experiments the government never wanted on paper — substances that rewrote living tissue, promises of control, results no one dared to name. Then the seal broke.

In one night the laboratory became a wound. The infection swept through the tunnels faster than the alarms; checkpoints fell silent, the streets emptied, and the dead kept walking. By dawn, Yeenotovsk was sealed. No way in, no way out.

Then a message crackled through the static: an antidote exists. Its last component is still intact, and the lab on the far side of the city is the only place it can be finished. A team was sent into the tunnels. You are what is left of it.

One courier bag. One vial. One thousand meters of darkness between you and the hospital. The dead are not the only thing down there — so is the truth.

## Gameplay

**Objective.** Cross the 1,000-meter tunnel and reach the hospital exit alive. Every meter brings more infected, and the clock is always running.

**Weapons.** You start with a Desert Eagle .357 and can carry a second weapon:

- Desert Eagle .357 — reliable semi-automatic pistol
- FN P90 — high-capacity submachine gun
- M4A1 — suppressed assault rifle
- M249 SAW — 200-round light machine gun
- M1 Benelli — shotgun, deadly up close

At 25% of the route you find the courier bag; at 50%, a green ring offers a random secondary weapon. Each gun has its own magazine, rate of fire, spread and reload time, and the heavier ones slow you down. Reloading is manual: watch the ring around the crosshair and press `R`.

**The infected.** 184 zombies fill the tunnel, assembled from randomized body parts. They hunt the nearest target — you or one of your agents — and can get back up after being killed. Headshots deal triple damage, spill more blood, and make sure the dead stay down.

**Your team.** Two AI agents enter the tunnel with you, each with a random weapon and their own health. They hold the left and right sides, move forward to cover you, retreat while reloading, and keep firing at anything that gets close. If an agent falls, their portrait is stained red.

**The boss.** A much stronger infected waits near the exit, patrolling in front of the hospital. It has five times the health of a normal zombie and keeps spawning reinforcements every ten seconds until it is destroyed.

**Survival.** Health does not regenerate. As it drops, your vision fills with blood, your breathing gets heavier and your movement slows. Low health plus a heavy weapon is a bad combination.

![Into the tunnel](docs/screenshots/02-start.png)

**HUD.** Distance to the exit, killed zombies and elapsed time at the top; health bottom-left; weapon and ammo bottom-right; weapon slots and the agent portraits nearby.

## Controls

| Input | Action |
| --- | --- |
| `W` `A` `S` `D` / Arrow keys | Move |
| Mouse | Look |
| Left mouse button | Fire |
| `1` / `2` | Select pistol / secondary weapon |
| `R` | Reload |
| `Esc` | Release mouse / pause |

## Running the game

No build step or installation. Open `index.html` in a modern desktop browser (the game uses pointer lock and synthesized Web Audio).

For a shorter test run with all weapons available, append `?dev` to the URL.

## Tech

A single-page Three.js (r128) game in one `index.html`: all geometry, audio and UI are generated in code. No external assets besides the local Three.js build.
