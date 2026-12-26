Top Gear Rally 2  |  Windows x64  |  Demo v8.0 Fullscreen edition

Setup for Windows 10 or 11 (64-bit) with Direct3D 12

1. Extract the entire ZIP to a writable folder.
2. Supply your own Top Gear Rally 2 European ROM (NL2P) in big-endian
   .z64 format. The game ROM is not included in this download.
3. Name the file tgr2.z64 and put it beside TopGearRally2.exe.
4. Keep the DLLs and tgr2.json in that folder. Run TopGearRally2.exe
   and select Play.

The game starts in fullscreen. Press F11 to switch to a window or back.
Keep the aspect setting on Fill screen (stored as Original in tgr2.json).
The regular race camera follows the display shape. The picture fills the
screen without the unused margins around the track. The original 2D
instruments and text scale with the display, so they can look wider.
Some menus and cutscenes have their own black bands.

Action                   Keyboard                Xbox controller
Accelerate               W                       RT
Brake                    S                       LT
Steer                    A / D                   Left stick
Menu navigation          Arrow keys              Left stick
Confirm                  Enter                   A
Back                     Left Shift              B
Start / pause            P or Backspace          Menu / Start
N64 C-down               Space                   X
Shift up / down          E / Z                   RB / LB
Port menu                Esc
Full screen              F11

W and Enter both send N64 A. S and Left Shift both send N64 B.
Use the arrows in menus. The triggers act as buttons after half travel.
When a tutorial message says "Press Start", press P or the Menu button.

For Player 1, leave the device set to Auto to use either keyboard or
controller. This build selects the Windows XInput path for Xbox pads.
If the controller is missing, connect it before opening the game and
check tgr2.log for an [input] player 1 line.

If "Controller Pak not found" appears, press Enter or A to play without
saving. This message refers to the N64 memory accessory.


Changes to this build
  The port uses XInput for Xbox controllers and loads the included
  WASD and trigger bindings from tgr2.json.
  The idle loop lets the runtime process queued messages.
  Overlay loading uses the runtime's ROM reader for correct byte order.
  RT64 uses its general-purpose shaders to avoid a Direct3D shader
  compilation failure. This can affect performance.
  The PI transfer completion message identifies the finished request
  so the track loader can distinguish between its two buffers.

  The game checks both framebuffers through the native runtime.
  RT64 uses its L3DEX2 handler for the race graphics commands. Some
  line effects, such as route outlines, may be missing.

The launcher creates tgr2.log in this folder and replaces it each run.
