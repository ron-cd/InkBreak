# INKBREAK: The Curse of the Ink Spirits

**Version 1.2 — Spirit Awakening**

A single-player, Japanese-inspired supernatural pixel-art platformer for desktop browsers. Guide Sumi, a capybara adventurer, through four continuous environments, recover six sacred seals, and cleanse the final shrine. This release extends the working v1.1 project rather than replacing its engine or visual identity.

## Controls

| Control | Action |
|---|---|
| A / D or Left / Right | Move |
| W / Up / Space | Jump; hold to jump higher |
| Left or Right Shift | Spirit Dash while airborne, after entering Area 2 |
| Escape | Pause / resume or return from secondary menus |
| Up / Down and Enter | Select menu options |
| Enter, Space, Escape or click | Skip the final purification animation |
| Mouse | Menu navigation and settings |

## Objective and survival

Six gold sacred seals are mandatory. Ordinary jade droplets and secret areas are optional. The final shrine rejects Sumi until all six seals are collected. Backtracking is supported: no required seal is gated by a secret, timed switch, or temporary power-up. The game starts with three hearts. Stomp ordinary enemies from above; side contact hurts. Thorned Oni cannot be stomped, and spikes and hostile ink bolts also hurt. Damage produces knockback and temporary protection. Red hearts restore health. Water and ink pits return Sumi to the latest checkpoint lantern, costing one heart unless a Guardian Charm absorbs the hit. A lost heart does not restore used blocks, defeated enemies, collected items, or discovered secrets. Restart resets the entire run; best score and settings persist locally when supported by the browser.

## What's new in Spirit Awakening

| Feature | Behavior |
|---|---|
| Spirit Mystery Blocks | Hit gold blocks from below. One-time rewards drop underneath; spent blocks remain solid. |
| Breakable Ink Blocks | Jump into their cracked underside; the block shatters, releasing a one-time reward. |
| Spirit Mushrooms | Contact their jade cap or walk onto it from its support platform to spring much higher than a regular jump. |
| Spirit Dash | Unlocks when entering the Forgotten Crossing. Tap Shift while airborne, facing the desired direction. The dash lasts approximately 0.22 seconds at 560 logical pixels/second, then normal physics resumes. Once per airtime; landing or a mushroom bounce recharges it. No invulnerability. |
| Spirit Switch | Stand on the violet plate to reveal three jade platforms for 14 simulation seconds; standing on it refreshes the timer. The switch can be reused. |
| Secret Areas | Four optional elevated sanctuaries, each marked by a small spirit gate. Discover a sanctuary by landing on its platform. |
| Bonus routes | Twelve new inlaid-jade ledges, including a 210-pixel Skybridge gap and a floating spirit ledge. Existing elevated seal routes remain. |
| Ink Hopper | Telegraphs its movement through a regular ground/hop cycle, approaches Sumi, and can be stomped. |
| Cursed Lantern | Glows before firing a slow horizontal ink bolt; dodge or stomp it. Projectiles expire and collide with terrain. |
| Presentation | Direction-sensitive camera look-ahead, dash trail, score/damage text, landing and footstep particles, impact shake, updated HUD and help screen. |
| Purification | A short skippable seal-orbit and jade-glow animation leads to expanded victory statistics. Reduced motion skips the animated effect. |

There are 52 local original PNG assets (14 added in this release), six enemy types across 15 encounters, 12 interactive blocks, two spring mushrooms, one reusable timed switch, 12 checkpoint lanterns, six seals, and 289 initially placed ordinary droplets. Blocks release additional droplets and power-ups. The world remains 16,000 logical pixels long: the update adds vertical paths and optional detours, rather than extending the horizontal map. The original Lost Spirit atlas and AI were present in v1.1 but its encounter generator never selected that enemy; v1.2 explicitly places one in an optional raised route.

## The four environments

| Area | New exploration |
|---|---|
| Whispering Woods | Early gold blocks, Lantern Canopy (spring mushroom), Guardian Charm |
| The Forgotten Crossing | Spirit Dash tutorial, 210-pixel Skybridge Cache with stairs accessible from both sides, Ink Hoppers, optional Lost Spirit ledge |
| The Inkbound Forest | Cracked ink blocks, Golden Ink, timed three-step Inkbound Vault, Thorned Oni |
| The Moonlit Shrine | Additional gold and cracked blocks, Cursed Lanterns, Moon Lantern Sanctuary (spring mushroom), purification ceremony |

All four secrets are optional. The switch route resets after the timer expires; dropping back to ground and triggering the switch again is allowed. The Skybridge can also be reached by climbing the far-side steps, so no player is trapped behind the dash gap. The original three high-seal routes remain reachable from both directions.

## Power-ups and score

| Power-up | Effect |
|---|---|
| Guardian Charm | Protects against exactly one hit; does not stack. A pit hit still returns Sumi to the checkpoint. |
| Wind Spirit | +18% run speed and +16% jump impulse for 12 seconds of active gameplay. |
| Golden Ink | Ordinary droplets award 20 instead of 10 points for 15 seconds of active gameplay. |

Timers freeze during pause and pause-settings. Power-ups do not multiply seals, enemy stomps, or completion points. A full restart clears all temporary powers. Active powers remain after checkpoint respawn unless consumed by the hit; their timers continue during active gameplay.

| Action | Points |
|---|---:|
| Jade droplet | 10 (20 while Golden Ink active) |
| Ink Slime | 100 |
| Lost Spirit | 150 |
| Ink Hopper | 175 |
| Ink Oni | 200 |
| Cursed Lantern | 225 |
| Thorned Oni | Cannot be stomped; no reward |
| Sacred seal | 500 |
| Complete the shrine | 1,000 |

Mystery blocks, secrets, and mushrooms award no separate score beyond collectible rewards. The HUD displays health, seal count, score, area, dash readiness, active powers, secrets, timer, and furthest progress (rather than current horizontal position). The victory screen displays the final score, best score, play time, seals, purified spirits, droplets, secrets, opened blocks, and dashes. Completion points are awarded exactly once, after the purification sequence or on skip.

## Source structure

```text
INKBREAK/
  index.html                HTML5 Canvas, menus, HUD and screens
  style.css                 Midnight Ink angular interface and HUD
  js/
    game.js                 Physics, collisions, combat, interaction, render, UI
    world.js                Four-area geometry and authored entities
    audio.js                Original Web Audio music and effect cues
    sprite-bounds.js        Generated atlas alpha bounds for local-file fallback
  assets/                   52 original PNGs, all bundled locally
  tools/generate_art.py     Reproducible art generation (optional Pillow)
  tests/browser_test.py     Regression, route and interaction suite
  tests/results.txt         Actual browser test output
  tests/launch_check.py     Local server / real-navigation verification attempt
  tests/launch_results.txt  Actual launch-check output
  README.md
```

## Quality assurance (executed)

- All four JavaScript files pass `node --check`.
- **47 automated browser checks passed.** The included Playwright/Chromium harness loads the shipped HTML/CSS/JS and all 52 PNGs using a local data-URL asset adapter and storage adapter; it enables an explicit QA interface for deterministic simulation stepping and targeted setup. Real browser keyboard and mouse inputs were used for menus, actual movement/jump, pause, settings and cinematic skip.
- The continuous agent began from the first checkpoint and completed the entire game using only movement, jump and dash inputs. It traversed areas 1–4, collected all six actual seals, climbed the three mandatory raised routes, reached victory, scored **6,290**, and ended with **3 hearts** and **15 dashes**. Its simulated gameplay time was about 88.9 seconds. It lost hearts and recovered through checkpoints/healing during the run. No mid-run position changes, direct collection or health overrides were used. The automatic positioning at the shrine is part of the shipped cinematic, after the actual victory trigger.
- Six isolated high-seal climbs (both sides of each of three mandatory routes), two isolated bidirectional dash crossings, two ground-to-Skybridge climbs, both ground-to-mushroom sanctuary climbs, and the switch-to-vault climb all passed without damage. These targeted tests use QA setup at the start, then actual simulation and input to reach the destination. They are not a single all-secret continuous playthrough.
- Additional checks covered block reward uniqueness, power-up collection/expiration, protection and pit respawn, dash unlock/recharge/no immunity, all six enemy types, hopper and lantern behavior, projectile damage, timer pause behavior, switch reactivation, secret persistence, score and progress, restart, game-over, shrine gating and cinematic scoring. No uncaught JavaScript exceptions occurred during the harness.
- Main menu, HUD, field guide, secret route, switch, shrine and victory screenshots were captured for visual inspection. The actual continuous-run victory screenshot is separate from targeted screenshots.
- A Python standard-library HTTP server returned status 200 for the real index. The managed Chromium environment blocked direct localhost, file and intercepted-origin navigation (`ERR_BLOCKED_BY_ADMINISTRATOR`), so the Windows launcher/browser opening and normal-origin LocalStorage refresh were not fully verified. The harness tests storage writes using its adapter, not actual browser refresh. Web Audio state/gain behavior passed; the audio mix has not been listened to by a human. Cross-browser behavior, subjective difficulty and first-time human play duration, including the original 5–10 minute target, remain unverified. Automated route time is not human playtime.


