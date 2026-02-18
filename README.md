# AI Classes Weekly Schedule Widget

A floating macOS desktop widget that shows your AI class schedule for the week.
It stays always-on-top in the top-left corner of the screen.

---

## What it does

| Feature | Detail |
|---|---|
| Always-on-top | Floats above every other window |
| Weekly topic | Large header showing this week's topic |
| Full schedule | Sun / Mon / Tue / Wed with times |
| Today highlight | The current day's card is highlighted in blue |
| Monday lag | Monday automatically shows the topic from **2 weeks ago** |
| Edit topic | Click **✎ Edit Topic** any time to set / update the week's topic |
| Persistence | Topics are saved to `~/.config/ai_classes/topics.json` — survives restarts |
| Draggable | Drag the widget anywhere on screen |

---

## Class schedule

| Day | Time |
|---|---|
| Sunday | 9:00 AM – 12:00 PM |
| Monday | 11:30 AM – 2:30 PM *(2 weeks behind)* |
| Tuesday | 9:00 AM – 12:00 PM |
| Wednesday | 9:00 AM – 12:00 PM |

---

## Requirements

- macOS (tested on macOS 12 Monterey and later)
- **Python 3.9+** with **tkinter**

### Check your Python version

```bash
python3 --version
```

### Install Python (if needed)

The easiest way is [python.org](https://www.python.org/downloads/) — the installer includes tkinter.

If you use **Homebrew**:

```bash
brew install python-tk
```

> `brew install python3` alone may omit tkinter; `python-tk` ensures it is included.

---

## Installation

```bash
# 1. Clone (or download) this repository
git clone <repo-url>
cd Eden-s

# 2. Make the launch script executable (one-time)
chmod +x launch.sh
```

That's it. No virtual environment, no pip installs — tkinter is part of the standard library.

---

## Running the widget

**Option A — double-click**

Open Finder, navigate to the project folder, and double-click `launch.sh`.
(First time: right-click → Open to bypass Gatekeeper.)

**Option B — terminal**

```bash
./launch.sh
```

**Option C — Python directly**

```bash
python3 widget.py
```

The widget appears in the **top-left corner** of your screen and floats above all other windows.
Close it with the **✕** button in the widget's top-right corner, or press **⌘Q** if the widget has focus.

---

## Auto-launch at login (optional)

### Using a Login Item (macOS 13+)

1. Open **System Settings → General → Login Items**
2. Click **+** and select `launch.sh`
   *(or create a small `.app` wrapper — see below)*

### Wrapper `.app` via Automator (recommended for double-click)

1. Open **Automator** → New Document → **Application**
2. Add action: **Run Shell Script**
3. Paste:
   ```bash
   /path/to/Eden-s/launch.sh
   ```
4. Save as `AIClasses.app` anywhere (e.g. Desktop)
5. Add `AIClasses.app` as a Login Item

---

## Setting a topic

1. Click **✎ Edit Topic** inside the widget.
2. Type the new week's topic and press **Enter** (or click **Save**).
3. The topic is saved immediately and will be used for **Sunday, Tuesday, and Wednesday** of the current week, and automatically displayed for **Monday two weeks from now**.

You can update the topic any day — it always writes to the **current week's slot**.

---

## Data file

Topics are stored in plain JSON:

```
~/.config/ai_classes/topics.json
```

Example:

```json
{
  "2025-01-05": "Intro to Neural Networks",
  "2025-01-12": "Convolutional Networks",
  "2025-01-19": "Transformers & Attention"
}
```

Each key is the **Sunday** that starts the week (`YYYY-MM-DD`).
You can edit this file by hand at any time.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'tkinter'` | Install `python-tk` via Homebrew, or use the python.org installer |
| Widget doesn't stay on top | Make sure you launched it with `launch.sh` or `python3 widget.py` (not as a background job) |
| Keyboard doesn't work in edit field | Click once on the widget to give it focus, then click **✎ Edit Topic** |
| Widget is hard to see | Drag it to a darker area of your desktop background |

---

## Project structure

```
Eden-s/
├── widget.py    # Main application (all logic + UI)
├── launch.sh    # Launcher script
└── README.md    # This file
```
