"""Build and check the Windows installer and Velopack feed from a Git checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

from prepare import ROOT, prepare

HERE = Path(__file__).resolve().parent
APP = "ZikaoStudyRoomDesktop"


def build(vpk, no_restore):
    version = json.loads((ROOT / "version.json").read_text("utf8"))["version"]
    (HERE / "out").mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=version + "-", dir=HERE / "out"))
    publish, release = folder / "publish", folder / "release"
    subprocess.run([
        "dotnet", "publish", HERE / "StudyRoom.csproj", "-c", "Release",
        "-o", publish, "-p:Version=" + version, "-p:DebugType=None",
        *(["--no-restore"] if no_restore else []),
    ], check=True)
    prepare(publish / "www")
    page = (publish / "www/index.html").read_text("utf8")
    info = json.JSONDecoder().raw_decode(page.split("const buildInfo=", 1)[1])[0]
    if info["version"] != version:
        raise ValueError("Desktop and website versions must match")
    subprocess.run([
        vpk, "pack", "-u", APP, "-v", version, "-p", publish,
        "-e", "StudyRoom.exe", "-c", "win", "-r", "win-x64",
        "-o", release, "-i", HERE.parent / "book.ico", "--delta", "None",
        "--noPortable", "--skip-updates", "-y", "--framework", "webview2",
        "--packTitle", "自考练习室", "--packAuthors", "GuiYe314",
    ], check=True)
    feed = json.loads((release / "releases.win.json").read_text("utf8"))
    asset, = feed["Assets"]
    package = release / f"{APP}-{version}-full.nupkg"
    if (asset["FileName"] != package.name or asset["Version"] != version
            or asset["PackageId"] != APP or asset["Type"] != "Full"
            or asset["Size"] != package.stat().st_size
            or asset["SHA256"].lower() != hashlib.sha256(package.read_bytes()).hexdigest()):
        raise ValueError("Invalid release manifest")
    with zipfile.ZipFile(package) as archive:
        if archive.testzip() is not None:
            raise ValueError("Package CRC check failed")
        dll = archive.read(next(n for n in archive.namelist() if n.endswith("/StudyRoom.dll")))
        if (b"DesktopProbe" in dll or "releases/latest/download/".encode("utf-16le") not in dll):
            raise ValueError("Expected a production desktop assembly")
    if not (release / f"{APP}-win-Setup.exe").is_file():
        raise ValueError("Installer file name does not match website")
    print(release)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vpk", default="vpk")
    parser.add_argument("--no-restore", action="store_true")
    args = parser.parse_args()
    build(args.vpk, args.no_restore)
