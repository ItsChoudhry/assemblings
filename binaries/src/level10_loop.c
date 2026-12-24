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
void read_six_numbers(const char *input, int *nums) {
    int count = sscanf(input, "%d %d %d %d %d %d",
                       &nums[0], &nums[1], &nums[2],
                       &nums[3], &nums[4], &nums[5]);
    if (count < 6) {
        explode_bomb();
    }
}

__attribute__((noinline))
void phase_2(const char *input) {
    int nums[6];
    read_six_numbers(input, nums);

    if (nums[0] != 1) {
        explode_bomb();
    }

    for (int i = 1; i < 6; i++) {
        int expected = nums[i - 1] * 2 + i;
        if (nums[i] != expected) {
            explode_bomb();
        }
    }
}

int main(void) {
    char buf[256];
    printf("Level 10 Mini-Bomb (Phase 2 style)\n");
    printf("Enter 6 space-separated integers: ");
    fflush(stdout);

    if (!fgets(buf, sizeof(buf), stdin)) {
        explode_bomb();
    }
    buf[strcspn(buf, "\r\n")] = '\0';

    phase_2(buf);
    printf("Phase 2 defused! You cracked the loop recurrence.\n");
    return 0;
}
