"""Apply the v8.0 fixes to an in-memory copy of the Windows x64 demo.

Addresses are relative to the image base, unless labeled as file offsets.
All locations and register choices are specific to the verified executable.
"""

from hashlib import sha256
from struct import pack, pack_into, unpack_from


ORIGINAL = "e8fc5f187677862d08ba84301f63c70d719c61934ccccfe89e861ecf067950b5"
PATCHED = "618fb0827134c4bf2293e544fc3db95690a9036545fff7ebebf6dc0846d1feb8"


def rel32(next_ip, target):
    """Encode a signed x86-64 displacement from the next instruction."""
    return pack("<i", target - next_ip)


def offset(rva):
    # .text starts at RVA 0x1000, file offset 0x400.
    # .rdata starts at RVA 0xa10000, file offset 0xa0f200.
    if 0x1000 <= rva < 0xa0fcd6:
        return rva - 0xc00
    if 0xa10000 <= rva < 0xd48a58:
        return rva - 0xe00
    raise ValueError(f"Unexpected section at RVA {rva:#x}")


def put(image, rva, data, expected=None):
    pos = offset(rva)
    if expected is not None:
        if len(data) != len(expected) or image[pos:pos+len(data)] != expected:
            raise ValueError(f"Unexpected bytes at RVA {rva:#x}")
    image[pos:pos+len(data)] = data


def redirect(image, site, old, new, opcode=b"\xe8"):
    put(image, site, opcode + rel32(site+5, new), opcode + rel32(site+5, old))


def startup(image):
    # Allow the runtime to service pending messages during the idle loop.
    redirect(image, 0xbe4a5, 0x1bdd40, 0x1c27e0)

    # Pass RAM, destination, cartridge address and length to the ROM reader.
    # It handles the byte order of the game's dynamically loaded overlays.
    put(image, 0x3362, bytes.fromhex("4c89f1 4863d3 448d8600000010 4589f9 0f1f440000"))
    redirect(image, 0x3377, 0xa0dff0, 0x1b24f0)

    # Retain RT64's general-purpose shaders instead of specializing them.
    put(image, 0x45dbc6, bytes.fromhex("0f1f440000"))

    # do_dma has two callers. Only osPiStartDma (return address ending
    # in 02) needs the OSIoMesg pointer in the completion message.
    # RSI holds the recompilation context and r4 is at offset 0x20.
    stub = 0x1b2300
    completion = 0x21b240
    code = bytes.fromhex("803c2402 7503 8b5620 e9") + rel32(stub+14, completion)
    put(image, stub, code, b"\xcc" * len(code))
    redirect(image, 0x1b3c08, completion, stub, b"\xe9")

    # Query framebuffers through the native runtime.
    for site in (0x3906a, 0x390a4, 0x3a74d, 0x3aaa5, 0x3ab7c, 0x191771):
        redirect(image, site, 0x2e030, 0x1bea20)

    # Recognize the race's L3DEX2 2.04 task by its address and signature.
    # Both failed comparisons fall through to the original fallback.
    site = 0x469fac
    code = bytes.fromhex("81fe 80170300 751d 81bf c4180300 4c206564 7511 488d3d")
    code += rel32(site+27, 0xa53c48)  # RT64's L3DEX2 handler
    code += b"\xe9" + rel32(site+32, 0x46a068)
    put(image, site, code + bytes.fromhex("0f1f440000"))


def xbox(image):
    # Reuse an iOS-only SDL hint slot on Windows. Set RAWINPUT to "0"
    # to select the XInput path with the SDL2 version in the demo.
    old = b"SDL_IOS_ORIENTATIONS\0LandscapeLeft LandscapeRight\0"
    put(image, 0xa15d30, b"SDL_JOYSTICK_RAWINPUT\0".ljust(len(old), b"\0"), old)
    put(image, 0x1c02b2, bytes.fromhex("488d15") + rel32(0x1c02b9, 0xa15d2e),
        bytes.fromhex("488d158c5a8500"))


class Block:
    """Emit instructions with RIP-relative operands into a bounded code region."""
    def __init__(self, start):
        self.start = start
        self.data = bytearray()

    def emit(self, hex_bytes, target=None):
        self.data.extend(bytes.fromhex(hex_bytes))
        if target is not None:
            self.data.extend(rel32(self.start + len(self.data) + 4, target))

    def write(self, image, limit):
        if self.start + len(self.data) > limit:
            raise ValueError("Display code exceeds available space")
        put(image, self.start, self.data)


def fullscreen(image):
    # Reserve a zero-initialized float in the existing .data alignment gap.
    section = image.index(b".data\0\0\0", 0, 1024)
    size, address = unpack_from("<II", image, section+8)
    if (size, address) != (0x1ae78, 0xd4a000):
        raise ValueError("Unexpected .data layout")
    aspect = address + size
    pack_into("<I", image, section+8, size+4)

    # In RT64's viewport routine XMM9 contains the actual output dimensions.
    # Store width / height, then set the viewport and scissor to the full area.
    finish = 0x4abda2
    camera = 0x4abd10
    origin, corner = 0x4abd70, 0x4abd80
    view = Block(0x4abca9)
    view.emit("410f28d1 410f28d9 0fc6db55 f30f5ed3")  # width / height
    view.emit("f30f1115", aspect)
    view.emit("0f57c0 410f28c9 0f57ff 410f28f1")
    view.emit("817e08 b8010000 0f85", finish)  # skip crop unless VI width is 440
    view.emit("410f28c1")
    view.emit("0f5905", origin)
    view.emit("0f590d", corner)
    view.emit("e9", finish)
    view.write(image, camera)

    # The race draws from (27,17) to (422,227) in a 440 x 228 buffer.
    # Inset by 0.2 source pixels per edge to avoid sampling a black seam.
    x, y, w, h = 27.2, 17.2, 394.6, 209.6
    put(image, origin, pack("<4f", -x/w, -y/h, 0, 0))
    put(image, corner, pack("<4f", (440-x)/w, (228-y)/h, 0, 0))

    # Replace only the standard 4:3 aspect argument of guPerspective.
    # Keep other camera effects and ignore unset or extreme aspect ratios.
    perspective = 0x25420
    lens = Block(camera)
    lens.emit("817a38 abaaaa3f 0f85", perspective)  # aspect != 4/3
    lens.emit("8b05", aspect)
    lens.emit("3d0000803f 0f82", perspective)       # aspect < 1
    lens.emit("3d00004040 0f87", perspective)       # aspect > 3
    lens.emit("894238 e9", perspective)             # set r7, tail call
    lens.write(image, origin)
    for site in (0x15bbf7, 0x15b980):
        redirect(image, site, perspective, camera)

    label = b"4:3 (original)\0"
    if image.count(label) != 1:
        raise ValueError("Unexpected aspect menu label")
    pos = image.index(label)
    image[pos:pos+len(label)] = b"Fill screen".ljust(len(label), b"\0")


def patch(original):
    digest = sha256(original).hexdigest()
    if digest != ORIGINAL:
        raise ValueError(f"Expected the unmodified v8.0 demo executable. Got SHA-256 {digest}")
    image = bytearray(original)
    startup(image)
    xbox(image)
    fullscreen(image)
    if len(image) != len(original) or sha256(image).hexdigest() != PATCHED:
        raise ValueError("Patched executable differs from the tested release")
    return bytes(image)
