# Top Gear Rally 2 for Windows

An unofficial update to the **v8.0 native Windows demo** of Top Gear Rally 2. It fixes a black screen on startup, adds WASD and Xbox controls, and adjusts the race camera to fit widescreen displays. The game runs as a native Windows executable using N64Recomp and RT64.

**To play**, download `TopGearRally2-v8.0-Windows-NoROM.zip` from **Releases**. The **Source code** downloads contain the patching tools. You need your own European copy of the game for either route.

## What you need

- Windows 10 or 11, 64-bit, and a graphics card with Direct3D 12 support
- A keyboard or an Xbox-compatible controller
- A dump of **Top Gear Rally 2 (Europe)** for Nintendo 64, in big-endian `.z64` format

| ROM detail | Tested copy |
| --- | --- |
| Game ID | `NL2P` |
| Region | Europe (PAL) |
| Size | 12 MiB (12,582,912 bytes) |
| Filename the port looks for | `tgr2.z64` |

The ROM is omitted from the release. Extract it from any archive first. Changing a `.v64` or `.n64` extension leaves the byte order unchanged. Use a big-endian dump or convert your own dump to `.z64` before installing.

## Install and play

1. In **Releases**, download the Windows ZIP. Right-click it in File Explorer and choose **Extract All**. Pick a folder where you can save files.
2. Open the extracted **TopGearRally2** folder. Find `TopGearRally2.exe`.
3. Copy your European ROM into that folder and name the copy **`tgr2.z64`**. Show file extensions in Explorer to avoid naming it `tgr2.z64.z64`.
4. Keep `tgr2.json` and all five DLLs beside the executable. If you use a controller, connect it now.
5. Run **`TopGearRally2.exe`** and choose **Play**. If you see **Controller Pak not found**, press **Enter** or **Xbox A** to continue without saving. This message refers to the N64 memory accessory.

<details>
<summary>Check the folder and verify your ROM</summary>

```text
TopGearRally2/
├── TopGearRally2.exe
├── tgr2.z64            ← add your own ROM here
├── tgr2.json
├── SDL2.dll
├── dxcompiler.dll
├── dxil.dll
├── libc++.dll
├── libunwind.dll
└── README.txt
```

Open PowerShell in this folder and run

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\tgr2.z64
```

The tested ROM has this SHA-256 hash. Uppercase and lowercase letters are equivalent.

```text
a59a4e5bed8bd6957f0b7ff32e5a0971b72781dc12923a7b373d30a25a755f79
```

</details>

## Controls

Use **W** to accelerate and **A / D** to steer. For the tutorial's **Press Start** prompt, use **P** or the Xbox **Menu** button.

| Action | Keyboard | Xbox controller |
| --- | --- | --- |
| Accelerate | W | RT |
| Brake | S | LT |
| Steer | A / D or ← / → | Left stick |
| Navigate menus | Arrow keys | Left stick |
| Confirm | Enter | A |
| Back | Left Shift | B |
| Start / pause | P or Backspace | Menu / Start |
| Shift up / down (manual) | E / Z | RB / LB |
| N64 C-down | Space or Numpad 2 | X or right stick down |
| Open the port menu | Esc | — |
| Toggle fullscreen | F11 | — |

W and Enter both send N64 A. S and Left Shift both send N64 B. The triggers act as digital buttons after about half travel. Leave **Player 1** on **Auto** to switch between the keyboard and controller.

<details>
<summary>Other N64 inputs</summary>

| Input | Keyboard | Xbox controller |
| --- | --- | --- |
| C-up | Numpad 8 | Y or right stick up |
| C-left / C-right | Numpad 4 / 6 | Right stick left / right |
| D-pad up / left / down / right | I / J / K / L | D-pad |
| L | Q | Click left stick |
| R / Z | E / Z | RB / LB |

</details>

## Troubleshooting

- **Game cannot find the ROM** — Check the folder, filename and hash above. Other regions are untested.
- **Black screen or crash** — Extract the entire Windows ZIP into a fresh folder and add only your verified ROM. Check `tgr2.log` in that folder. Copy the log before restarting because each launch replaces it.
- **Controller missing** — Connect the controller before launching, check that Player 1 is on Auto, then look for an `[input] player 1` entry in the log.
- **Borders around the race** — Press F11 to enter fullscreen and keep the aspect setting on **Fill screen**. The stored value in `tgr2.json` is `Original`. Some menus have their own black bands, and 2D instruments may look wider.

This demo is a work in progress. Some line effects, including route outlines, may be missing. When reporting a problem, include your Windows version, GPU, and steps to reproduce it. Leave ROMs and save files out of issue reports.

## Source and credits

This repository contains the Python source for the v8.0 fixes and the default settings. It requires an existing copy of the original Windows demo to produce a patched executable. The original port's full C/C++ project and game data are separate from this repository.

See [BUILD.md](BUILD.md) for the build steps and verification checks. The port uses [N64Recomp](https://github.com/N64Recomp/N64Recomp), [RT64](https://github.com/rt64/rt64) and [SDL2](https://github.com/libsdl-org/SDL).
