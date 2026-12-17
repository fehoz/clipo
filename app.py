"""clipo - a clipboard history that watches copied text, lets you search, pin and re-copy entries."""
import json
import os
import time
import tkinter as tk
from tkinter import ttk

APP = "clipo"
POLL_MS = 700
PREVIEW = 90


def config_dir():
    """Return (and create) the per-user config directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, APP)
    os.makedirs(path, exist_ok=True)
    return path


class History:
    """Ordered clipboard entries. Each entry is {"text", "pinned", "time"}; pinned ones are never trimmed."""

    def __init__(self, limit=50, entries=None):
        self.limit = limit
        self.entries = entries or []

    def add(self, text):
        if not text.strip():
            return False
        pinned = False
        for entry in self.entries:
            if entry["text"] == text:
                pinned = entry["pinned"]
                self.entries.remove(entry)
                break
        self.entries.insert(0, {"text": text, "pinned": pinned, "time": time.time()})
        self.trim()
        return True

    def trim(self):
        loose = [e for e in self.entries if not e["pinned"]]
        for entry in loose[self.limit:]:
            self.entries.remove(entry)

    def visible(self, query=""):
        """Pinned entries first, then newest first, filtered case-insensitively."""
        query = query.lower()
        found = [e for e in self.entries if query in e["text"].lower()]
        return sorted(found, key=lambda e: not e["pinned"])

    def clear_unpinned(self):
        self.entries = [e for e in self.entries if e["pinned"]]


def one_line(text):
    flat = " ".join(text.split())
    return flat if len(flat) <= PREVIEW else flat[:PREVIEW - 1] + "…"


class Clipo(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=8)
        self.pack(fill="both", expand=True)
        self.root = root
        self.store = os.path.join(config_dir(), "history.json")
        saved = self.load()
        self.history = History(saved.get("limit", 50), saved.get("entries", []))
        self.query = tk.StringVar()
        self.limit = tk.StringVar(value=str(self.history.limit))
        self.paused = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Watching the clipboard.")
        self.shown = []
        self.last_seen = None
        self.build()
        self.query.trace_add("write", lambda *_: self.refresh())
        self.limit.trace_add("write", lambda *_: self.change_limit())
        root.bind("<Control-f>", lambda e: self.search.focus_set())
        root.bind("<Control-p>", lambda e: self.toggle_pin())
        root.bind("<Escape>", lambda e: self.query.set(""))
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()
        self.poll()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="Search").pack(side="left")
        self.search = ttk.Entry(top, textvariable=self.query, width=28)
        self.search.pack(side="left", padx=6)
        ttk.Checkbutton(top, text="Pause", variable=self.paused).pack(side="left")
        ttk.Button(top, text="Clear unpinned", command=self.clear).pack(side="right")
        ttk.Button(top, text="Delete", command=self.delete_selected).pack(side="right", padx=4)
        ttk.Button(top, text="Pin / unpin", command=self.toggle_pin).pack(side="right")
        self.tree = ttk.Treeview(self, columns=("pin", "text"), show="headings", height=14, selectmode="browse")
        self.tree.heading("pin", text="Pin")
        self.tree.heading("text", text="Click an entry to copy it back")
        self.tree.column("pin", width=40, anchor="center", stretch=False)
        self.tree.column("text", width=560)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Delete>", lambda e: self.delete_selected())
        self.tree.pack(fill="both", expand=True, pady=6)
        self.preview = tk.Text(self, height=5, wrap="word", state="disabled")
        self.preview.pack(fill="x")
        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=(6, 0))
        ttk.Label(bottom, textvariable=self.status).pack(side="left")
        ttk.Spinbox(bottom, from_=5, to=500, textvariable=self.limit, width=5).pack(side="right")
        ttk.Label(bottom, text="Keep last").pack(side="right", padx=4)

    def poll(self):
        if not self.paused.get():
            try:
                text = self.root.clipboard_get()
            except tk.TclError:
                text = None
            if text is not None and text != self.last_seen:
                self.last_seen = text
                if self.history.add(text):
                    self.refresh()
        self.root.after(POLL_MS, self.poll)

    def refresh(self):
        self.shown = self.history.visible(self.query.get())
        self.tree.delete(*self.tree.get_children())
        for n, entry in enumerate(self.shown):
            self.tree.insert("", "end", iid=str(n), values=("*" if entry["pinned"] else "", one_line(entry["text"])))
        self.status.set("%d of %d entries" % (len(self.shown), len(self.history.entries)))

    def current(self):
        selection = self.tree.selection()
        return self.shown[int(selection[0])] if selection else None

    def on_select(self, _event):
        entry = self.current()
        if entry is None:
            return
        self.last_seen = entry["text"]
        self.root.clipboard_clear()
        self.root.clipboard_append(entry["text"])
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", entry["text"])
        self.preview.config(state="disabled")
        self.status.set("Copied back to the clipboard.")

    def toggle_pin(self):
        entry = self.current()
        if entry:
            entry["pinned"] = not entry["pinned"]
            self.refresh()

    def delete_selected(self):
        entry = self.current()
        if entry:
            self.history.entries.remove(entry)
            self.refresh()

    def clear(self):
        self.history.clear_unpinned()
        self.refresh()

    def change_limit(self):
        try:
            self.history.limit = max(1, int(self.limit.get()))
        except ValueError:
            return
        self.history.trim()
        self.refresh()

    def load(self):
        try:
            with open(self.store, encoding="utf-8") as handle:
                data = json.load(handle)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def close(self):
        try:
            with open(self.store, "w", encoding="utf-8") as handle:
                json.dump({"limit": self.history.limit, "entries": self.history.entries}, handle)
        except OSError:
            pass
        self.root.destroy()


def main():
    root = tk.Tk()
    root.title("clipo")
    root.minsize(560, 460)
    Clipo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
