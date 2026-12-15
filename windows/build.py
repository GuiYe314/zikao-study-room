"""Build the standalone Windows launcher with Python 3 and .NET Framework."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

here = Path(__file__).resolve().parent
root = here.parent
source = root / "陕西升学资料"
version = json.loads((root / "version.json").read_text("utf-8"))["version"]
compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
with tempfile.TemporaryDirectory() as work:
    folder = Path(work)
    with zipfile.ZipFile(folder / "room.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in ("sql-wasm-inline.js", "textbooks.js", "sql.js-LICENSE.txt", "13013高级语言程序设计-16周学习卡.html", "2027陕西自考课程安排.pdf",
                     "陕西自考080901-2027考程与提醒.ics"):
            archive.write(source / name, name)
        archive.write(source / "13013高级语言程序设计-历年试题.html", "index.html")
    (folder / "Version.cs").write_text(
        '[assembly: System.Reflection.AssemblyVersion("' + version + '.0")]', encoding="ascii")
    subprocess.run([compiler, "/nologo", "/target:winexe", "/optimize+", "/codepage:65001",
                    "/reference:System.IO.Compression.dll", "/resource:room.zip,room.zip",
                    "/win32icon:" + str(here / "book.ico"),
                    "/out:" + str(root / "自考练习室.exe"), here / "Launcher.cs", "Version.cs"],
                   cwd=work, check=True)
