# Focus Timer

A terminal-based Pomodoro timer with session history and streak tracking.

## Features

- 25-minute focus sessions (configurable)
- 5-minute break prompts after each session
- Daily streak tracking with a 7-day history view
- All sessions saved locally to `~/.focus_sessions.json`

## Usage

```bash
python3 focus.py
```

| Key | Action |
|-----|--------|
| `1` | Start a 25-min focus session |
| `2` | Start a custom-duration session |
| `3` | View last 7 days of history |
| `q` | Quit |

Press `Ctrl+C` during a session to stop early — the elapsed time is still logged.

## Requirements

Python 3.6+ (uses only the standard library — no install needed).
