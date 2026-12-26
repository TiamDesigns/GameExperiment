# Effects

Sample effects made in Effekseer 1.80.5, played with the EffekseerForGodot4 plugin in `addons/effekseer` (version 1.80.5.1, Windows and Linux 64-bit files only; its licence is beside it).

- `fx/`: the 21 finished effects (`.efkefc`). Each one also opens in the free Effekseer editor.
- `textures/`, `models/`: what the effects draw. All made for this project by `source/textures.py` and `source/models.py`.
- `source/`: the text scripts that write the effects. Change one, then run `python3 build.py <part of a name>`. Set `EFFEKSEER` to the Effekseer editor's program file. If you edit an effect by hand in the editor, tell the others, because running the script again replaces it.
- `viewer/effects_viewer.tscn`: open it and press F6. Keys 1 to 7 pick an effect, left and right pick a version, Space plays it again, the wheel zooms, S slows time, P pauses.

To play an effect in a scene, add an `EffekseerEmitter3D`, set its `effect` to a file in `fx/`, and turn on `autoplay` or call `play()`.

- One unit is one meter. Spells land at the emitter's position, and the caster stands 9 meters to its left (-X). Last Ticket runs along +X.
- The fog's front edge is at the emitter and the fog lies behind it, toward -X. The fire fits the engine's coal hole at (3.4, 4.25, 0) on Tiam's engine model.
- `viewer/effects_list.json` holds the seconds at which each spell hits. Camera shake and knocked-over figures are done in Godot, not in Effekseer.
- "Ticket from below" hides the train under the ground, so it needs solid ground there.
- The ticket lettering uses the font Ma Shan Zheng (SIL Open Font License). Set `TICKET_FONT` to the font file before painting the textures again.
