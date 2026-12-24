"""Interactive CLI for the CS:APP Chapter 3 -> Bomb Lab progressive assembly trainer."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from trainer.levels import LEVELS, Level, get_level

ROOT_DIR = Path(__file__).resolve().parent.parent
PROGRESS_FILE = ROOT_DIR / ".progress.json"

# ANSI color helpers (gracefully disabled if stdout is not a TTY)
USE_COLOR = sys.stdout.isatty()


def _c(code: str, text: str) -> str:
    if not USE_COLOR:
        return text
    return f"\033[{code}m{text}\033[0m"


def bold(s: str) -> str:
    return _c("1", s)


def cyan(s: str) -> str:
    return _c("36", s)


def green(s: str) -> str:
    return _c("32", s)


def yellow(s: str) -> str:
    return _c("33", s)


def red(s: str) -> str:
    return _c("31", s)


def dim(s: str) -> str:
    return _c("2", s)


def load_progress() -> set[int]:
    if not PROGRESS_FILE.exists():
        return set()
    try:
        data = json.loads(PROGRESS_FILE.read_text())
        return {int(x) for x in data.get("completed", [])}
    except (OSError, ValueError, TypeError):
        return set()


def save_progress(completed: set[int]) -> None:
    PROGRESS_FILE.write_text(json.dumps({"completed": sorted(completed)}, indent=2) + "\n")


def print_roadmap(completed: set[int]) -> None:
    print()
    print(bold(cyan("=== CS:APP Chapter 3 -> Bomb Lab Progressive Trainer ===")))
    current_tier = None
    for lvl in LEVELS:
        if lvl.tier != current_tier:
            current_tier = lvl.tier
            print()
            print(bold(yellow(f"  {lvl.tier_name}")))
        mark = green("[x]") if lvl.number in completed else dim("[ ]")
        tag = dim(f"({lvl.binary_relpath})") if lvl.binary_relpath else ""
        print(f"    {mark} Level {lvl.number:02d}: {lvl.title} {tag}")
    print()
    print(dim(f"  Completed: {len(completed)}/{len(LEVELS)}   |   Run `./train <level>` to jump directly."))
    print()


def print_inline_cheatsheet() -> None:
    print()
    print(bold(cyan("--- Quick Reference (full guide in CHEATSHEET.md) ---")))
    print(
        "  AT&T syntax:   op src, dst       |  subq %rsi, %rax  =>  %rax = %rax - %rsi\n"
        "  Args (1..6):   %rdi %rsi %rdx %rcx %r8 %r9   |  Return: %rax  |  Stack: %rsp\n"
        "  Sizes:         b=1B (%al)  w=2B (%ax)  l=4B (%eax)  q=8B (%rax)\n"
        "  leaq formula:  D(Rb, Ri, S)  =>  D + Rb + Ri * S   (NO memory read!)\n"
        "  cmp trap:      cmpl B, A; jle L  =>  jump if A <= B  (read RIGHT to LEFT!)\n"
        "  Signed jumps:  je jne jg jge jl jle   |  Unsigned: ja jae jb jbe\n"
        "  objdump:       objdump -d build/levelXX | less\n"
        "  gdb essentials:\n"
        "    b explode_bomb     (ALWAYS set first!)     |  b phase_1 / r / c / ni / si\n"
        "    disas phase_1      (view assembly)         |  info reg  (view registers)\n"
        "    x/s 0x402...       (read C string)         |  x/6dw $rsp (6 decimal ints)\n"
        "    x/8gx 0x402...     (8 64-bit hex pointers) |  p/c 0x71   (print ASCII char)"
    )
    print(bold(cyan("-----------------------------------------------------")))
    print()


def verify_binary_level(level: Level, payload: str) -> tuple[bool, str]:
    assert level.binary_relpath is not None
    bin_path = ROOT_DIR / level.binary_relpath
    if not bin_path.exists():
        return (
            False,
            f"Binary `{level.binary_relpath}` is not built yet. Run `make` in {ROOT_DIR} first.",
        )
    try:
        proc = subprocess.run(
            [str(bin_path)],
            input=payload if payload.endswith("\n") else payload + "\n",
            text=True,
            capture_output=True,
            timeout=5,
        )
    except subprocess.TimeoutExpired:
        return False, "Binary timed out waiting for input."
    except OSError as exc:
        return False, f"Failed to execute {bin_path}: {exc}"

    out = proc.stdout.strip()
    if proc.returncode == 0:
        last_line = out.splitlines()[-1] if out else "Defused!"
        return True, f"Binary exited 0: {last_line}"
    return False, f"BOOM! The binary exploded (exit {proc.returncode}). Use gdb/objdump or type 'hint'."


def display_level(level: Level, completed: set[int]) -> None:
    status = green("SOLVED") if level.number in completed else yellow("IN PROGRESS")
    bar = "=" * 72
    print()
    print(bold(cyan(bar)))
    print(bold(f"  LEVEL {level.number:02d}/{len(LEVELS)}: {level.title}  [{status}]"))
    print(dim(f"  {level.tier_name}  |  {level.csapp_ref}"))
    print(dim(f"  Bomb Lab parallel: {level.bomblab_parallel}"))
    print(bold(cyan(bar)))
    print()
    print(bold("Concept Briefing:"))
    for line in level.briefing.splitlines():
        print(f"  {line}")
    print()

    if level.assembly:
        print(bold("Assembly Fragment:"))
        print(dim("  " + "-" * 66))
        for line in level.assembly.splitlines():
            print(f"  {cyan(line)}")
        print(dim("  " + "-" * 66))
        print()

    print(bold("Challenge:"))
    print(f"  {level.prompt}")
    print()
    print(dim("  Commands: hint | explain | cheat | list | next | prev | quit"))
    print()


def run_level(level: Level, completed: set[int]) -> str:
    """Interactive loop for a single level. Returns action: 'next', 'prev', 'quit', or 'jump:<n>'."""
    display_level(level, completed)
    hint_idx = 0

    while True:
        try:
            if level.multiline_prompts:
                raw = input(bold("Enter `solve` to input all 3 phases (or command: hint/explain/cheat/quit): ")).strip()
            else:
                raw = input(bold(f"[L{level.number:02d}] Answer (or command)> ")).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return "quit"

        if not raw:
            continue

        cmd = raw.lower()
        if cmd in ("q", "quit", "exit"):
            return "quit"
        if cmd in ("n", "next", "skip"):
            return "next"
        if cmd in ("p", "prev", "back"):
            return "prev"
        if cmd in ("l", "list", "map"):
            print_roadmap(completed)
            continue
        if cmd in ("c", "cheat", "cheatsheet"):
            print_inline_cheatsheet()
            continue
        if cmd in ("e", "explain", "walkthrough"):
            print()
            print(bold(yellow("TA Walkthrough:")))
            for line in level.explanation.splitlines():
                print(f"  {line}")
            print()
            continue
        if cmd in ("h", "hint"):
            if hint_idx < len(level.hints):
                print()
                print(yellow(f"  Hint {hint_idx + 1}/{len(level.hints)}: ") + level.hints[hint_idx])
                print()
                hint_idx += 1
            else:
                print(dim("  No more hints! Type `explain` for the full walkthrough."))
            continue
        if cmd.startswith("level ") or cmd.startswith("goto "):
            parts = cmd.split()
            if len(parts) == 2 and parts[1].isdigit():
                return f"jump:{int(parts[1])}"

        # Evaluate answer
        if level.multiline_prompts:
            if cmd != "solve":
                # Also allow passing a file path containing 3 lines (like psol.txt)
                maybe_file = Path(raw).expanduser()
                if maybe_file.is_file():
                    payload = maybe_file.read_text()
                else:
                    print(dim("  Type `solve` to enter the 3 phases interactively, or pass a 3-line solution file path."))
                    continue
            else:
                lines: list[str] = []
                cancelled = False
                for sub_prompt in level.multiline_prompts:
                    try:
                        val = input(bold(sub_prompt)).strip()
                    except (EOFError, KeyboardInterrupt):
                        cancelled = True
                        break
                    lines.append(val)
                if cancelled:
                    print()
                    continue
                payload = "\n".join(lines) + "\n"
            ok, msg = verify_binary_level(level, payload)
        elif level.binary_relpath:
            ok, msg = verify_binary_level(level, raw)
        else:
            assert level.validator is not None
            ok, msg = level.validator(raw)

        if ok:
            print()
            print(bold(green(f"  ✓ {msg}")))
            print()
            print(bold("Walkthrough & Key Takeaway:"))
            for line in level.explanation.splitlines():
                print(f"  {line}")
            print()
            completed.add(level.number)
            save_progress(completed)
            if level.number == len(LEVELS):
                print(bold(green("  ALL 12 LEVELS COMPLETE! You are ready to tackle the real CS:APP Bomb Lab!")))
                return "quit"
            try:
                cont = input(bold("Press Enter for next level (or type 'quit'): ")).strip().lower()
            except (EOFError, KeyboardInterrupt):
                return "quit"
            return "quit" if cont in ("q", "quit") else "next"
        else:
            print(red(f"  ✗ {msg}"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="train",
        description="Progressive x86-64 assembly trainer for CS:APP Chapter 3 & Bomb Lab.",
    )
    parser.add_argument("level", nargs="?", type=int, help="Jump directly to level N (1..12).")
    parser.add_argument("--list", "-l", action="store_true", help="Show all 12 levels and progress.")
    parser.add_argument("--cheat", "-c", action="store_true", help="Print the quick-reference cheatsheet.")
    parser.add_argument("--reset", action="store_true", help="Reset saved progress.")
    args = parser.parse_args(argv)

    if args.reset:
        if PROGRESS_FILE.exists():
            PROGRESS_FILE.unlink()
        print("Progress reset.")
        return 0

    completed = load_progress()

    if args.cheat:
        print_inline_cheatsheet()
        return 0

    if args.list:
        print_roadmap(completed)
        return 0

    # Pick starting level
    if args.level is not None:
        current = args.level
    else:
        # First incomplete level, or 1 if all done
        current = next((lvl.number for lvl in LEVELS if lvl.number not in completed), 1)
        print_roadmap(completed)

    while True:
        lvl = get_level(current)
        if lvl is None:
            print(red(f"Level {current} does not exist (valid: 1..{len(LEVELS)})."))
            return 1
        action = run_level(lvl, completed)
        if action == "quit":
            print(dim("Progress saved. Run `./train` anytime to pick up where you left off."))
            return 0
        if action == "next":
            if current < len(LEVELS):
                current += 1
            else:
                print(green("You've reached the final level!"))
                return 0
        elif action == "prev":
            if current > 1:
                current -= 1
        elif action.startswith("jump:"):
            target = int(action.split(":", 1)[1])
            if 1 <= target <= len(LEVELS):
                current = target
            else:
                print(red(f"Invalid level {target}. Choose 1..{len(LEVELS)}."))


if __name__ == "__main__":
    raise SystemExit(main())
