# Building the Windows update

The Python tools apply the startup, controller and fullscreen fixes to the original v8.0 executable. They also package the five matching DLLs and the settings in `defaults/`. They do not compile the game from C/C++ or read a game ROM.

## Requirements

- Python 3.9 or newer. Only the standard library is used.
- Your original `TopGearRally2-demo-v8.0.zip` or the extracted demo directory containing the unmodified executable and its five DLLs.

Keep the original demo outside the repository. Other builds and already patched executables will fail validation.

## Build

Open PowerShell in the folder that contains `build.py`. Replace the example path with the path to your copy.

```powershell
py -3 .\build.py "C:\Games\TopGearRally2-demo-v8.0.zip"
```

You can also pass the folder containing `TopGearRally2.exe` and choose a new output name.

```powershell
py -3 .\build.py "C:\Games\TopGearRally2" --output ".\dist\test.zip"
```

If Python is installed as `python`, use that command in place of `py -3`. The default output is `dist/TopGearRally2-v8.0-Windows-NoROM.zip`. Choose a new output path for repeated builds. The script leaves the input and any existing output untouched.

## Verification

The patcher checks the original executable before changing an in-memory copy. It then checks the resulting executable and all five DLLs. The builder reopens the ZIP and verifies every file against the intended contents. Archive timestamps may differ between builds.

| Executable | SHA-256 |
| --- | --- |
| Original demo | `e8fc5f187677862d08ba84301f63c70d719c61934ccccfe89e861ecf067950b5` |
| Patched v8.0 | `618fb0827134c4bf2293e544fc3db95690a9036545fff7ebebf6dc0846d1feb8` |

After building, follow [Install and play](README.md#install-and-play) with your own ROM. Check that the tutorial loads, W accelerates, both triggers work, and F11 switches between windowed and fullscreen during a race.

## Source layout

| File | Purpose |
| --- | --- |
| `patch.py` | Version-specific Windows x64 changes for startup, graphics, XInput and the race camera |
| `build.py` | Input validation, packaging and output checks |
| `defaults/tgr2.json` | Keyboard and controller bindings, fullscreen defaults and other port settings |
| `defaults/README.txt` | Offline installation and control guide included in the Windows ZIP |

The offsets and instruction sequences in `patch.py` are specific to the original executable identified above. A different port revision needs its own analysis and tests.
