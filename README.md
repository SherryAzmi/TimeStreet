# TimeStreet

A short first-person story game made in Unreal Engine 5.6 (C++).

You dream that a car hits your father. You wake up with one minute to save him, and three tries.

## Open the project

1. Install Unreal Engine 5.6 and Visual Studio 2022 with "Game development with C++".
2. Clone this repository. It is large, so the first download takes a while.
3. Right-click `Shahrat.uproject` and choose "Generate Visual Studio project files".
4. Open `Shahrat.uproject`. When Unreal asks to rebuild the missing modules, choose Yes.
5. Press Play in `Content/Street/Street_Main`, or start from the menu in `Content/TimeGame/Maps/MainMenu`.

## Controls

| Key | Action |
|---|---|
| WASD | Move |
| Shift | Run |
| E | Talk and use |
| 1 / 2 | Choose an answer |
| Space or Enter | Skip a scene |
| Esc or P | Pause (use P when playing inside the editor) |

## Folders

- `Source/Shahrat`: the game code
- `Content/Street`: the street map
- `Content/TimeGame`: characters, animations, sounds, menu
- `Tools`: Python scripts used to build and test the game. Most of them have this project's original folder path written inside.

## Credits

- Sounds and music: see [SOUND_CREDITS.md](SOUND_CREDITS.md)
- Voices: Piper text-to-speech, libritts_r voices, CC BY 4.0
- Characters and character animations: Adobe Mixamo. Several animations were edited for this game.
- Buildings, street props, vehicles, trees and other 3D models: packs from Fab, including Quixel Megascans

The third-party models, textures, animations and sounds belong to their creators and keep their own licences. They are here as part of this game.
