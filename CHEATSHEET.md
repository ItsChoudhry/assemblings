# CS:APP Chapter 3 & Bomb Lab Cheat Sheet (x86-64 AT&T Syntax)

Use this as your desk reference while working through the trainer and the real CMU Bomb Lab.

---

## 1. Registers & Calling Convention (System V AMD64 / Linux)

| 64-bit | 32-bit | 16-bit | 8-bit | Role | Caller/Callee-saved |
|---|---|---|---|---|---|
| `%rax` | `%eax` | `%ax` | `%al` | **Return value** | Caller-saved |
| `%rdi` | `%edi` | `%di` | `%dil` | **1st argument** | Caller-saved |
| `%rsi` | `%esi` | `%si` | `%sil` | **2nd argument** | Caller-saved |
| `%rdx` | `%edx` | `%dx` | `%dl` | **3rd argument** | Caller-saved |
| `%rcx` | `%ecx` | `%cx` | `%cl` | **4th argument** | Caller-saved |
| `%r8`  | `%r8d` | `%r8w` | `%r8b` | **5th argument** | Caller-saved |
| `%r9`  | `%r9d` | `%r9w` | `%r9b` | **6th argument** | Caller-saved |
| `%rsp` | `%esp` | `%sp` | `%spl` | **Stack pointer** (top of stack) | Special |
| `%rbx`, `%rbp`, `%r12`–`%r15` | `%ebx`, ... | ... | ... | General purpose | **Callee-saved** (preserved across `call`) |

> **Rule of thumb:** Writing to a 32-bit register (e.g. `movl $1, %eax`) automatically zero-extends the upper 32 bits of `%rax`.

---

## 2. AT&T Syntax Rules

- **Operand order is ALWAYS `source, destination`:**
  - `movq %rdi, %rax`  →  `%rax = %rdi`
  - `subq %rsi, %rax`  →  `%rax = %rax - %rsi`
- **Prefixes:**
  - `$42` / `$0x2a` = constant (immediate)
  - `%rax` = register
  - `0x402010` (no `$`) = memory at address `0x402010`
- **Memory addressing `D(Rb, Ri, S)`** computes address `D + Rb + Ri * S` (`S ∈ {1, 2, 4, 8}`):
  - `movl (%rdi,%rax,4), %edx` → loads `int` from `rdi[rax]`
  - `leaq (%rdi,%rdi,2), %rax` → **NO memory read!** Just computes `%rax = 3 * %rdi`

---

## 3. The #1 Trap: `cmp` and `test`

- `cmpl B, A` computes **`A - B`** (second minus first!) and sets flags without saving the result.
- Read `cmpl B, A` followed by `jXX label` **from right to left**: *"if `A XX B`, jump to `label`."*

| Instruction | Jump condition (after `cmp B, A`) | Signed or Unsigned? |
|---|---|---|
| `je` / `jz` | `A == B` | Both |
| `jne` / `jnz` | `A != B` | Both |
| `jg` / `jge` | `A > B` / `A >= B` | **Signed** |
| `jl` / `jle` | `A < B` / `A <= B` | **Signed** |
| `ja` / `jae` | `A > B` / `A >= B` | **Unsigned** (also catches negatives!) |
| `jb` / `jbe` | `A < B` / `A <= B` | **Unsigned** |

- `testl %eax, %eax` computes `%eax & %eax`:
  - followed by `je` → jump if `%eax == 0`
  - followed by `js` → jump if `%eax < 0` (sign bit set)

---

## 4. `objdump` Workflow

```bash
# Full disassembly of a binary to a text file so you can annotate it
objdump -d build/level10 > level10.s

# Disassemble just one function
objdump -d build/level10 | grep -A 50 '<phase_2>:'

# List symbol addresses (functions & global variables like node1..node6)
nm build/level12 | grep -E 'phase_|func4|node'

# Dump read-only strings / tables in .rodata
objdump -s -j .rodata build/level09
```

---

## 5. `gdb` Survival Guide for Bomb Lab

**GOLDEN RULE:** Always set `b explode_bomb` BEFORE running!

```gdb
# Start gdb on a binary (or pass a solution file to `r`)
gdb build/level12

(gdb) b explode_bomb        # NEVER forget this!
(gdb) b phase_a             # Break at the phase you're solving
(gdb) r                     # Run (or `r psol.txt` to feed saved answers)

# Reading code
(gdb) disas                 # Disassemble current function
(gdb) disas func4           # Disassemble another function
(gdb) layout asm            # Split-screen assembly view (Ctrl+X A to toggle)

# Stepping
(gdb) ni                    # Next instruction (steps OVER `call`)
(gdb) si                    # Step instruction (steps INTO `call`)
(gdb) finish                # Run until current function returns
(gdb) c                     # Continue to next breakpoint

# Inspecting registers & memory:  x/<count><format><size> <address>
#   formats: x=hex, d=signed dec, u=unsigned dec, s=C string, c=char, i=instruction
#   sizes:   b=1B, h=2B, w=4B (int), g=8B (pointer/long)
(gdb) info reg              # Show all registers
(gdb) p/d $rax              # Print %rax in decimal
(gdb) p/x $rdi              # Print %rdi in hex
(gdb) p/c 0x71              # Print ASCII character for 0x71 ('q')
(gdb) x/s $rsi              # Print null-terminated string at %rsi
(gdb) x/6dw $rsp            # Print 6 signed 32-bit ints on the stack
(gdb) x/8gx 0x402040        # Print 8 64-bit hex pointers (e.g. jump table!)
(gdb) x/2dw &node1          # Print value & id of a Bomb Lab Phase 6 node
(gdb) x/gx (char*)&node1+8  # Print the `next` pointer at offset +8
```

---

## 6. Bomb Lab Phase Cheat Map

| Bomb Lab Phase | Typical Assembly Signature | First Move in GDB |
|---|---|---|
| **Phase 1** | `mov $0x402..., %esi; call strings_not_equal` | `x/s 0x402...` (or `b strings_not_equal` → `x/s $rsi`) |
| **Phase 2** | `call read_six_numbers` + loop over `(%rsp)` | `b` after `read_six_numbers`, trace loop recurrence |
| **Phase 3** | `cmpl $7, %eax; ja explode` + `jmp *0x402...(,%rax,8)` | `x/8gx 0x402...` to read jump table, pick case 0 |
| **Phase 4** | `sscanf("%d %d")` + recursive `call func4` | Translate `func4` to 6 lines of C and trace backwards |
| **Phase 5** | `strlen == 6` + `and $0xf, %edx` + table lookup | `x/s <table_addr>` and `x/s <target_addr>`, match low nibbles |
| **Phase 6** | 6 distinct ints `1..6` + `node1`..`node6` structs | `x/2dw &node1`..`&node6`, check if sorted ascending or descending |
