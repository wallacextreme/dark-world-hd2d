"""Build portable ZIP & native Windows Setup.exe installer for Dark World HD-2D v1.4.0.

Usage:
  python tools/installer/build_windows_installer.py --version 1.4.0
"""

import argparse
import os
import subprocess
import sys
import zipfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BUILDS_DIR = os.path.join(ROOT, "builds")
DIST_DIR = os.path.join(BUILDS_DIR, "DarkWorldHD2D_Windows")
CSC_EXE = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
ICON_PNG = os.path.join(ROOT, "assets", "ui", "app_icon.png")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--version", default="1.4.0")
    args = p.parse_args()

    exe_path = os.path.join(DIST_DIR, "DarkWorldHD2D.exe")
    if not os.path.isfile(exe_path):
        raise FileNotFoundError(f"Exported executable not found: {exe_path}")
    if not os.path.isfile(CSC_EXE):
        raise FileNotFoundError(f".NET C# compiler not found: {CSC_EXE}")

    zip_name = f"DarkWorldHD2D_v{args.version}_Windows.zip"
    zip_path = os.path.join(BUILDS_DIR, zip_name)
    setup_name = f"DarkWorldHD2D_v{args.version}_Setup.exe"
    setup_path = os.path.join(BUILDS_DIR, setup_name)
    ico_path = os.path.join(os.path.dirname(__file__), "_app_icon.ico")

    # 1. Create Portable ZIP (also used as embedded installer payload)
    print(f"[1/3] Packing portable archive: {zip_path}")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fn in sorted(os.listdir(DIST_DIR)):
            fp = os.path.join(DIST_DIR, fn)
            if os.path.isfile(fp):
                zf.write(fp, arcname=fn)
    print(f"ZIP_READY bytes={os.path.getsize(zip_path)}")

    # 2. Generate .ico from app_icon.png
    im = Image.open(ICON_PNG).convert("RGBA")
    im.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # 3. Compile native WinForms x64 Setup.exe with embedded ZIP resource
    cs_path = os.path.join(os.path.dirname(__file__), "DarkWorldSetup.cs")
    print(f"[2/3] Compiling native Windows installer: {setup_path}")
    cmd = [
        CSC_EXE,
        "/nologo",
        "/target:winexe",
        "/platform:x64",
        "/optimize+",
        f"/win32icon:{ico_path}",
        f"/out:{setup_path}",
        "/r:System.Windows.Forms.dll",
        "/r:System.Drawing.dll",
        "/r:System.IO.Compression.dll",
        "/r:System.IO.Compression.FileSystem.dll",
        f"/resource:{zip_path},DarkWorldPayload.zip",
        cs_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("CSC STDOUT:", res.stdout)
        print("CSC STDERR:", res.stderr)
        return res.returncode

    if os.path.isfile(ico_path):
        os.remove(ico_path)

    print(f"[3/3] INSTALLER_READY: {setup_path} ({os.path.getsize(setup_path) / (1024*1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
