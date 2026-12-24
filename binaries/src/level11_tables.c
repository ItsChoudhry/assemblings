#include <stdio.h>
#include <stdlib.h>
#include <string.h>

__attribute__((noinline))
void explode_bomb(void) {
    printf("\nBOOM!!!\n");
    printf("The bomb has blown up.\n");
    exit(1);
}

__attribute__((noinline))
void phase_3(const char *input) {
    int idx = 0;
    char ch = 0;
    int val = 0;

    if (sscanf(input, "%d %c %d", &idx, &ch, &val) < 3) {
        explode_bomb();
    }

    char expected_ch;
    int expected_val;

    switch (idx) {
        case 0:
            expected_ch = 'q';
            expected_val = 777;
            break;
        case 1:
            expected_ch = 'b';
            expected_val = 214;
            break;
        case 2:
            expected_ch = 'k';
            expected_val = 755;
            break;
        case 3:
            expected_ch = 'm';
            expected_val = 251;
            break;
        case 4:
            expected_ch = 'o';
            expected_val = 160;
            break;
        case 5:
            expected_ch = 't';
            expected_val = 458;
            break;
        case 6:
            expected_ch = 'v';
            expected_val = 780;
            break;
        case 7:
            expected_ch = 'x';
            expected_val = 524;
            break;
        default:
            explode_bomb();
            return;
    }

    if (ch != expected_ch || val != expected_val) {
        explode_bomb();
    }
}

int main(void) {
    char buf[256];
    printf("Level 11 Mini-Bomb (Phase 3 jump-table style)\n");
    printf("Enter: <index 0-7> <char> <number>: ");
    fflush(stdout);

    if (!fgets(buf, sizeof(buf), stdin)) {
        explode_bomb();
    }
    buf[strcspn(buf, "\r\n")] = '\0';

    phase_3(buf);
    printf("Phase 3 defused! Jump tables hold no secrets from you.\n");
    return 0;
}
