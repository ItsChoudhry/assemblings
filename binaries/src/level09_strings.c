#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *SECRET = "Assembly is just C without the seatbelt.";

__attribute__((noinline))
void explode_bomb(void) {
    printf("\nBOOM!!!\n");
    printf("The bomb has blown up.\n");
    exit(1);
}

__attribute__((noinline))
int strings_not_equal(const char *a, const char *b) {
    while (*a != '\0' && *b != '\0') {
        if (*a != *b) {
            return 1;
        }
        a++;
        b++;
    }
    return (*a != *b);
}

__attribute__((noinline))
void phase_1(const char *input) {
    if (strings_not_equal(input, SECRET)) {
        explode_bomb();
    }
}

int main(void) {
    char buf[256];
    printf("Level 09 Mini-Bomb (Phase 1 style)\n");
    printf("Enter passphrase: ");
    fflush(stdout);

    if (!fgets(buf, sizeof(buf), stdin)) {
        explode_bomb();
    }
    buf[strcspn(buf, "\r\n")] = '\0';

    phase_1(buf);
    printf("Phase 1 defused! Nice work reading .rodata.\n");
    return 0;
}
