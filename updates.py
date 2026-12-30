import json
import re
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile
from urllib.request import Request, urlopen

VERSION = "0.3.1"
REPO = "CromBorw2e36/workstation-handover"


def version_parts(tag):
    if not re.fullmatch(r"v?[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Phiên bản trên GitHub chưa đúng định dạng.")
    return tuple(map(int, tag.lstrip("v").split(".")))


def latest_release():
    request = Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                      headers={"User-Agent": f"Ozigion/{VERSION}"})
    with urlopen(request, timeout=12) as response:
        release = json.load(response)
    tag = release["tag_name"]
    newer = version_parts(tag) > version_parts(VERSION)
    asset = f"Ozigion-{tag}-Windows-x64.zip"
    if not newer:
        return tag, None
    for item in release["assets"]:
        if item["name"] == asset and item["state"] == "uploaded":
            digest = item.get("digest") or ""
            if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
                break
            return tag, (f"https://github.com/{REPO}/releases/download/{tag}/{asset}",
                         digest[7:], item["size"])
    raise ValueError("Bản mới chưa có gói Windows x64 kèm mã kiểm tra. Hãy thử lại sau.")


def stage_update(asset, target):
    url, expected, size = asset
    stage = Path(tempfile.mkdtemp(prefix=".ozigion-update-", dir=target.parent))
    try:
        archive = stage / "update.zip"
        digest = hashlib.sha256()
        with urlopen(Request(url, headers={"User-Agent": "Ozigion"}), timeout=30) as source, archive.open("xb") as output:
            while block := source.read(256 * 1024):
                if output.tell() + len(block) > size:
                    raise ValueError("Gói cập nhật vượt kích thước công bố.")
                digest.update(block)
                output.write(block)
        if archive.stat().st_size != size or digest.hexdigest() != expected:
            raise ValueError("Gói cập nhật chưa khớp SHA-256. Hãy thử lại.")
        with ZipFile(archive) as package, package.open("Ozigion.exe") as exe, (stage / "new.exe").open("xb") as output:
            shutil.copyfileobj(exe, output)
        archive.unlink()
        return stage
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise


def install_update(stage, target):
    # The one-file bootloader can hold the old executable after the UI exits.
    script = r"""
$ErrorActionPreference='Stop'
$dir=$env:OZ_STAGE
$target=$env:OZ_TARGET
$new=Join-Path $dir 'new.exe'
$old=Join-Path $dir 'previous.exe'
try {
    for ($i=0; $i -lt 120; $i++) {
        try { [IO.File]::Replace($new,$target,$old); break }
        catch [IO.IOException] { if($i -eq 119){throw}; Start-Sleep -Milliseconds 500 }
    }
    try { Start-Process -FilePath $target -WorkingDirectory ([IO.Path]::GetDirectoryName($target)) }
    catch { [IO.File]::Replace($old,$target,$null); throw }
    [IO.File]::Delete($old)
} catch {
    Add-Type -AssemblyName System.Windows.Forms
    [Windows.Forms.MessageBox]::Show($_.Exception.Message,'Ozigion') | Out-Null
} finally {
    if(Test-Path -LiteralPath $new){[IO.File]::Delete($new)}
    if(-not (Test-Path -LiteralPath $old)){[IO.Directory]::Delete($dir)}
}
"""
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    subprocess.Popen([str(shell), "-NoProfile", "-NonInteractive", "-Command", script],
                     env={**os.environ, "OZ_STAGE": str(stage), "OZ_TARGET": str(target),
                          "PYINSTALLER_RESET_ENVIRONMENT": "1"},
                     creationflags=subprocess.CREATE_NO_WINDOW)
