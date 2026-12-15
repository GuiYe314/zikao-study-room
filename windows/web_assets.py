"""Pin the exact Git blobs served by Pages. Stage content before running."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent

def git(*args):
    return subprocess.check_output(["git", *args], cwd=root)

assets = git("ls-files", "-z", "index.html", "陕西升学资料").decode().split("\0")
files = {}
for path in filter(None, assets):
    digest = hashlib.sha256(git("show", ":" + path)).digest()
    files[path] = "sha256-" + base64.b64encode(digest).decode()
manifest = json.dumps(files, ensure_ascii=False, indent=2)
bundle = hashlib.sha256(manifest.encode()).hexdigest()[:24]
worker = root / "sw.js"
source = worker.read_text("utf-8")
source = (source.split("// manifest\n")[0] + "// manifest\n" +
          f"const bundle = prefix + '{bundle}'\nconst files = {manifest}\n" +
          "// end\n" + source.split("// end\n")[1])
worker.write_bytes(source.encode())
