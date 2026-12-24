# CS:APP Chapter 3 → Bomb Lab Progressive Trainer

A 12-level progressive x86-64 (AT&T syntax) training suite that bridges the gap between basic CS:APP Chapter 3 assembly reading and defusing real compiled binaries with `objdump` and `gdb`.

## Quick Start

```bash
make        # Compile the Tier 3 real x86-64 mini-bomb binaries into build/
./train     # Launch the interactive progressive trainer
```

Useful commands:
- `./train --list` — View all 12 levels and completion status
- `./train 5` — Jump directly to Level 5
- `./train --cheat` — Print the quick reference card (full guide in `CHEATSHEET.md`)
- Inside any level: type `hint` (up to 3 progressive hints), `explain` (full TA walkthrough), or `cheat`.

## Curriculum Roadmap

### Tier 1 — Reading Basic x86-64 Assembly (TA Walkthroughs)
1. **Level 01:** Registers, AT&T direction & `mov`/`add`/`sub` (§3.4)
2. **Level 02:** `leaq` & memory addressing formulas `D(Rb, Ri, S)` (§3.5.1)
3. **Level 03:** 32-bit ops, shifts & bitmasks (§3.5.2–3.5.4)
4. **Level 04:** `cmp`/`test`, condition codes & avoiding explosions (§3.6.1–3.6.5)

### Tier 2 — Bomb Lab Core Patterns (Assembly Fragment Puzzles)
5. **Level 05:** Loops & array indexing — *Bomb Lab Phase 2 pattern*
6. **Level 06:** `switch` statements & jump tables — *Bomb Lab Phase 3 pattern*
7. **Level 07:** Stack frames & recursive `func4` — *Bomb Lab Phase 4 pattern*
8. **Level 08:** Strings, low-nibble bitmask & lookup table — *Bomb Lab Phase 5 pattern*

### Tier 3 — Real Compiled Binaries (`objdump` & `gdb` Hands-On)
9. **Level 09 (`build/level09`):** `objdump -d` + `gdb x/s` on `.rodata` (*Phase 1*)
10. **Level 10 (`build/level10`):** `sscanf`, stack arrays & loop recurrence (*Phase 2*)
11. **Level 11 (`build/level11`):** Real GCC jump table inspection with `x/8gx` (*Phase 3*)
12. **Level 12 (`build/level12`):** Full 3-phase mini-bomb — recursion, nibble cipher & 6-node linked list (*Phases 4, 5 & 6*)

> **Tip:** Don't peek in `binaries/src/` while solving Tier 3! Treat `build/level09`–`build/level12` just like the real Bomb Lab executable.
