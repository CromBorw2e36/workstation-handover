import csv
import json
import os
import queue
import tempfile
import threading
import shutil
import sys
import tkinter as tk
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from tkinter import filedialog as fd, messagebox as mb, ttk
from tkinter.scrolledtext import ScrolledText

from storage import APP_ROOTS, CACHE, HOME, installed_names, process, scan, validate
from updates import VERSION, latest_release, stage_update, install_update


BUTTON_HELP = {
    "Bỏ chọn": "Bỏ toàn bộ lựa chọn để chọn lại từ đầu.",
    "+ Thư mục": "Chọn một thư mục cần kiểm kê. Nhấn lại để thêm vị trí khác.",
    "Loại trừ": "Chọn nhánh thư mục sẽ bỏ qua khi quét.",
    "Lưu mốc": "Lưu danh mục vừa quét thành JSON để lần sau so sánh. Nội dung tệp không được sao lưu.",
    "Đối chiếu mốc": "Sau khi quét lại, mở mốc JSON cũ để xem đường dẫn mới hoặc thuộc tính đã đổi.",
    "Quét": "Đọc thông tin các tệp trong phạm vi đã chọn. Bước này chỉ lập danh sách.",
    "Dừng quét": "Dừng đọc thêm tệp và giữ phần danh sách đã quét.",
    "Lọc": "Áp dụng từ khóa, số ngày và dung lượng tối thiểu. Xóa điều kiện rồi nhấn Lọc để hiện lại tất cả.",
    "Chọn tất cả kết quả": "Chọn mọi dòng đang hiển thị sau khi lọc.",
    "Chọn cache đã nhận diện": "Chọn các dòng có tên thư mục thường dùng cho cache. Hãy kiểm tra trước khi dọn.",
    "Mở vị trí": "Mở thư mục của dòng đã chọn trong File Explorer.",
    "Sao lưu": "Tạo bản sao đã kiểm tra tại nơi bạn chọn và giữ tệp gốc.",
    "Chỉ dọn": "Xem lại danh sách trước khi xác nhận xóa vĩnh viễn.",
    "Sao lưu rồi dọn": "Sao lưu, kiểm tra bản sao rồi xóa từng tệp nguồn đủ điều kiện.",
    "Nhật ký phiên": "Xem kết quả từng tệp. Dùng Xuất CSV để giữ báo cáo trước khi thoát.",
    "Xuất CSV": "Lưu nhật ký phiên thành bảng để mở lại sau.",
    "Quay lại": "Đóng danh sách xem trước và trở về chọn tệp.",
    "Kiểm tra cập nhật": "Đối chiếu phiên bản đang chạy với bản phát hành trên GitHub.",
}


def date(ns):
    return datetime.fromtimestamp(ns / 1e9).strftime("%Y-%m-%d %H:%M")


def size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:,.1f} {unit}"
        n /= 1024


class Workspace:
    def __init__(self, window):
        self.w = window
        assets = Path(__file__).resolve().parent / "assets"
        window.iconbitmap(default=str(assets / "ozigion.ico"))
        self.images = {name: tk.PhotoImage(file=assets / (name + ".png"))
                       for name in ("brand", "files", "apps", "history", "update")}
        window.title("Ozigion • Không gian cá nhân")
        window.geometry("1240x780")
        self.events = queue.Queue()
        self.busy = False
        self.stop = threading.Event()
        self.files, self.groups, self.old = {}, {}, {}
        self.roots, self.exclude, self.log = [], [], []
        self.names = set()
        self.mode = ""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background="#f5f5f7")
        style.configure("TButton", padding=(9, 6), borderwidth=0, background="#e8e8ed")
        style.configure("Accent.TButton", background="#0069cf", foreground="white")
        style.map("Accent.TButton", background=[("active", "#0055aa")])
        style.configure("Treeview", rowheight=29, fieldbackground="white", borderwidth=0)
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 23))
        main = ttk.Frame(window, padding=20)
        main.pack(fill="both", expand=True)
        nav = ttk.Frame(main)
        nav.pack(fill="x")
        ttk.Label(nav, image=self.images["brand"]).pack(side="left")
        ttk.Label(nav, text="Ozigion", font=("Segoe UI Semibold", 17)).pack(side="left", padx=(9, 24))
        for title, icon in (("Tệp của tôi", "files"), ("Dọn ứng dụng", "apps")):
            self.btn(nav, title, lambda t=title: self.switch(t), icon=icon)
        self.btn(nav, "Nhật ký phiên", self.report, icon="history")
        self.btn(nav, "Hướng dẫn (F1)", self.help_window)
        window.bind("<F1>", lambda _: self.help_window())
        ttk.Button(nav, text="Kiểm tra cập nhật", image=self.images["update"], compound="left",
                   command=self.check_update).pack(side="right")
        ttk.Label(nav, text=f"v{VERSION}").pack(side="right", padx=10)
        self.title = ttk.Label(main, style="Title.TLabel")
        self.title.pack(anchor="w", pady=(18, 8))
        self.scope = ttk.Frame(main)
        self.scope.pack(fill="x")
        self.info = ttk.Label(main, wraplength=1080)
        self.info.pack(anchor="w", pady=8)
        filters = ttk.Frame(main)
        filters.pack(fill="x")
        self.query = tk.StringVar()
        ttk.Label(filters, text="Tìm tên, đường dẫn hoặc loại tệp").pack(side="left")
        entry = ttk.Entry(filters, textvariable=self.query, width=34)
        entry.pack(side="left", padx=8)
        entry.bind("<Return>", lambda _: self.render())
        self.days = tk.StringVar()
        ttk.Label(filters, text="Sửa trong số ngày").pack(side="left")
        ttk.Entry(filters, textvariable=self.days, width=5).pack(side="left", padx=5)
        self.minimum = tk.StringVar()
        ttk.Label(filters, text="Từ MB").pack(side="left")
        ttk.Entry(filters, textvariable=self.minimum, width=5).pack(side="left", padx=5)
        self.btn(filters, "Lọc", self.render)
        self.btn(filters, "Chọn tất cả kết quả", lambda: self.tree.selection_set(self.tree.get_children()))
        self.btn(filters, "Mở vị trí", self.open_location)
        frame = ttk.Frame(main)
        frame.pack(fill="both", expand=True, pady=10)
        self.tree = ttk.Treeview(frame, columns=("path", "kind", "bytes", "time", "change"), show="headings", selectmode="extended")
        bar = ttk.Scrollbar(frame, command=self.tree.yview)
        bar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(fill="both", expand=True)
        self.sort = "path"
        self.reverse = False
        for col, title, width in zip(self.tree["columns"], ["Đường dẫn", "Phân loại", "Dung lượng", "Sửa lần cuối", "Trạng thái"], [430, 130, 90, 125, 150]):
            self.tree.heading(col, text=title, command=lambda c=col: self.order(c))
            self.tree.column(col, width=width, minwidth=65)
        actions = ttk.Frame(main)
        actions.pack(fill="x")
        self.selection_summary = ttk.Label(actions)
        self.selection_summary.pack(side="right", padx=8)
        self.tree.bind("<<TreeviewSelect>>", self.update_selection)
        for label, backup, clean in [("Sao lưu", True, False), ("Chỉ dọn", False, True), ("Sao lưu rồi dọn", True, True)]:
            self.btn(actions, label, lambda b=backup, c=clean: self.action(b, c))
        self.btn(actions, "Bỏ chọn", lambda: self.tree.selection_set(()))
        self.status = ttk.Label(main)
        self.status.pack(anchor="w", pady=(10, 0))
        self.hint = ttk.Label(main, foreground="#364c68", wraplength=1050)
        self.hint.pack(anchor="w")
        self.switch("Tệp của tôi")
        window.after(100, self.poll)
        window.protocol("WM_DELETE_WINDOW", lambda: mb.showinfo("Đang xử lý", "Hãy đợi thao tác hoàn tất.") if self.busy else window.destroy())

    def btn(self, parent, label, fn, accent=False, icon=None):
        button = ttk.Button(parent, text=label, command=fn, image=self.images[icon] if icon else "",
                            compound="left", style="Accent.TButton" if accent else "TButton")
        button.pack(side="left", padx=(0, 5))
        if label in BUTTON_HELP:
            for event in ("<Enter>", "<FocusIn>"):
                button.bind(event, lambda _: self.hint.configure(text=BUTTON_HELP[label]))

    def help_window(self):
        top = tk.Toplevel(self.w)
        top.title("Hướng dẫn sử dụng Ozigion")
        top.geometry("730x520")
        frame = ttk.Frame(top, padding=18)
        frame.pack(fill="both", expand=True)
        guide = (Path(__file__).resolve().parent / "docs" / "huong-dan.md").read_text(encoding="utf-8")
        sections = {}
        for section in guide.split("\n## ")[1:]:
            heading, body = section.split("\n", 1)
            sections[heading] = body.strip()
        sections["Tra cứu các nút"] = "\n\n".join(f"{label}\n{hint}" for label, hint in BUTTON_HELP.items())
        ttk.Label(frame, text="Bạn muốn làm gì?", style="Title.TLabel").pack(anchor="w")
        menu = ttk.Combobox(frame, values=list(sections), state="readonly")
        menu.pack(fill="x", pady=10)
        body = ScrolledText(frame, wrap="word", font=("Segoe UI", 11), padx=16, pady=12,
                            spacing3=5, relief="flat")
        body.pack(fill="both", expand=True)
        def show(*_):
            body.configure(state="normal")
            body.delete("1.0", "end")
            body.insert("1.0", sections[menu.get()])
            body.configure(state="disabled")
            body.yview_moveto(0)
        menu.current(3 if self.apps else 0)
        menu.bind("<<ComboboxSelected>>", show)
        show()
        top.bind("<Escape>", lambda _: top.destroy())

    def check_update(self):
        if self.busy:
            return mb.showinfo("Cập nhật", "Hãy đợi thao tác hiện tại hoàn tất.")

        def check():
            try:
                tag, asset = latest_release()
                if asset and not getattr(sys, "frozen", False):
                    raise ValueError("Bản chạy từ mã nguồn dùng git pull để cập nhật.")
                return tag, stage_update(asset, Path(sys.executable)) if asset else None
            except (OSError, KeyError, TypeError, ValueError) as ex:
                raise ValueError(f"Chưa kiểm tra được phiên bản. Vui lòng thử lại. {ex}") from ex

        def show(result):
            tag, stage = result
            if stage is None:
                self.status.configure(text=f"Bạn đang dùng v{VERSION}. Bản phát hành trên GitHub: {tag}.")
                return
            if mb.askyesno("Cập nhật Ozigion", f"Đã tải và kiểm tra bản {tag}. Cài đặt và mở lại Ozigion ngay?\n\n"
                           "Phiên làm việc sẽ đóng. Nếu cần xuất nhật ký, chọn No rồi cập nhật lại sau."):
                try:
                    install_update(stage, Path(sys.executable))
                except OSError as ex:
                    shutil.rmtree(stage, ignore_errors=True)
                    return mb.showerror("Cập nhật Ozigion", str(ex))
                self.w.destroy()
            else:
                shutil.rmtree(stage, ignore_errors=True)
                self.status.configure(text="Đã hoãn cập nhật.")
        self.run(check, show)
        self.status.configure(text="Đang kiểm tra và tải bản mới nếu có…")

    def switch(self, mode):
        if self.busy:
            return
        self.mode = mode
        self.apps = mode == "Dọn ứng dụng"
        self.hint.configure(text="Bắt đầu bằng Quét, chọn một dòng rồi nhấn Mở vị trí để xem thư mục."
                            if self.apps else "Bắt đầu bằng + Thư mục → Quét → chọn tệp. Nhấn F1 để xem từng bước.")
        self.files, self.groups = {}, {}
        self.title.configure(text=mode)
        for widget in self.scope.winfo_children():
            widget.destroy()
        if not self.apps:
            self.btn(self.scope, "+ Thư mục", lambda: self.add(self.roots))
            self.btn(self.scope, "Loại trừ", lambda: self.add(self.exclude))
            self.btn(self.scope, "Lưu mốc", self.snapshot)
            self.btn(self.scope, "Đối chiếu mốc", self.compare)
        self.btn(self.scope, "Quét", self.start_scan, True)
        self.btn(self.scope, "Dừng quét", self.stop.set)
        if self.apps:
            self.btn(self.scope, "Chọn cache đã nhận diện", self.select_cache)
        self.describe()
        self.render()

    def describe(self):
        text = "Quét LocalAppData và Roaming AppData • Nhóm theo thư mục chứa tệp." if self.apps else "Phạm vi: " + (", ".join(map(str, self.roots)) or "Chọn một hoặc nhiều thư mục trong hồ sơ Windows.")
        if not self.apps and self.exclude:
            text += "   Bỏ qua: " + ", ".join(map(str, self.exclude))
        self.info.configure(text=text)

    def add(self, target):
        if self.busy:
            return
        value = fd.askdirectory(initialdir=HOME)
        if value:
            p = Path(value)
            if not p.is_relative_to(HOME):
                return mb.showinfo("Phạm vi", "Chọn thư mục trong " + str(HOME))
            if p not in target:
                target.append(p)
            self.files = {}
            self.render()
            self.describe()

    def run(self, worker, done):
        if self.busy:
            return
        self.busy = True
        self.done = done
        self.stop.clear()
        self.status.configure(text="Đang xử lý…")
        def job():
            try:
                self.events.put(("done", worker()))
            except Exception as ex:
                self.events.put(("error", str(ex)))
        threading.Thread(target=job, daemon=True).start()

    def poll(self):
        while not self.events.empty():
            event, value = self.events.get()
            if event == "progress":
                self.status.configure(text=f"Đang quét • {value:,} tệp")
            else:
                self.busy = False
                if event == "done":
                    self.done(value)
                else:
                    self.status.configure(text=value)
        self.w.after(100, self.poll)

    def start_scan(self):
        roots = APP_ROOTS if self.apps else self.roots
        if not roots:
            return mb.showinfo("Phạm vi", "Chọn thư mục trước khi quét.")
        def work():
            items, errors = scan(roots, [] if self.apps else self.exclude, self.stop.is_set, lambda n: self.events.put(("progress", n)))
            return items, errors, installed_names() if self.apps else set()
        def done(result):
            self.files, errors, self.names = result
            self.complete = not self.stop.is_set() and not errors
            for p, msg in errors:
                self.record(p, "Bỏ qua khi quét", msg)
            self.render()
            self.status.configure(text=f"{len(self.files):,} tệp • {len(errors)} mục bỏ qua" + (" • Đã dừng" if self.stop.is_set() else ""))
        self.run(work, done)

    def order(self, col):
        self.reverse = not self.reverse if self.sort == col else False
        self.sort = col
        self.render()

    def render(self):
        try:
            days = int(self.days.get() or 0)
            minimum = float(self.minimum.get() or 0) * 1024 ** 2
            if days < 0 or minimum < 0:
                raise ValueError()
        except ValueError:
            return mb.showinfo("Bộ lọc", "Nhập số ngày nguyên và dung lượng MB từ 0 trở lên.")
        cutoff = (datetime.now().timestamp() - days * 86400) * 1e9 if days else 0
        q = self.query.get().casefold()
        self.tree.delete(*self.tree.get_children())
        self.groups = defaultdict(list)
        for p in self.files:
            group = str(Path(p).parent) if self.apps else p
            self.groups[group].append(p)
        rows = []
        for g, paths in self.groups.items():
            folder = Path(g)
            kind = folder.suffix or "Tệp"
            change = ""
            if self.apps:
                relative = next(folder.relative_to(r) for r in APP_ROOTS if folder.is_relative_to(r))
                kind = "Cache theo tên" if any(s.casefold() in CACHE for s in relative.parts[1:]) else "Chưa phân loại"
                name = relative.parts[0].casefold() if relative.parts else ""
                change = "Có tên trùng ứng dụng" if name in self.names else "Có thể còn sót"
            elif self.old:
                change = "Mới thấy" if g not in self.old else ("Đã thay đổi" if self.old[g] != self.files[g] else "Như mốc cũ")
            total = sum(self.files[p][0] for p in paths)
            latest = max(self.files[p][1] for p in paths)
            if total >= minimum and latest >= cutoff and q in (g + kind + change).casefold():
                rows.append((g, kind, total, latest, change))
        idx = self.tree["columns"].index(self.sort)
        for g, kind, total, latest, change in sorted(rows, key=lambda row: row[idx], reverse=self.reverse):
            self.tree.insert("", "end", iid=g, values=(g, kind, size(total), date(latest), change))
        self.status.configure(text=f"{len(rows):,} kết quả • Ctrl hoặc Shift để chọn nhiều mục")
        self.update_selection()

    def select_cache(self):
        self.tree.selection_set([g for g in self.tree.get_children() if self.tree.set(g, "kind") == "Cache theo tên"])

    def update_selection(self, event=None):
        count = total = 0
        for group in self.tree.selection():
            paths = self.groups[group]
            count += len(paths)
            total += sum(self.files[p][0] for p in paths)
        self.selection_summary.configure(text=f"Đã chọn {count:,} tệp • {size(total)}")

    def open_location(self):
        selected = self.tree.selection()
        if selected:
            folder = Path(selected[0])
            os.startfile(folder if self.apps else folder.parent)

    def snapshot(self):
        if self.busy or not self.files:
            return
        name = fd.asksaveasfilename(defaultextension=".json")
        if name:
            Path(name).write_text(json.dumps(dict(time=datetime.now().isoformat(), files=self.files, roots=list(map(str, self.roots)), excluded=list(map(str, self.exclude)))), encoding="utf8")

    def compare(self):
        if self.busy:
            return
        name = fd.askopenfilename(filetypes=[("Mốc quét", "*.json")])
        if name:
            try:
                data = json.loads(Path(name).read_text(encoding="utf8"))
                old = data["files"]
                if not isinstance(old, dict):
                    raise ValueError("Sai định dạng")
                self.old = old
                self.render()
                if self.files:
                    missing = set(old).difference(self.files)
                    for p in missing:
                        self.record(p, "Đối chiếu", "Chưa thấy trong kết quả hiện tại")
                    self.status.configure(text=f"Mốc {data['time']} • {len(missing)} đường dẫn cũ chưa thấy. Chi tiết trong nhật ký.")
            except (ValueError, KeyError, OSError) as ex:
                mb.showerror("Mốc quét", str(ex))

    def record(self, path, action, result, checksum=""):
        self.log.append((datetime.now().isoformat(timespec="seconds"), path, action, result, checksum))

    def report(self):
        top = tk.Toplevel(self.w)
        top.title("Nhật ký phiên")
        box = tk.Text(top, wrap="none", width=110, height=24)
        box.pack(fill="both", expand=True)
        for row in self.log:
            box.insert("end", "  •  ".join(row) + "\n")
        box.configure(state="disabled")
        def export():
            name = fd.asksaveasfilename(parent=top, defaultextension=".csv")
            if name:
                with open(name, "w", encoding="utf-8-sig", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Thời gian", "Đường dẫn", "Thao tác", "Kết quả", "SHA-256"])
                    for row in self.log:
                        writer.writerow(["'" + s if s.startswith(("=", "+", "-", "@")) else s for s in row])
        self.btn(top, "Xuất CSV", export)

    def action(self, backup, clean):
        if self.busy:
            return
        paths = [p for group in self.tree.selection() for p in self.groups[group]]
        if not paths:
            return mb.showinfo("Chọn dữ liệu", "Chọn tệp hoặc thư mục trong bảng trước.")
        destination = fd.askdirectory(title="Nơi lưu bản sao được phép") if backup else None
        if backup and not destination:
            return
        label = "Sao lưu rồi xóa" if backup and clean else ("Xóa" if clean else "Sao lưu")
        top = tk.Toplevel(self.w)
        top.title("Xem lại lựa chọn")
        top.transient(self.w)
        top.grab_set()
        total = sum(self.files[p][0] for p in paths)
        ttk.Label(top, padding=12, text=f"{label} • {len(paths):,} tệp • {size(total)}" + (" • Xóa vĩnh viễn" if clean else "")).pack()
        if destination:
            ttk.Label(top, text="Nơi sao lưu: " + destination).pack()
        search = ttk.Frame(top, padding=6)
        search.pack(fill="x")
        ttk.Label(search, text="Tìm trong danh sách").pack(side="left")
        term = ttk.Entry(search, width=32)
        term.pack(side="left", padx=6)
        feedback = ttk.Label(search)
        box = ScrolledText(top, height=15, width=90)
        box.pack(fill="both", expand=True)
        box.insert("end", "\n".join(paths))
        box.configure(state="disabled")
        box.tag_configure("match", background="#ffe4a1")
        def find_next(event=None):
            previous = box.tag_ranges("match")
            start = previous[-1] if previous else "1.0"
            box.tag_remove("match", "1.0", "end")
            query = term.get().strip()
            if not query:
                feedback.configure(text="")
                return
            length = tk.IntVar()
            options = dict(nocase=True, count=length, stopindex="end", exact=True)
            pos = box.search(query, start, **options) or box.search(query, "1.0", **options)
            if pos:
                box.tag_add("match", pos, f"{pos}+{length.get()}c")
                box.see(pos)
            feedback.configure(text="" if pos else "Không tìm thấy")
        ttk.Button(search, text="Tìm tiếp", command=find_next).pack(side="left")
        feedback.pack(side="left", padx=6)
        term.bind("<Return>", find_next)
        def confirm():
            top.destroy()
            def work():
                dest = Path(tempfile.mkdtemp(prefix="Ozigion-", dir=destination)) if destination else None
                removed, successes = [], 0
                for p in paths:
                    try:
                        checksum = process(Path(p), self.files[p], dest, clean)
                        self.record(p, label, str(dest / Path(p).relative_to(HOME)) if dest else "Đã xóa", checksum)
                        successes += 1
                        if clean:
                            removed.append(p)
                    except (OSError, ValueError) as ex:
                        self.record(p, label, str(ex))
                if clean and self.apps:
                    for folder in sorted({Path(p).parent for p in removed}, key=lambda f: -len(f.parts)):
                        if folder in APP_ROOTS:
                            continue
                        try:
                            validate(folder)
                            folder.rmdir()
                        except OSError:
                            pass
                return removed, successes
            def done(result):
                removed, count = result
                freed = sum(self.files[p][0] for p in removed)
                for p in removed:
                    self.files.pop(p)
                self.render()
                self.status.configure(text=f"Hoàn tất {count}/{len(paths)} tệp • Đã xóa {size(freed)} • Xem nhật ký phiên")
            self.run(work, done)
        self.btn(top, "Quay lại", top.destroy)
        self.btn(top, "Xác nhận " + label.lower(), confirm, True)


if __name__ == "__main__":
    window = tk.Tk()
    Workspace(window)
    window.mainloop()
