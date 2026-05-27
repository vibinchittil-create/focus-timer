#!/usr/bin/env python3
"""Focus Timer — Pomodoro sessions with streak tracking."""

import json
import os
import sys
import time
from datetime import date, datetime, timedelta
from collections import defaultdict

DATA_FILE = os.path.expanduser("~/.focus_sessions.json")

WORK_MINUTES  = 25
BREAK_MINUTES = 5

# ANSI
R = "\033[0m"
BOLD = "\033[1m"
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
CYAN   = "\033[96m"
CLEAR  = "\033[2J\033[H"


# ── Data helpers ────────────────────────────────────────────────────────────

def load_sessions():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []


def save_session(minutes, kind="focus"):
    sessions = load_sessions()
    sessions.append({
        "date": date.today().isoformat(),
        "time": datetime.now().strftime("%H:%M"),
        "duration": minutes,
        "type": kind,
    })
    with open(DATA_FILE, "w") as f:
        json.dump(sessions, f, indent=2)


def today_focus(sessions):
    today = date.today().isoformat()
    return [s for s in sessions if s["date"] == today and s["type"] == "focus"]


def streak(sessions):
    focus = [s for s in sessions if s["type"] == "focus"]
    if not focus:
        return 0
    dates = sorted({s["date"] for s in focus}, reverse=True)
    today     = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    if dates[0] not in (today, yesterday):
        return 0
    count = 1
    for i in range(1, len(dates)):
        prev = date.fromisoformat(dates[i - 1])
        curr = date.fromisoformat(dates[i])
        if (prev - curr).days == 1:
            count += 1
        else:
            break
    return count


# ── UI helpers ───────────────────────────────────────────────────────────────

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def progress_bar(elapsed, total, width=38):
    pct   = min(elapsed / total, 1.0)
    filled = int(pct * width)
    bar   = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {int(pct * 100):3d}%"


def stat_line():
    sessions      = load_sessions()
    today_count   = len(today_focus(sessions))
    day_streak    = streak(sessions)
    total_min     = sum(s["duration"] for s in sessions if s["type"] == "focus")
    flame         = f"{YELLOW}🔥 {day_streak}d{R}" if day_streak else f"{RED}—{R}"
    return (f"  Today {CYAN}{today_count} session{'s' if today_count != 1 else ''}{R}"
            f"   Streak {flame}"
            f"   All-time {BLUE}{total_min} min{R}")


# ── Timer ─────────────────────────────────────────────────────────────────────

def run_timer(duration_sec, label, color):
    start       = time.time()
    interrupted = False
    try:
        while True:
            elapsed   = time.time() - start
            remaining = duration_sec - elapsed
            if remaining <= 0:
                break
            sys.stdout.write(CLEAR)
            sys.stdout.write(
                f"\n  {BOLD}{color}{label}{R}\n\n"
                f"  {BOLD}{color}{fmt_time(remaining)}{R}  remaining\n\n"
                f"  {progress_bar(elapsed, duration_sec)}\n\n"
                f"{stat_line()}\n\n"
                f"  {BOLD}Ctrl+C{R} to stop early\n"
            )
            sys.stdout.flush()
            time.sleep(1)
    except KeyboardInterrupt:
        interrupted = True

    elapsed_sec = int(time.time() - start)
    return elapsed_sec, interrupted


# ── Screens ───────────────────────────────────────────────────────────────────

def screen_menu():
    sessions    = load_sessions()
    today_count = len(today_focus(sessions))
    day_streak  = streak(sessions)
    total_min   = sum(s["duration"] for s in sessions if s["type"] == "focus")

    flame = f"{YELLOW}🔥 {day_streak}-day streak{R}" if day_streak else f"{RED}No streak yet — start one!{R}"

    print(CLEAR, end="")
    print(f"\n  {BOLD}{CYAN}╔══════════════════════════╗{R}")
    print(f"  {BOLD}{CYAN}║      FOCUS TIMER  🎯      ║{R}")
    print(f"  {BOLD}{CYAN}╚══════════════════════════╝{R}\n")
    print(f"  {flame}")
    print(f"  Today:      {CYAN}{today_count} session{'s' if today_count != 1 else ''}{R}")
    print(f"  All-time:   {BLUE}{total_min} min focused{R}\n")
    print(f"  {BOLD}[1]{R}  Start {WORK_MINUTES}-min focus session")
    print(f"  {BOLD}[2]{R}  Custom duration")
    print(f"  {BOLD}[3]{R}  Session history")
    print(f"  {BOLD}[q]{R}  Quit\n")
    return input("  › ").strip().lower()


def screen_history():
    sessions = load_sessions()
    focus    = [s for s in sessions if s["type"] == "focus"]

    print(CLEAR, end="")
    print(f"\n  {BOLD}Last 7 Days{R}\n")

    if not focus:
        print("  No sessions yet. Start your first one!\n")
    else:
        by_date = defaultdict(list)
        for s in focus:
            by_date[s["date"]].append(s)
        today = date.today()
        for i in range(7):
            d     = (today - timedelta(days=i)).isoformat()
            slots = by_date.get(d, [])
            mins  = sum(s["duration"] for s in slots)
            n     = len(slots)
            bar   = f"{GREEN}{'▓' * n}{R}" if n else f"{RED}·{R}"
            label = "Today     " if i == 0 else ("Yesterday " if i == 1 else f"{d}  ")
            print(f"  {label} {bar}  {f'{n} sessions ({mins} min)' if n else 'rest day'}")

    print()
    input("  Press Enter to go back…")


# ── Main loop ─────────────────────────────────────────────────────────────────

def main():
    while True:
        choice = screen_menu()

        if choice == "q":
            print(f"\n  {GREEN}Stay focused! 💪{R}\n")
            break

        elif choice == "1":
            duration = WORK_MINUTES * 60

        elif choice == "2":
            try:
                raw = input("  Minutes: ").strip()
                duration = int(raw) * 60
                if duration <= 0:
                    raise ValueError
            except ValueError:
                print(f"  {RED}Enter a positive number.{R}")
                time.sleep(1.2)
                continue

        elif choice == "3":
            screen_history()
            continue

        else:
            continue

        # ── Run focus session ──────────────────────────────────────────────
        elapsed, stopped = run_timer(duration, "FOCUS SESSION", GREEN)
        actual_min = max(1, elapsed // 60)

        print(CLEAR, end="")
        if not stopped:
            print(f"\n  {BOLD}{GREEN}✓ Session complete!{R}  {actual_min} min logged.\n")
        else:
            print(f"\n  {YELLOW}Stopped early.{R}  {actual_min} min logged.\n")
        save_session(actual_min, "focus")

        # ── Offer break ────────────────────────────────────────────────────
        try:
            input(f"  Press Enter for a {BREAK_MINUTES}-min break, or Ctrl+C to skip… ")
            run_timer(BREAK_MINUTES * 60, "BREAK", BLUE)
            print(CLEAR, end="")
            print(f"\n  {BOLD}{BLUE}Break over.{R}  Back to it!\n")
            input("  Press Enter to continue…")
        except KeyboardInterrupt:
            print(f"\n  {CYAN}Break skipped.{R}\n")
            time.sleep(0.8)


if __name__ == "__main__":
    main()
