"""Produce a ROM-free Windows release from the unmodified demo."""

import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from patch import patch


ROOT = Path(__file__).resolve().parent
FOLDER = "TopGearRally2"
EXE = "TopGearRally2.exe"
DLLS = {
    "SDL2.dll": "0dd1ea6a6bf86a01a9ef0cff4247c446760f955e276e874a9db8e51ab8afe99f",
    "dxcompiler.dll": "15304a82c8a61db615a83961d8967a5c468ae7ce77b86d8e9b3dec60f7ae2166",
    "dxil.dll": "2c70d034d38b06c6a1161efb9246cce296be248ff52eff6c1b587ce150e5f36d",
    "libc++.dll": "fc83b65b85a968cb94d0286ded745684281cac76b3974bfe305fa06fcd1508c1",
    "libunwind.dll": "5ae61366d91c00382d6062f50c341f727fb7ca910fd1c72c3cc1d8423db15fb5",
}


def read_demo(source):
    # Read only the six required files. Never extract the input archive.
    names = [EXE, *DLLS]
    if source.is_dir():
        folder = source if (source / EXE).is_file() else source / FOLDER
        return {name: (folder / name).read_bytes() for name in names}
    with ZipFile(source) as archive:
        return {name: archive.read(f"{FOLDER}/{name}") for name in names}


def build(source, output):
    files = read_demo(source)
    files[EXE] = patch(files[EXE])
    for name, expected in DLLS.items():
        if sha256(files[name]).hexdigest() != expected:
            raise ValueError(f"Unexpected {name}. Use the original v8.0 demo DLLs.")
    for name in ("README.txt", "tgr2.json"):
        # Keep the Windows release line endings across Git checkout settings.
        text = (ROOT / "defaults" / name).read_text(encoding="utf-8")
        files[name] = text.replace("\n", "\r\n").encode("utf-8")

    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            archive.writestr(f"{FOLDER}/{name}", data)
    with ZipFile(output) as archive:
        if len(archive.namelist()) != len(files):
            raise ValueError("Unexpected number of files in release")
        for name, data in files.items():
            if archive.read(f"{FOLDER}/{name}") != data:
                raise ValueError(f"Verification failed for {name}")
    print(f"Verified {len(files)} files in {output}")
    print(f"Executable SHA-256  {sha256(files[EXE]).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", type=Path, help="Original demo ZIP or extracted demo folder")
    parser.add_argument("-o", "--output", type=Path,
                        default=ROOT / "dist" / "TopGearRally2-v8.0-Windows-NoROM.zip",
                        help="New ZIP path (existing files are never overwritten)")
    args = parser.parse_args()
    try:
        build(args.demo, args.output)
    except (OSError, BadZipFile, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
