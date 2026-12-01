# Decisions

✅ = decided by the owner. ❓ = open: ask the owner before building anything that depends on it.
When a decision changes, edit its row here in the same commit as the code change.

| # | Decision | Status | Notes |
|---|---|---|---|
| D1 | **Art style:** chunky low-resolution pixel art, like Monkey Island 1–2. | ✅ 2026-11-25 | Game runs at 320×200, scaled up 4× with sharp pixels. |
| D2 | **Interface:** big action buttons, Monkey Island style (9 verbs + inventory panel). | ✅ 2026-11-25 | Popochiu's built-in "9 Verbs" template. |
| D3 | **Deaths:** the player can die, Space Quest style, with silly death screens. | ✅ 2026-11-25 | "Try again" rewinds to just before the fatal action (see `Globals.die`). |
| D4 | **Start small:** build one room first, then grow. | ✅ 2026-11-25 | Room one ("Galley") is built. |
| D5 | **Separate from the RPG:** own repository, own docs. | ✅ 2026-11-25 | Nothing shared with `ember-crown`. |
| D6 | **Engine:** Godot 4.7.2 + Popochiu 2.2.1. | ✅ 2026-11-25 | Owner said yes to setting this up. |
| D7 | Game title, hero name, ship name, story. | ❓ | Everything in room one ("Dex", the Snack-O-Tron, "Third-Class Snack Restocker") is a placeholder Claude wrote. |
| D8 | Where final art comes from (artist, AI sprite tool, asset packs, mix). | ❓ | All current art is placeholder, drawn by `tools/make_placeholder_art.py`. |
| D9 | **Where it runs:** in a web browser. | ✅ 2026-12-01 | Built with `tools/build_web.sh` and published as a private claude.ai link. Uses the Compatibility renderer (required for web). Desktop download can be added later. |
| D10 | Replace the Monkey Island-style font before any public release. | ❓ | `monkeyisland_1991.ttf` ships with Popochiu but has no license and an anonymous author. OK for private use. |
| D11 | Whether to reuse story or jokes from the owner's existing browser space game. | ❓ | Asked on 2026-11-25; no answer yet. |
| D12 | **Movement should matter.** Rooms use where Dex can and can't walk: hazards to walk around, spots he must stand on, things only reachable from one side. | ✅ 2026-12-01 | Room one: the open garbage chute (an obstacle on the Background prop) that Dex walks around, with the nickel on its far edge. |
| D13 | Option for later (not decided): a Space Quest III–style junk lift/elevator that only works if Dex is standing on it. | ❓ | Owner asked to keep it on the list as an option, not build it now. |
| D14 | **Left-click on an object = Look at** when no verb is picked. Right-click walks there and does the object's suggested verb. | ✅ 2026-12-01 | `game/gui/gui_commands.gd` `walk_to()` and the hover text say "Look at". |
| D15 | **Text speed:** 0.03 s per letter (about 3× Popochiu's default). | ✅ 2026-12-01 | `popochiu/dialogs/text_speed` in project.godot. |
| D16 | **Music and sound effects:** yes. Current tracks are placeholder chiptune made by `tools/make_placeholder_audio.py`. | ✅ 2026-12-01 | Final music source not decided (part of D8). |
| D17 | **Deck map:** M key, or look at / use the Ship Map item Dex starts with. | ✅ 2026-12-01 | `game/map/map_screen.gd`. Unbuilt rooms show "???". |

