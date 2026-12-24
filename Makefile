CC := gcc
# Flags chosen to produce clean, CS:APP Chapter 3 authentic x86-64 disassembly:
#   -O1                         : realistic register allocation, no bloated stack spills
#   -no-pie                     : fixed 0x40xxxx addresses (easy to read in objdump & gdb)
#   -fno-stack-protector        : removes stack canary noise
#   -fcf-protection=none        : removes endbr64 noise
#   -fno-asynchronous-unwind-tables : cleaner disassembly output
#   -fno-jump-tables is NOT set : we WANT real jump tables for level11!
CFLAGS := -O1 -fno-pie -no-pie -fno-stack-protector -fcf-protection=none -fno-asynchronous-unwind-tables -Wall -Wextra

BUILD_DIR := build
TARGETS := $(BUILD_DIR)/level09 $(BUILD_DIR)/level10 $(BUILD_DIR)/level11 $(BUILD_DIR)/level12

.PHONY: all clean

all: $(TARGETS)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/level09: binaries/src/level09_strings.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -o $@ $<
	strip --strip-debug $@

$(BUILD_DIR)/level10: binaries/src/level10_loop.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -o $@ $<
	strip --strip-debug $@

$(BUILD_DIR)/level11: binaries/src/level11_tables.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -fno-tree-switch-conversion -o $@ $<
	strip --strip-debug $@

$(BUILD_DIR)/level12: binaries/src/level12_minibomb.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -o $@ $<
	strip --strip-debug $@

clean:
	rm -rf $(BUILD_DIR)
