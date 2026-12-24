#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct node {
    int value;
    int id;
    struct node *next;
};

struct node node6 = { 815, 6, NULL };
struct node node5 = { 477, 5, &node6 };
struct node node4 = { 691, 4, &node5 };
struct node node3 = { 924, 3, &node4 };
struct node node2 = { 168, 2, &node3 };
struct node node1 = { 332, 1, &node2 };

static const char CIPHER_TABLE[17] = "qwertzuioasdfghj";
static const char PHASE_B_TARGET[] = "defuse";

__attribute__((noinline))
void explode_bomb(void) {
    printf("\nBOOM!!!\n");
    printf("The bomb has blown up.\n");
    exit(1);
}

__attribute__((noinline))
int func4(int target, int lo, int hi) {
    int diff = hi - lo;
    int mid = (diff + ((unsigned int)diff >> 31)) >> 1;
    mid += lo;
    if (mid > target) {
        return 2 * func4(target, lo, mid - 1);
    }
    if (mid < target) {
        return 2 * func4(target, mid + 1, hi) + 1;
    }
    return 0;
}

__attribute__((noinline))
void phase_a(const char *input) {
    int a = 0, b = 0;
    if (sscanf(input, "%d %d", &a, &b) != 2) {
        explode_bomb();
    }
    if ((unsigned int)a > 14) {
        explode_bomb();
    }
    if (func4(a, 0, 14) != 7 || b != 7) {
        explode_bomb();
    }
}

__attribute__((noinline))
void phase_b(const char *input) {
    char out[7];
    if (strlen(input) != 6) {
        explode_bomb();
    }
    for (int i = 0; i < 6; i++) {
        unsigned int idx = (unsigned char)input[i] & 0xf;
        out[i] = CIPHER_TABLE[idx];
    }
    out[6] = '\0';
    if (strcmp(out, PHASE_B_TARGET) != 0) {
        explode_bomb();
    }
}

__attribute__((noinline))
void phase_c(const char *input) {
    int nums[6];
    if (sscanf(input, "%d %d %d %d %d %d",
               &nums[0], &nums[1], &nums[2],
               &nums[3], &nums[4], &nums[5]) < 6) {
        explode_bomb();
    }

    for (int i = 0; i < 6; i++) {
        if (nums[i] < 1 || nums[i] > 6) {
            explode_bomb();
        }
        for (int j = i + 1; j < 6; j++) {
            if (nums[i] == nums[j]) {
                explode_bomb();
            }
        }
    }

    struct node *ptrs[6];
    for (int i = 0; i < 6; i++) {
        struct node *cur = &node1;
        for (int step = 1; step < nums[i]; step++) {
            cur = cur->next;
        }
        ptrs[i] = cur;
    }

    struct node *head = ptrs[0];
    struct node *cur = head;
    for (int i = 1; i < 6; i++) {
        cur->next = ptrs[i];
        cur = ptrs[i];
    }
    cur->next = NULL;

    cur = head;
    for (int i = 0; i < 5; i++) {
        if (cur->value < cur->next->value) {
            explode_bomb();
        }
        cur = cur->next;
    }
}

static void read_line(FILE *fp, char *buf, size_t sz) {
    if (!fgets(buf, sz, fp)) {
        explode_bomb();
    }
    buf[strcspn(buf, "\r\n")] = '\0';
}

int main(int argc, char **argv) {
    FILE *fp = stdin;
    if (argc == 2) {
        fp = fopen(argv[1], "r");
        if (!fp) {
            fprintf(stderr, "Error: couldn't open %s\n", argv[1]);
            return 1;
        }
    }

    char buf[256];
    printf("Level 12 Mini-Bomb Capstone (3 Phases: Recursion, Cipher, Linked List)\n");

    if (fp == stdin) { printf("Phase A: "); fflush(stdout); }
    read_line(fp, buf, sizeof(buf));
    phase_a(buf);
    printf("Phase A defused!\n");

    if (fp == stdin) { printf("Phase B: "); fflush(stdout); }
    read_line(fp, buf, sizeof(buf));
    phase_b(buf);
    printf("Phase B defused!\n");

    if (fp == stdin) { printf("Phase C: "); fflush(stdout); }
    read_line(fp, buf, sizeof(buf));
    phase_c(buf);
    printf("Phase C defused!\n");

    printf("Congratulations! You have defused the entire Mini-Bomb!\n");
    if (fp != stdin) {
        fclose(fp);
    }
    return 0;
}
