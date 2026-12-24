"""Curriculum definitions for the 12-level CS:APP Chapter 3 -> Bomb Lab trainer."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Level:
    number: int
    tier: int
    tier_name: str
    title: str
    csapp_ref: str
    bomblab_parallel: str
    briefing: str
    assembly: str | None
    prompt: str
    hints: list[str]
    explanation: str
    # Either exact validator callable (takes user_input: str -> (bool, str))
    # or binary execution check (binary_relpath is run with user_input).
    validator: Callable[[str], tuple[bool, str]] | None = None
    binary_relpath: str | None = None
    multiline_prompts: list[str] = field(default_factory=list)


def _norm_ws(s: str) -> str:
    return " ".join(s.strip().split())


def _exact_int(expected: int) -> Callable[[str], tuple[bool, str]]:
    def _check(ans: str) -> tuple[bool, str]:
        cleaned = ans.strip()
        try:
            val = int(cleaned, 0)
        except ValueError:
            return False, "Enter a single integer (decimal or 0x hex)."
        if val == expected:
            return True, f"Correct! The result is {expected}."
        return False, f"Not quite ({val} is off). Try tracing each instruction or type 'hint'."
    return _check


def _exact_int_seq(expected: list[int]) -> Callable[[str], tuple[bool, str]]:
    def _check(ans: str) -> tuple[bool, str]:
        parts = _norm_ws(ans).split()
        if len(parts) != len(expected):
            return False, f"Expected {len(expected)} space-separated integers, got {len(parts)}."
        try:
            vals = [int(p, 0) for p in parts]
        except ValueError:
            return False, "All entries must be integers."
        if vals == expected:
            return True, f"Defused! {' '.join(map(str, expected))} satisfies every check."
        # Give gentle feedback on first mismatch without spoiling
        for idx, (got, exp) in enumerate(zip(vals, expected)):
            if got != exp:
                return False, f"Mismatch starting at number #{idx + 1} (got {got}). Double-check the formula or type 'hint'."
        return False, "Not quite right."
    return _check


def _validate_level08_cipher(ans: str) -> tuple[bool, str]:
    table = "maduiersnfotvbyl"
    target = "flyers"
    s = ans.strip()
    if len(s) != 6:
        return False, f"Input must be exactly 6 characters long (got {len(s)})."
    if not all(32 <= ord(c) <= 126 for c in s):
        return False, "Use printable ASCII characters."
    mapped = "".join(table[ord(c) & 0xF] for c in s)
    if mapped == target:
        return True, f"Defused! '{s}' maps through the low-nibble table to \"{mapped}\"."
    return False, f"Your string '{s}' maps to \"{mapped}\" instead of \"{target}\". Check each character's low 4 bits (ord(c) & 0xf)."


LEVELS: list[Level] = [
    # =========================================================================
    # TIER 1: Reading Basic x86-64 AT&T Assembly (TA Walkthrough Style)
    # =========================================================================
    Level(
        number=1,
        tier=1,
        tier_name="Tier 1: Reading Basic x86-64 Assembly",
        title="Registers, AT&T Direction & mov/add/sub",
        csapp_ref="CS:APP §3.4 (Accessing Information)",
        bomblab_parallel="Warmup: reading function arguments & return values",
        briefing=(
            "In x86-64 AT&T syntax (used by CS:APP, gcc, objdump, and gdb):\n"
            "  • Direction is ALWAYS:  op  source, destination\n"
            "      e.g. `addq %rsi, %rax` means `%rax = %rax + %rsi`.\n"
            "      e.g. `subq %rsi, %rax` means `%rax = %rax - %rsi`.\n"
            "  • Registers start with `%` (`%rax`, `%rdi`, `%rsi`).\n"
            "  • Constants (immediates) start with `$` (`$10`).\n"
            "  • Linux x86-64 calling convention:\n"
            "      1st arg = %rdi, 2nd arg = %rsi, return value = %rax."
        ),
        assembly=(
            "mystery1:\n"
            "    movq    %rdi, %rax\n"
            "    addq    %rsi, %rax\n"
            "    addq    $10, %rax\n"
            "    subq    %rsi, %rax\n"
            "    subq    %rsi, %rax\n"
            "    ret"
        ),
        prompt="If we call mystery1(25, 7) (so %rdi = 25, %rsi = 7), what value is returned in %rax?",
        hints=[
            "Remember AT&T order: `movq %rdi, %rax` copies %rdi INTO %rax, so %rax starts at 25.",
            "Step through %rax line by line: 25 -> +7 (32) -> +10 (42) -> -7 -> -7.",
            "42 - 7 = 35, and 35 - 7 = 28. Notice the whole function simplifies to `x - y + 10`.",
        ],
        explanation=(
            "Line-by-line trace for mystery1(x=25, y=7):\n"
            "  movq %rdi, %rax   ->  %rax = x = 25\n"
            "  addq %rsi, %rax   ->  %rax = 25 + 7 = 32\n"
            "  addq $10, %rax    ->  %rax = 32 + 10 = 42\n"
            "  subq %rsi, %rax   ->  %rax = 42 - 7 = 35\n"
            "  subq %rsi, %rax   ->  %rax = 35 - 7 = 28\n"
            "  ret               ->  returns %rax (28)\n"
            "Key takeaway: always read AT&T instructions as `dst = dst op src`."
        ),
        validator=_exact_int(28),
    ),
    Level(
        number=2,
        tier=1,
        tier_name="Tier 1: Reading Basic x86-64 Assembly",
        title="The Magic of leaq & Memory Addressing",
        csapp_ref="CS:APP §3.4.1 & §3.5.1 (Load Effective Address)",
        bomblab_parallel="Appears in EVERY Bomb Lab phase for fast arithmetic",
        briefing=(
            "GCC loves `leaq` (Load Effective Address) for doing arithmetic in ONE instruction.\n"
            "The addressing syntax `D(Rb, Ri, S)` computes:\n"
            "      D + Rb + Ri * S    (where S is 1, 2, 4, or 8)\n"
            "IMPORTANT: Unlike `movq`, `leaq` does NOT read memory! It only computes the\n"
            "formula and stores the number into the destination register.\n"
            "  • `leaq (%rdi,%rdi,2), %rax`  ->  %rax = %rdi + %rdi * 2 = 3 * %rdi\n"
            "  • `leaq 7(%rsi), %rax`        ->  %rax = %rsi + 7"
        ),
        assembly=(
            "scale_add:\n"
            "    leaq    (%rdi,%rdi,2), %rax\n"
            "    leaq    4(%rsi,%rax,4), %rax\n"
            "    ret"
        ),
        prompt="If we call scale_add(5, 3) (%rdi = 5, %rsi = 3), what value is returned in %rax?",
        hints=[
            "First `leaq`: `(%rdi,%rdi,2)` has D=0, Rb=%rdi, Ri=%rdi, S=2 -> `%rdi + 2*%rdi = 3*%rdi`.",
            "With %rdi = 5, after line 1 we have `%rax = 15`. Now plug %rsi = 3 and %rax = 15 into `4(%rsi,%rax,4)`.",
            "`4 + %rsi + 4 * %rax = 4 + 3 + 4 * 15 = 4 + 3 + 60 = 67`.",
        ],
        explanation=(
            "Line-by-line trace for scale_add(x=5, y=3):\n"
            "  leaq (%rdi,%rdi,2), %rax   ->  %rax = x + 2*x = 3*x = 15\n"
            "  leaq 4(%rsi,%rax,4), %rax  ->  %rax = 4 + y + 4*(3*x) = 4 + 3 + 60 = 67\n"
            "  ret                        ->  returns 67\n"
            "Whenever you see `leaq` in objdump, translate it straight to `D + Rb + Ri*S`—\n"
            "don't be tricked into thinking it dereferences a pointer!"
        ),
        validator=_exact_int(67),
    ),
    Level(
        number=3,
        tier=1,
        tier_name="Tier 1: Reading Basic x86-64 Assembly",
        title="32-bit Ops, Shifts & Bitmasks",
        csapp_ref="CS:APP §3.5.2–§3.5.4 (Shift & Bitwise Operations)",
        bomblab_parallel="Bitmasking (`and $0xf`) is the core trick in Bomb Lab Phase 5",
        briefing=(
            "Notice the `l` suffix (`movl`, `shll`, `subl`, `andl`) and `%e..` registers:\n"
            "  • `l` = 32-bit `int` (long word); `q` = 64-bit pointer/long (quad word).\n"
            "  • `shll $k, dst` (or `sall`) shifts left by k bits -> multiplies by 2^k.\n"
            "  • `sarl $k, dst` arithmetic shift right -> signed divide by 2^k.\n"
            "  • `andl $15, dst` keeps ONLY the lowest 4 bits (same as `dst % 16` for unsigned)."
        ),
        assembly=(
            "twiddle:\n"
            "    movl    %edi, %eax\n"
            "    shll    $3, %eax\n"
            "    subl    %edi, %eax\n"
            "    andl    $15, %eax\n"
            "    ret"
        ),
        prompt="If we call twiddle(5) (%edi = 5), what decimal value is returned in %eax?",
        hints=[
            "`shll $3, %eax` multiplies %eax by 2^3 = 8. So 5 becomes 40.",
            "Next `subl %edi, %eax` subtracts original x (5) from 40 -> 35. (Notice: 8x - x = 7x!)",
            "Finally `andl $15, %eax` computes `35 & 15` (i.e. 35 mod 16). 35 = 32 + 3, so the answer is 3.",
        ],
        explanation=(
            "Line-by-line trace for twiddle(x=5):\n"
            "  movl %edi, %eax   ->  %eax = 5\n"
            "  shll $3, %eax     ->  %eax = 5 << 3 = 40  (GCC idiom for 8*x)\n"
            "  subl %edi, %eax   ->  %eax = 40 - 5 = 35  (so those 2 lines compute 7*x!)\n"
            "  andl $15, %eax    ->  %eax = 35 & 0x0f = 3\n"
            "Compilers constantly replace `x * 7` with `(x << 3) - x`, and `% 16` with `& 15`."
        ),
        validator=_exact_int(3),
    ),
    Level(
        number=4,
        tier=1,
        tier_name="Tier 1: Reading Basic x86-64 Assembly",
        title="Comparisons (cmp), Flags & Avoiding Explosions",
        csapp_ref="CS:APP §3.6.1–§3.6.5 (Control Flow & Conditional Jumps)",
        bomblab_parallel="THE #1 Bomb Lab trap: AT&T `cmp` operand order is backwards!",
        briefing=(
            "WARNING — READ THIS CAREFULLY! This trips up almost everyone in Bomb Lab:\n"
            "  `cmpl B, A` computes  **A - B**  (second operand MINUS first operand)!\n"
            "  Then the jump reads that result as `A <op> B`:\n"
            "    cmpl %esi, %edi\n"
            "    jle  .L_explode   <-- jumps if  %edi <= %esi !\n"
            "    cmpl $10, %esi\n"
            "    jge  .L_explode   <-- jumps if  %esi >= 10 !\n"
            "Tip: Mentally read `cmpl B, A; jXX` from RIGHT to LEFT: 'if A XX B, jump'."
        ),
        assembly=(
            "check_pair:\n"
            "    cmpl    %esi, %edi\n"
            "    jle     .L_explode\n"
            "    leal    (%rdi,%rsi,2), %eax\n"
            "    cmpl    $31, %eax\n"
            "    jne     .L_explode\n"
            "    cmpl    $10, %esi\n"
            "    jge     .L_explode\n"
            "    cmpl    $8, %esi\n"
            "    jle     .L_explode\n"
            "    movl    $1, %eax\n"
            "    ret\n"
            ".L_explode:\n"
            "    movl    $0, %eax\n"
            "    ret"
        ),
        prompt="Enter two integers `x y` (%edi and %esi) so check_pair(x, y) returns 1 without jumping to .L_explode:",
        hints=[
            "Start with the constraints on y (%esi): `cmpl $10, %esi; jge .L_explode` means y must be < 10. And `cmpl $8, %esi; jle .L_explode` means y must be > 8!",
            "The only integer strictly between 8 and 10 is y = 9.",
            "Now solve `leal (%rdi,%rsi,2), %eax; cmpl $31, %eax`: x + 2*y == 31 -> x + 18 == 31 -> x = 13. Check x > y: 13 > 9!",
        ],
        explanation=(
            "To avoid EVERY jump to .L_explode, we need the OPPOSITE of each jump condition:\n"
            "  1. `cmpl %esi, %edi; jle`  -> must NOT have x <= y, so  x > y\n"
            "  2. `leal (%rdi,%rsi,2), %eax; cmpl $31, %eax; jne` -> must have  x + 2*y == 31\n"
            "  3. `cmpl $10, %esi; jge`   -> must have  y < 10\n"
            "  4. `cmpl $8, %esi; jle`    -> must have  y > 8\n"
            "From (3) and (4), y = 9. Plug into (2): x = 31 - 18 = 13. Check (1): 13 > 9. Answer: `13 9`."
        ),
        validator=_exact_int_seq([13, 9]),
    ),
    # =========================================================================
    # TIER 2: Bomb Lab Core Patterns (Assembly Fragment Puzzles)
    # =========================================================================
    Level(
        number=5,
        tier=2,
        tier_name="Tier 2: Bomb Lab Core Patterns",
        title="Loops & Array Indexing (Bomb Lab Phase 2 Pattern)",
        csapp_ref="CS:APP §3.6.7 & §3.8 (Loops & Array Allocation)",
        bomblab_parallel="Direct match for Bomb Lab Phase 2 (number sequence in a loop)",
        briefing=(
            "In Bomb Lab Phase 2, your input numbers are parsed into an `int` array in memory\n"
            "(each `int` is 4 bytes). Watch how loops step through arrays:\n"
            "  • `(%rdi)`            -> a[0]   (dereference pointer %rdi)\n"
            "  • `(%rdi,%rax,4)`     -> a[i]   (base %rdi + index %rax * 4)\n"
            "  • `-4(%rdi,%rax,4)`   -> a[i-1] (4 bytes BEFORE a[i]!)\n"
            "Look for the initial check, the loop body formula, and the loop stop condition."
        ),
        assembly=(
            "# %rdi points to an array of 5 ints: int a[5]\n"
            "check_seq:\n"
            "    cmpl    $2, (%rdi)\n"
            "    jne     .L_boom\n"
            "    movl    $1, %eax\n"
            ".L_loop:\n"
            "    movl    -4(%rdi,%rax,4), %edx\n"
            "    addl    %eax, %edx\n"
            "    addl    %edx, %edx\n"
            "    cmpl    %edx, (%rdi,%rax,4)\n"
            "    jne     .L_boom\n"
            "    addq    $1, %rax\n"
            "    cmpq    $5, %rax\n"
            "    jne     .L_loop\n"
            "    movl    $1, %eax\n"
            "    ret\n"
            ".L_boom:\n"
            "    movl    $0, %eax\n"
            "    ret"
        ),
        prompt="Enter the 5 space-separated integers `a[0] a[1] a[2] a[3] a[4]` that pass check_seq:",
        hints=[
            "`cmpl $2, (%rdi)` checks that `a[0] == 2`. Then `%rax` is the loop index `i` starting at 1 and running while `i != 5` (so i = 1, 2, 3, 4).",
            "Inside `.L_loop`: `%edx = a[i-1]`, then `%edx += i`, then `%edx = %edx + %edx` (doubles it). So `a[i] == 2 * (a[i-1] + i)`.",
            "Compute step by step: a[0]=2; a[1]=2*(2+1)=6; a[2]=2*(6+2)=16; a[3]=2*(16+3)=38; a[4]=2*(38+4)=84.",
        ],
        explanation=(
            "Equivalent C code:\n"
            "  if (a[0] != 2) return 0;\n"
            "  for (int i = 1; i < 5; i++) {\n"
            "      if (a[i] != 2 * (a[i - 1] + i)) return 0;\n"
            "  }\n"
            "  return 1;\n"
            "Sequence: a[0]=2, a[1]=6, a[2]=16, a[3]=38, a[4]=84.\n"
            "In real Bomb Lab Phase 2, you'll see the exact same structure with 6 ints on the stack."
        ),
        validator=_exact_int_seq([2, 6, 16, 38, 84]),
    ),
    Level(
        number=6,
        tier=2,
        tier_name="Tier 2: Bomb Lab Core Patterns",
        title="Switch Statements & Jump Tables (Bomb Lab Phase 3 Pattern)",
        csapp_ref="CS:APP §3.6.8 (Switch Statements)",
        bomblab_parallel="Direct match for Bomb Lab Phase 3 (indirect jump via .rodata table)",
        briefing=(
            "GCC compiles dense `switch` statements into TWO signature lines:\n"
            "  1. An UNSIGNED bounds check: `cmpl $5, %edi; ja .L_boom` (`ja` = Jump if Above,\n"
            "     which catches BOTH `> 5` AND negative numbers since negatives look huge unsigned!).\n"
            "  2. An indirect jump: `jmpq *.L_jt(,%rax,8)` — reads the 8-byte code address at\n"
            "     `.L_jt[index]` and jumps straight there!\n"
            "WATCH OUT: The compiler does NOT have to order case labels 0, 1, 2, 3..."
        ),
        assembly=(
            "check_switch:\n"
            "    cmpl    $5, %edi\n"
            "    ja      .L_boom\n"
            "    movl    %edi, %eax\n"
            "    jmpq    *.L_jt(,%rax,8)\n"
            ".L_case0:\n"
            "    movl    $112, %eax\n"
            "    jmp     .L_done\n"
            ".L_case1:\n"
            "    movl    $309, %eax\n"
            "    jmp     .L_done\n"
            ".L_case2:\n"
            "    movl    $551, %eax\n"
            "    jmp     .L_done\n"
            ".L_case3:\n"
            "    movl    $247, %eax\n"
            "    jmp     .L_done\n"
            ".L_case4:\n"
            "    movl    $418, %eax\n"
            "    jmp     .L_done\n"
            ".L_case5:\n"
            "    movl    $690, %eax\n"
            ".L_done:\n"
            "    cmpl    %esi, %eax\n"
            "    jne     .L_boom\n"
            "    movl    $1, %eax\n"
            "    ret\n"
            ".L_boom:\n"
            "    movl    $0, %eax\n"
            "    ret\n"
            "\n"
            "# Jump table in .rodata (each .quad is an 8-byte address):\n"
            ".L_jt:\n"
            "    .quad   .L_case0    # index 0\n"
            "    .quad   .L_case3    # index 1\n"
            "    .quad   .L_case5    # index 2\n"
            "    .quad   .L_case1    # index 3\n"
            "    .quad   .L_case4    # index 4\n"
            "    .quad   .L_case2    # index 5"
        ),
        prompt="If the first argument is `%edi = 3`, what must `%esi` be so check_switch(3, y) returns 1?",
        hints=[
            "Don't jump straight to `.L_case3`! Look up index 3 in the jump table `.L_jt`.",
            "Entry #3 (0-indexed) in `.L_jt` points to `.L_case1`.",
            "At `.L_case1`, `%eax` is loaded with `$309`, then `.L_done` checks `%eax == %esi`. So `%esi = 309`.",
        ],
        explanation=(
            "With `%edi = 3`:\n"
            "  1. `cmpl $5, %edi; ja .L_boom` -> 3 <= 5 (unsigned), safe.\n"
            "  2. `jmpq *.L_jt(,%rax,8)` reads `.L_jt[3]`, which holds `.L_case1`.\n"
            "  3. `.L_case1` sets `%eax = 309` and jumps to `.L_done`.\n"
            "  4. `.L_done` checks `%eax == %esi` -> `%esi` must be `309`.\n"
            "In gdb on a real binary, you inspect the table with `x/6gx 0x402...` (6 giant hex words)."
        ),
        validator=_exact_int(309),
    ),
    Level(
        number=7,
        tier=2,
        tier_name="Tier 2: Bomb Lab Core Patterns",
        title="Stack Frames & Recursion (Bomb Lab Phase 4 `func4`)",
        csapp_ref="CS:APP §3.7 (Procedures & Recursive Calls)",
        bomblab_parallel="Literally the famous `func4` binary-search recursion from Bomb Lab Phase 4!",
        briefing=(
            "This is one of the most famous functions in CS:APP Bomb Lab: `func4(x, lo, hi)`.\n"
            "  • Arguments: `%edi = x`, `%esi = lo`, `%edx = hi`.\n"
            "  • `subq $8, %rsp` aligns the stack to 16 bytes before `call func4`.\n"
            "  • Look at the first 6 lines: `(hi - lo)` -> add sign bit -> `sarl $1` -> `+ lo`.\n"
            "    That's GCC's signed division by 2:  `mid = lo + (hi - lo) / 2`!\n"
            "  • When `mid > x`, it recurses LEFT and returns `2 * result` (even).\n"
            "  • When `mid < x`, it recurses RIGHT and returns `2 * result + 1` (odd).\n"
            "  • When `mid == x`, it returns `0`."
        ),
        assembly=(
            "# Caller runs: func4(x, 0, 14)   with 0 <= x <= 14\n"
            "func4:\n"
            "    subq    $8, %rsp\n"
            "    movl    %edx, %eax\n"
            "    subl    %esi, %eax         # eax = hi - lo\n"
            "    movl    %eax, %ecx\n"
            "    shrl    $31, %ecx          # sign bit for rounding toward 0\n"
            "    addl    %ecx, %eax\n"
            "    sarl    $1, %eax           # eax = (hi - lo) / 2\n"
            "    leal    (%rax,%rsi), %ecx  # ecx = mid = lo + (hi - lo) / 2\n"
            "    cmpl    %edi, %ecx         # compare mid vs x\n"
            "    jle     .L_not_greater     # if mid <= x, jump\n"
            "    leal    -1(%rcx), %edx     # hi = mid - 1\n"
            "    call    func4\n"
            "    addl    %eax, %eax         # return 2 * func4(x, lo, mid-1)\n"
            "    jmp     .L_ret\n"
            ".L_not_greater:\n"
            "    movl    $0, %eax\n"
            "    cmpl    %edi, %ecx\n"
            "    jge     .L_ret             # if mid == x, return 0\n"
            "    leal    1(%rcx), %esi      # lo = mid + 1\n"
            "    call    func4\n"
            "    leal    1(%rax,%rax), %eax # return 2 * func4(x, mid+1, hi) + 1\n"
            ".L_ret:\n"
            "    addq    $8, %rsp\n"
            "    ret"
        ),
        prompt="What integer `x` (0..14) makes `func4(x, 0, 14)` return `5`?",
        hints=[
            "Work from the outside in! At the top call `(0, 14)`, `mid = 7`. Returning `5` is ODD, so we must take the `2*r + 1` branch (`mid < x`, so x > 7) with `r = 2`.",
            "Next call is `(8, 14)`, `mid = 11`. We need `2` (EVEN!), so take the `2*r` branch (`mid > x`, so x < 11) with `r = 1`.",
            "Next call is `(8, 10)`, `mid = 9`. Need `1` (ODD) -> go right to `(10, 10)` with `r = 0`. At `(10, 10)`, `mid = 10`, returning 0 means `x = 10`!",
        ],
        explanation=(
            "Trace of func4(10, 0, 14):\n"
            "  1. lo=0,  hi=14 -> mid=7  (< 10) -> 2 * func4(10, 8, 14) + 1\n"
            "  2. lo=8,  hi=14 -> mid=11 (> 10) -> 2 * func4(10, 8, 10)\n"
            "  3. lo=8,  hi=10 -> mid=9  (< 10) -> 2 * func4(10, 10, 10) + 1\n"
            "  4. lo=10, hi=10 -> mid=10 (==10) -> 0\n"
            "Unwinding: 0 -> 2(0)+1 = 1 -> 2(1) = 2 -> 2(2)+1 = 5!\n"
            "Tip: Don't panic when you see `shrl $31` + `addl` + `sarl $1` in GCC output—\n"
            "it's always just signed integer division by 2."
        ),
        validator=_exact_int(10),
    ),
    Level(
        number=8,
        tier=2,
        tier_name="Tier 2: Bomb Lab Core Patterns",
        title="Strings, Low-Nibble Cipher & Lookup Tables (Phase 5 Pattern)",
        csapp_ref="CS:APP §3.8 & §3.9 (Strings, Byte Loads & Arrays)",
        bomblab_parallel="Direct match for Bomb Lab Phase 5 (6-char ASCII nibble lookup)",
        briefing=(
            "Bomb Lab Phase 5 reads a 6-character string and transforms each character:\n"
            "  • `movzbl (%rdi,%rax,1), %edx` loads 1 byte (`input[i]`) and zero-extends to 32-bit.\n"
            "  • `andl $0xf, %edx` keeps ONLY the lowest 4 bits (0..15) of the ASCII code.\n"
            "  • `movzbl table(%rdx), %edx` looks up `table[idx]` and stores it in `out[i]`.\n"
            "ASCII quick trick: `'a'` = 0x61 (low nibble 1), `'b'` = 0x62 (2), ..., `'o'` = 0x6f (15);\n"
            "and `'@'` = 0x40 (0), `'A'` = 0x41 (1), ..., `'O'` = 0x4f (15)!"
        ),
        assembly=(
            "# Lookup table in .rodata:\n"
            "#   index:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15\n"
            "#   char:   m  a  d  u  i  e  r  s  n  f  o  t  v  b  y  l\n"
            "# Goal: output string in %rsi must equal \"flyers\"\n"
            "cipher_transform:\n"
            "    movl    $0, %eax\n"
            ".L_loop:\n"
            "    movzbl  (%rdi,%rax,1), %edx\n"
            "    andl    $0xf, %edx\n"
            "    movzbl  table(%rdx), %edx\n"
            "    movb    %dl, (%rsi,%rax,1)\n"
            "    addq    $1, %rax\n"
            "    cmpq    $6, %rax\n"
            "    jne     .L_loop\n"
            "    movb    $0, 6(%rsi)\n"
            "    ret"
        ),
        prompt='Enter ANY 6-character ASCII string that transforms into "flyers":',
        hints=[
            'Find the table index (0..15) of each letter in "flyers": f=9, l=15, y=14, e=5, r=6, s=7.',
            "Pick any ASCII characters whose low 4 bits (`ord(c) & 0xf`) are 9, 15, 14, 5, 6, 7. Remember `'a'` has low nibble 1, `'b'`=2, ..., `'i'`=9, ..., `'o'`=15!",
            "Using lowercase letters: 9='i', 15='o', 14='n', 5='e', 6='f', 7='g' -> `ionefg` (or uppercase `IONEFG`).",
        ],
        explanation=(
            'Mapping "flyers" backwards through `table = "maduiersnfotvbyl"`:\n'
            "  'f' -> index  9 (0x9) -> e.g. 'i' (0x69) or 'I' (0x49)\n"
            "  'l' -> index 15 (0xf) -> e.g. 'o' (0x6f) or 'O' (0x4f)\n"
            "  'y' -> index 14 (0xe) -> e.g. 'n' (0x6e) or 'N' (0x4e)\n"
            "  'e' -> index  5 (0x5) -> e.g. 'e' (0x65) or 'E' (0x45)\n"
            "  'r' -> index  6 (0x6) -> e.g. 'f' (0x66) or 'F' (0x46)\n"
            "  's' -> index  7 (0x7) -> e.g. 'g' (0x67) or 'G' (0x47)\n"
            "So `ionefg` (and hundreds of other 6-char strings with the same low nibbles) works!"
        ),
        validator=_validate_level08_cipher,
    ),
    # =========================================================================
    # TIER 3: Real Compiled x86-64 Binaries (objdump & gdb Hands-On!)
    # =========================================================================
    Level(
        number=9,
        tier=3,
        tier_name="Tier 3: Real Binaries with objdump & gdb",
        title="First Real Binary: objdump -d & gdb x/s (Phase 1)",
        csapp_ref="CS:APP §3.2.2 & Bomb Lab Phase 1",
        bomblab_parallel="Real compiled ELF binary: build/level09",
        briefing=(
            "Welcome to Tier 3! No more pre-formatted snippets—now you inspect REAL compiled\n"
            "x86-64 binaries in `build/` using `objdump` and `gdb`, just like the real Bomb Lab.\n"
            "\n"
            "Open a second terminal (or background this one) and run:\n"
            "  1. Disassemble phase_1:\n"
            "       objdump -d build/level09 | grep -A 25 '<phase_1>:'\n"
            "  2. Find the address loaded into `%rsi` (2nd arg to `strings_not_equal`).\n"
            "  3. Inspect that address in gdb:\n"
            "       gdb -batch -ex 'x/s 0x402...' build/level09\n"
            "     (Or run `gdb build/level09`, then `b explode_bomb`, `disas phase_1`, `x/s ...`.)"
        ),
        assembly=None,
        prompt="Run objdump/gdb on `build/level09` and enter the exact passphrase that defuses phase_1:",
        hints=[
            "Run `objdump -d build/level09 | grep -A 20 '<phase_1>:'` and look for the `mov $0x402..., %esi` (or `%rsi`) right before `call <strings_not_equal>`.",
            "In `gdb build/level09`, run `disas phase_1`, find the hex address moved into `%esi` (or `%rsi` via `SECRET`), and inspect it with `x/s <addr>` (or `x/s *(char**)<addr>` if it loads through a pointer!).",
            "Watch carefully: `SECRET` is a `static const char *` OR direct `.rodata` string! If you see `mov 0x404..., %rsi` (no `$`), that's a pointer in memory -> use `x/s *(char**)0x404...` in gdb. Or just `b strings_not_equal`, run with any dummy input, and type `x/s $rsi`!",
        ],
        explanation=(
            "Two rock-solid Bomb Lab techniques work here:\n"
            "  • Static (`objdump`): inspect `phase_1`, follow the address passed in `%rsi`.\n"
            "  • Dynamic (`gdb` — works even through indirection!):\n"
            "      gdb build/level09\n"
            "      (gdb) b explode_bomb\n"
            "      (gdb) b strings_not_equal\n"
            "      (gdb) r\n"
            "      (type any dummy string)\n"
            "      (gdb) x/s $rsi\n"
            "Setting `b explode_bomb` FIRST is the golden rule of Bomb Lab—it saves you from\n"
            "ever blowing up the real bomb while experimenting in gdb!"
        ),
        binary_relpath="build/level09",
    ),
    Level(
        number=10,
        tier=3,
        tier_name="Tier 3: Real Binaries with objdump & gdb",
        title="Loops, Stack Arrays & GDB Stepping (Phase 2)",
        csapp_ref="CS:APP §3.6.7 & Bomb Lab Phase 2",
        bomblab_parallel="Real compiled ELF binary: build/level10",
        briefing=(
            "Target binary: `build/level10`\n"
            "Just like Bomb Lab Phase 2, `phase_2` calls `read_six_numbers` to parse 6 ints\n"
            "onto the stack, checks the first element, and then loops over the rest.\n"
            "\n"
            "Recommended workflow:\n"
            "  1. `objdump -d build/level10 | grep -A 45 '<phase_2>:'`\n"
            "  2. Find the check on `(%rsp)` (that's `nums[0]`).\n"
            "  3. Read the loop body: how is `nums[i]` computed from `nums[i-1]` and `i`?\n"
            "  4. Verify in gdb: `b explode_bomb`, `b phase_2`, `r`, `x/6dw $rsp` after `read_six_numbers`!"
        ),
        assembly=None,
        prompt="Inspect `build/level10` and enter the 6 space-separated integers that defuse phase_2:",
        hints=[
            "Look right after `call <read_six_numbers>`: `cmpl $0x1, (%rsp)` checks that the first number is `1`.",
            "Inside the loop, notice `leal (%rax,%rcx,2), %edx` (or `add %eax,%eax` + `add %ebx,%eax`): each element is `2 * prev + index` where index runs 1, 2, 3, 4, 5.",
            "Compute the 6 numbers: 1, 2(1)+1=3, 2(3)+2=8, 2(8)+3=19, 2(19)+4=42, 2(42)+5=89 -> `1 3 8 19 42 89`.",
        ],
        explanation=(
            "In `build/level10`, `phase_2` enforces:\n"
            "  nums[0] == 1\n"
            "  nums[i] == 2 * nums[i-1] + i   for i = 1..5\n"
            "Giving: `1 3 8 19 42 89`.\n"
            "Pro GDB tip: whenever a phase calls `sscanf`, set a breakpoint right after the\n"
            "call and run `x/6dw $rsp` to verify your parsed integers are where you expect them."
        ),
        binary_relpath="build/level10",
    ),
    Level(
        number=11,
        tier=3,
        tier_name="Tier 3: Real Binaries with objdump & gdb",
        title="Inspecting a Real Jump Table in .rodata (Phase 3)",
        csapp_ref="CS:APP §3.6.8 & Bomb Lab Phase 3",
        bomblab_parallel="Real compiled ELF binary: build/level11",
        briefing=(
            "Target binary: `build/level11`\n"
            "`phase_3` reads `<index> <char> <number>` (e.g. `2 k 755`), checks `index <= 7`\n"
            "unsigned (`ja`), and jumps through a real GCC jump table in `.rodata`!\n"
            "\n"
            "Recommended workflow:\n"
            "  1. `objdump -d build/level11 | grep -A 70 '<phase_3>:'`\n"
            "  2. Find the format string passed to `sscanf` (`x/s 0x402...` in gdb) to confirm input format.\n"
            "  3. Find the indirect jump `jmp *0x402...(,%rax,8)`.\n"
            "  4. Inspect the 8 jump-table pointers in gdb:\n"
            "       `x/8gx 0x402...`\n"
            "  5. Pick ANY index 0..7, follow its target address in `disas phase_3`, and note the\n"
            "     expected ASCII char (`p/c 0x..`) and integer!"
        ),
        assembly=None,
        prompt="Inspect `build/level11` and enter ANY valid `<index> <char> <number>` that defuses phase_3:",
        hints=[
            "In `gdb build/level11`, run `disas phase_3`. Find `jmp *0x402...(,%rax,8)` and inspect the 8 addresses with `x/8gx <table_addr>`.",
            "Pick index 0 (the first address in `x/8gx <table_addr>`), look at that address in `disas phase_3`, and see what constants are moved into the character and integer registers.",
            "For example, case 0 sets char `'q'` (0x71) and int `777` (0x309), so `0 q 777` works! (Cases 1..7 each have their own valid pair too.)",
        ],
        explanation=(
            "All 8 valid answers for `build/level11`:\n"
            "  0 q 777 | 1 b 214 | 2 k 755 | 3 m 251\n"
            "  4 o 160 | 5 t 458 | 6 v 780 | 7 x 524\n"
            "In the real Bomb Lab Phase 3, you only need to solve ONE valid case—pick\n"
            "index 0 or 1, inspect `x/8gx <table_addr>`, and read the two constants it sets."
        ),
        binary_relpath="build/level11",
    ),
    Level(
        number=12,
        tier=3,
        tier_name="Tier 3: Real Binaries with objdump & gdb",
        title="Capstone: 3-Phase Mini-Bomb (Phases 4, 5 & 6!)",
        csapp_ref="CS:APP §3.7–§3.9 & Bomb Lab Phases 4, 5, 6",
        bomblab_parallel="Full multi-phase mini-bomb binary: build/level12",
        briefing=(
            "FINAL BOSS: `build/level12` is a real 3-phase mini-bomb combining the hardest\n"
            "Bomb Lab skills into one binary!\n"
            "  • Phase A (`phase_a` + `func4`): recursive binary search (Bomb Lab Phase 4).\n"
            "  • Phase B (`phase_b`): 6-char low-nibble lookup table cipher (Bomb Lab Phase 5).\n"
            "  • Phase C (`phase_c` + `node1`..`node6`): 6-node linked list in `.data` that\n"
            "    you reorder by node ID (1..6) into sorted order (Bomb Lab Phase 6)!\n"
            "\n"
            "Essential GDB commands for Phase C (linked lists!):\n"
            "  • `x/2wx &node1` and `x/gx (char*)&node1 + 8`  (value at +0, id at +4, next at +8)\n"
            "  • Or inspect all 6 nodes cleanly:\n"
            "      `x/4wx &node1` (first 2 words = value, id; next 2 words = 64-bit next pointer!)\n"
            "  • Tip: You can also test your 3 lines directly with `./build/level12 psol.txt`!"
        ),
        assembly=None,
        prompt="Enter the 3 solution lines for `build/level12` (Phase A, Phase B, Phase C):",
        multiline_prompts=[
            "  Phase A (two ints): ",
            "  Phase B (6-char string): ",
            "  Phase C (6 ints, 1..6): ",
        ],
        hints=[
            "Phase A: `disas phase_a` & `disas func4`. Notice `phase_a` checks `func4(a, 0, 14) == 7` and `b == 7`. Returning 7 means taking the RIGHT branch (`2*r + 1`) 3 times in a row -> a = 14!",
            'Phase B: `disas phase_b`. Inspect the 16-byte lookup table (`x/s <CIPHER_TABLE>`) and the target string (`x/s <PHASE_B_TARGET>` -> `"defuse"`). Find the index 0..15 of each target letter in `"qwertzuioasdfghj"`: d=11, e=2, f=12, u=6, s=10, e=2 -> e.g. `kblfjb`.',
            "Phase C: In gdb, check the values of `node1`..`node6` with `x/2dw &node1` .. `x/2dw &node6`: node1=332, node2=168, node3=924, node4=691, node5=477, node6=815. Check the final loop in `phase_c`: it explodes if `cur->value < cur->next->value`, so we need DESCENDING order: `3 6 4 5 1 2`!",
        ],
        explanation=(
            "Full Mini-Bomb Capstone Breakdown:\n"
            "  • Phase A: `14 7`  (func4(14, 0, 14) takes Right->Right->Right->Match = 7)\n"
            "  • Phase B: e.g. `kblfjb` (low nibbles 11,2,12,6,10,2 in \"qwertzuioasdfghj\" -> \"defuse\")\n"
            "  • Phase C: `3 6 4 5 1 2` (sorts node values descending: 924, 815, 691, 477, 332, 168)\n"
            "\n"
            "You just solved every single pattern from CS:APP Bomb Lab Phases 1 through 6\n"
            "using real objdump and gdb on x86-64 binaries. You are ready for the real Bomb Lab!"
        ),
        binary_relpath="build/level12",
    ),
]


def get_level(num: int) -> Level | None:
    for lvl in LEVELS:
        if lvl.number == num:
            return lvl
    return None
