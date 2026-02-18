#!/usr/bin/env python3
"""
AI Classes Weekly Schedule Widget for macOS
============================================
Floating always-on-top desktop widget pinned to the top-left corner.

Topic rules:
  - Sunday, Tuesday, Wednesday  →  current week's topic
  - Monday                      →  topic from 2 weeks ago (auto-calculated)

Data is persisted in ~/.config/ai_classes/topics.json.
"""

import tkinter as tk
import json
from datetime import datetime, timedelta, date
from pathlib import Path

# ── Storage ───────────────────────────────────────────────────────────────────
DATA_DIR  = Path.home() / ".config" / "ai_classes"
DATA_FILE = DATA_DIR / "topics.json"

# ── Layout ────────────────────────────────────────────────────────────────────
WIDGET_WIDTH = 310
CORNER_X     = 14
CORNER_Y     = 50       # below the macOS menu bar (~25 px tall)
REFRESH_MS   = 30_000   # redraw interval in milliseconds

# ── Colour palette (GitHub-dark inspired) ────────────────────────────────────
C = {
    "bg":           "#0d1117",
    "card":         "#161b22",
    "card_alt":     "#21262d",
    "border":       "#30363d",
    "accent":       "#58a6ff",
    "gold":         "#e3b341",
    "text":         "#c9d1d9",
    "text_dim":     "#8b949e",
    "text_muted":   "#484f58",
    "today_bg":     "#0c2d48",
    "today_border": "#58a6ff",
    "badge_bg":     "#1f6feb",
    "red":          "#ff7b72",
    "green":        "#56d364",
    "white":        "#f0f6fc",
    "sep":          "#21262d",
    "entry_bg":     "#21262d",
    "btn_save_bg":  "#1f6feb",
}

# ── Class schedule ────────────────────────────────────────────────────────────
# Python weekday():  Monday=0, Tuesday=1, Wednesday=2, …, Sunday=6
CLASS_DAYS = [
    (6, "Sunday",    "9:00 AM – 12:00 PM"),
    (0, "Monday",    "11:30 AM – 2:30 PM"),
    (1, "Tuesday",   "9:00 AM – 12:00 PM"),
    (2, "Wednesday", "9:00 AM – 12:00 PM"),
]
CLASS_DAY_NUMS = {d[0] for d in CLASS_DAYS}


# ── Helpers ───────────────────────────────────────────────────────────────────

def current_sunday(ref: date | None = None) -> date:
    """Return the Sunday that starts the current (or ref) week."""
    d = ref or datetime.now().date()
    # weekday() Mon=0…Sun=6  →  days to roll back to Sunday:
    return d - timedelta(days=(d.weekday() + 1) % 7)


def week_key(sun: date) -> str:
    return sun.strftime("%Y-%m-%d")


def load_topics() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except Exception:
            pass
    return {}


def save_topics(topics: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(topics, indent=2, sort_keys=True))


# ── Widget ────────────────────────────────────────────────────────────────────

class ScheduleWidget:
    def __init__(self, root: tk.Tk) -> None:
        self.root    = root
        self.topics  = load_topics()
        self._editing = False
        self._drag_x  = 0
        self._drag_y  = 0

        self._setup_window()
        self._build_ui()
        self._refresh()

    # ── Window setup ──────────────────────────────────────────────────────────

    def _setup_window(self) -> None:
        self.root.overrideredirect(True)           # no title bar / decorations
        self.root.geometry(f"+{CORNER_X}+{CORNER_Y}")
        self.root.configure(bg=C["bg"])
        self.root.wm_attributes("-topmost", True)  # always on top
        self.root.wm_attributes("-alpha", 0.96)    # very slight transparency

        # macOS: keep window above everything on all Spaces
        try:
            self.root.wm_attributes("-type", "utility")
        except tk.TclError:
            pass

        # Dragging — attached later to the drag handle
        self.root.bind("<ButtonPress-1>",  self._drag_start)
        self.root.bind("<B1-Motion>",      self._drag_move)

    def _drag_start(self, event: tk.Event) -> None:
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def _drag_move(self, event: tk.Event) -> None:
        x = max(0, event.x_root - self._drag_x)
        y = max(0, event.y_root - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # Thin outer border frame
        border = tk.Frame(
            self.root,
            bg=C["border"],
            padx=1, pady=1,
        )
        border.pack(fill="both", expand=True)

        body = tk.Frame(border, bg=C["bg"], padx=14, pady=12)
        body.pack(fill="both", expand=True)

        self._build_header(body)
        self._sep(body)
        self._build_topic_block(body)
        self._build_edit_row(body)
        self._sep(body, gap=8)
        self._build_schedule(body)

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self, parent: tk.Frame) -> None:
        row = tk.Frame(parent, bg=C["bg"])
        row.pack(fill="x", pady=(0, 2))

        tk.Label(
            row,
            text="AI CLASSES",
            font=("Helvetica Neue", 13, "bold"),
            fg=C["white"],
            bg=C["bg"],
        ).pack(side="left")

        close = tk.Label(
            row,
            text="✕",
            font=("Helvetica Neue", 13),
            fg=C["text_muted"],
            bg=C["bg"],
            cursor="hand2",
        )
        close.pack(side="right")
        close.bind("<Button-1>", lambda _e: self.root.destroy())
        close.bind("<Enter>",    lambda _e: close.config(fg=C["red"]))
        close.bind("<Leave>",    lambda _e: close.config(fg=C["text_muted"]))

        self._week_lbl = tk.Label(
            parent,
            text="",
            font=("Helvetica Neue", 9),
            fg=C["text_muted"],
            bg=C["bg"],
            anchor="w",
        )
        self._week_lbl.pack(fill="x", pady=(0, 6))

    # ── Current topic ─────────────────────────────────────────────────────────

    def _build_topic_block(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="THIS WEEK'S TOPIC",
            font=("Helvetica Neue", 8, "bold"),
            fg=C["text_muted"],
            bg=C["bg"],
            anchor="w",
        ).pack(fill="x", pady=(6, 0))

        self._topic_lbl = tk.Label(
            parent,
            text="",
            font=("Helvetica Neue", 15, "bold"),
            fg=C["accent"],
            bg=C["bg"],
            anchor="w",
            wraplength=WIDGET_WIDTH - 28,
            justify="left",
        )
        self._topic_lbl.pack(fill="x", pady=(3, 8))

    # ── Edit topic row ────────────────────────────────────────────────────────

    def _build_edit_row(self, parent: tk.Frame) -> None:
        self._edit_frame = tk.Frame(parent, bg=C["bg"])
        self._edit_frame.pack(fill="x", pady=(0, 6))

        # "Edit Topic" link-style button (always visible)
        self._edit_btn = tk.Label(
            self._edit_frame,
            text="✎  Edit Topic",
            font=("Helvetica Neue", 9),
            fg=C["accent"],
            bg=C["bg"],
            cursor="hand2",
        )
        self._edit_btn.pack(side="left")
        self._edit_btn.bind("<Button-1>", lambda _e: self._toggle_edit())
        self._edit_btn.bind("<Enter>",    lambda _e: self._edit_btn.config(fg=C["white"]))
        self._edit_btn.bind("<Leave>",    lambda _e: self._edit_btn.config(fg=C["accent"]))

        # Entry field (hidden until edit mode)
        self._entry = tk.Entry(
            self._edit_frame,
            font=("Helvetica Neue", 11),
            bg=C["entry_bg"],
            fg=C["text"],
            insertbackground=C["text"],
            relief="flat",
            bd=5,
            width=18,
        )

        # Save button
        self._save_btn = tk.Label(
            self._edit_frame,
            text="Save",
            font=("Helvetica Neue", 9, "bold"),
            fg=C["white"],
            bg=C["btn_save_bg"],
            cursor="hand2",
            padx=10,
            pady=3,
        )
        self._save_btn.bind("<Button-1>", lambda _e: self._save_topic())
        self._save_btn.bind("<Enter>",    lambda _e: self._save_btn.config(bg=C["accent"]))
        self._save_btn.bind("<Leave>",    lambda _e: self._save_btn.config(bg=C["btn_save_bg"]))

        # Cancel button
        self._cancel_btn = tk.Label(
            self._edit_frame,
            text="Cancel",
            font=("Helvetica Neue", 9),
            fg=C["text_dim"],
            bg=C["bg"],
            cursor="hand2",
            padx=6,
        )
        self._cancel_btn.bind("<Button-1>", lambda _e: self._cancel_edit())

    # ── Schedule cards ────────────────────────────────────────────────────────

    def _build_schedule(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="WEEKLY SCHEDULE",
            font=("Helvetica Neue", 8, "bold"),
            fg=C["text_muted"],
            bg=C["bg"],
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self._day_widgets: dict[int, dict] = {}
        for day_num, day_name, time_str in CLASS_DAYS:
            self._day_widgets[day_num] = self._build_day_card(
                parent, day_num, day_name, time_str
            )

    def _build_day_card(
        self,
        parent: tk.Frame,
        day_num: int,
        day_name: str,
        time_str: str,
    ) -> dict:
        outer = tk.Frame(
            parent,
            bg=C["border"],
            padx=1, pady=1,
        )
        outer.pack(fill="x", pady=2)

        card = tk.Frame(outer, bg=C["card"], padx=10, pady=8)
        card.pack(fill="x")

        # Top row: day name | TODAY badge | time
        row1 = tk.Frame(card, bg=C["card"])
        row1.pack(fill="x")

        day_lbl = tk.Label(
            row1,
            text=day_name.upper(),
            font=("Helvetica Neue", 10, "bold"),
            fg=C["text"],
            bg=C["card"],
            anchor="w",
        )
        day_lbl.pack(side="left")

        today_badge = tk.Label(
            row1,
            text="  TODAY  ",
            font=("Helvetica Neue", 7, "bold"),
            fg=C["white"],
            bg=C["badge_bg"],
        )
        # packed conditionally in _refresh

        time_lbl = tk.Label(
            row1,
            text=time_str,
            font=("Helvetica Neue", 8),
            fg=C["text_dim"],
            bg=C["card"],
            anchor="e",
        )
        time_lbl.pack(side="right")

        # Topic row
        topic_var = tk.StringVar(value="—")
        topic_lbl = tk.Label(
            card,
            textvariable=topic_var,
            font=("Helvetica Neue", 9),
            fg=C["text_muted"],
            bg=C["card"],
            anchor="w",
            wraplength=WIDGET_WIDTH - 50,
            justify="left",
        )
        topic_lbl.pack(fill="x", pady=(2, 0))

        # Monday note (shown below topic)
        note_lbl = tk.Label(
            card,
            text="↩  2 weeks behind schedule",
            font=("Helvetica Neue", 8),
            fg=C["text_muted"],
            bg=C["card"],
            anchor="w",
        )
        if day_num == 0:      # Monday only
            note_lbl.pack(fill="x", pady=(1, 0))

        return {
            "outer":       outer,
            "card":        card,
            "row1":        row1,
            "day_lbl":     day_lbl,
            "time_lbl":    time_lbl,
            "today_badge": today_badge,
            "topic_var":   topic_var,
            "topic_lbl":   topic_lbl,
            "note_lbl":    note_lbl,
        }

    # ── Separator helper ──────────────────────────────────────────────────────

    def _sep(self, parent: tk.Frame, gap: int = 0) -> None:
        tk.Frame(parent, height=1, bg=C["sep"]).pack(
            fill="x", pady=(gap, 0)
        )

    # ── Refresh / display logic ───────────────────────────────────────────────

    def _refresh(self) -> None:
        today    = datetime.now().date()
        today_wd = today.weekday()   # Mon=0 … Sun=6
        cur_sun  = current_sunday(today)

        # Header
        self._week_lbl.config(
            text=f"Week of {cur_sun.strftime('%B %d, %Y')}"
        )

        # Topics
        cur_topic = self._get_topic(cur_sun)
        mon_topic = self._get_topic(cur_sun - timedelta(weeks=2))

        self._topic_lbl.config(text=cur_topic)

        day_topics = {
            6: cur_topic,
            0: mon_topic,
            1: cur_topic,
            2: cur_topic,
        }

        for day_num, wds in self._day_widgets.items():
            topic    = day_topics[day_num]
            is_today = (day_num == today_wd)

            wds["topic_var"].set(topic)

            # Colours
            if is_today:
                bg        = C["today_bg"]
                day_fg    = C["accent"]
                topic_fg  = C["text_dim"]
                border_bg = C["today_border"]
            else:
                bg        = C["card"]
                day_fg    = C["text"]
                topic_fg  = C["text_muted"]
                border_bg = C["border"]

            for widget in (
                wds["card"], wds["row1"],
                wds["day_lbl"], wds["time_lbl"], wds["topic_lbl"],
            ):
                widget.config(bg=bg)

            # Monday note stays on card background
            if day_num == 0:
                wds["note_lbl"].config(bg=bg, fg=C["text_muted"])

            wds["outer"].config(bg=border_bg)
            wds["day_lbl"].config(fg=day_fg)
            wds["topic_lbl"].config(fg=topic_fg)

            # TODAY badge
            wds["today_badge"].pack_forget()
            if is_today:
                wds["today_badge"].config(bg=C["badge_bg"])
                wds["today_badge"].pack(
                    in_=wds["row1"], side="left", padx=(6, 0)
                )

        self.root.after(REFRESH_MS, self._refresh)

    def _get_topic(self, sun: date) -> str:
        return self.topics.get(week_key(sun), "No topic set yet")

    # ── Edit topic ────────────────────────────────────────────────────────────

    def _toggle_edit(self) -> None:
        if self._editing:
            self._cancel_edit()
            return

        self._editing = True
        self._edit_btn.pack_forget()

        cur_sun   = current_sunday()
        cur_topic = self._get_topic(cur_sun)

        self._entry.delete(0, tk.END)
        if cur_topic != "No topic set yet":
            self._entry.insert(0, cur_topic)

        self._entry.pack(side="left", padx=(0, 6))
        self._save_btn.pack(side="left", padx=(0, 4))
        self._cancel_btn.pack(side="left")

        # Force keyboard focus even in overrideredirect windows
        self.root.focus_force()
        self._entry.focus_set()
        self._entry.bind("<Return>", lambda _e: self._save_topic())
        self._entry.bind("<Escape>", lambda _e: self._cancel_edit())

    def _cancel_edit(self) -> None:
        self._editing = False
        self._entry.pack_forget()
        self._save_btn.pack_forget()
        self._cancel_btn.pack_forget()
        self._edit_btn.pack(side="left")

    def _save_topic(self) -> None:
        text = self._entry.get().strip()
        if text:
            cur_sun = current_sunday()
            self.topics[week_key(cur_sun)] = text
            save_topics(self.topics)
        self._cancel_edit()
        self._refresh()


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    root = tk.Tk()
    ScheduleWidget(root)
    root.mainloop()


if __name__ == "__main__":
    main()
