import hashlib
import os
import shutil
import stat
import winreg
from pathlib import Path

HOME = Path.home()
APP_ROOTS = [Path(os.environ[k]) for k in ("LOCALAPPDATA", "APPDATA")]
CACHE = {"cache", "code cache", "gpucache", "shadercache", "cache_data"}
SYNC = [Path(v) for k, v in os.environ.items() if k.lower().startswith("onedrive") and v]


def validate(path):
    if not path.is_relative_to(HOME) or ".." in path.parts:
        raise ValueError("Ngoài hồ sơ Windows")
    for part in (path, *path.parents):
        if part.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Bỏ qua liên kết hoặc tệp đám mây")
        if part == HOME:
            break


def stamp(path):
    s = path.stat()
    return [s.st_size, s.st_mtime_ns, s.st_ino]


def installed_names():
    names = set()
    key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for view in (winreg.KEY_WOW64_32KEY, winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(hive, key, 0, winreg.KEY_READ | view) as base:
                    for i in range(winreg.QueryInfoKey(base)[0]):
                        try:
                            with winreg.OpenKey(base, winreg.EnumKey(base, i)) as entry:
                                names.add(winreg.QueryValueEx(entry, "DisplayName")[0].casefold())
                        except OSError:
                            continue
            except OSError:
                continue
    return names


def scan(roots, excluded, stopped, progress):
    items, errors = {}, []
    pending = list(roots)
    visited = set()
    while pending and not stopped():
        folder = pending.pop()
        if folder in visited or any(folder.is_relative_to(e) for e in excluded):
            continue
        visited.add(folder)
        try:
            validate(folder)
            with os.scandir(folder) as entries:
                for entry in entries:
                    if stopped():
                        break
                    p = Path(entry.path)
                    try:
                        s = entry.stat(follow_symlinks=False)
                        if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            raise ValueError("Liên kết hoặc dữ liệu đám mây")
                        if entry.is_dir(follow_symlinks=False):
                            pending.append(p)
                        elif entry.is_file(follow_symlinks=False):
                            items[str(p)] = [s.st_size, s.st_mtime_ns, s.st_ino]
                    except (ValueError, OSError) as ex:
                        errors.append((str(p), str(ex)))
            if len(visited) % 40 == 0:
                progress(len(items))
        except (ValueError, OSError) as ex:
            errors.append((str(folder), str(ex)))
    return items, errors


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def process(path, expected, destination, clean):
    validate(path)
    if stamp(path) != expected:
        raise ValueError("Tệp đã thay đổi sau khi quét")
    checksum = ""
    if destination:
        target = destination / path.relative_to(HOME)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            try:
                with path.open("rb") as source:
                    shutil.copyfileobj(source, output)
            except BaseException:
                output.close()
                target.unlink()
                raise
        checksum = digest(target)
        if checksum != digest(path) or stamp(path) != expected:
            target.unlink()
            raise ValueError("Bản sao chưa khớp")
        shutil.copystat(path, target)
    if clean:
        validate(path)
        if any(path.is_relative_to(root) for root in SYNC):
            raise ValueError("Bỏ qua xóa trong thư mục OneDrive")
        if stamp(path) != expected or (checksum and digest(path) != checksum):
            raise ValueError("Tệp đã thay đổi trước khi xóa")
        path.unlink()
    return checksum
