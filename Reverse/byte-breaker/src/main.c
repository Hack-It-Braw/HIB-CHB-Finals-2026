#include <stdio.h>
#include <string.h>

static const unsigned char target[] = {
    0x12, 0x16, 0x1e, 0x2a, 0x44, 0x7a, 0x40, 0x1a,
    0x50, 0x3e, 0x23, 0x59, 0x8f, 0x55, 0x51
};

static unsigned char transform(unsigned char c, int idx) {
    return (unsigned char)((c ^ 0x5a) + (idx * 3));
}

int main(void) {
    char buf[128] = {0};

    puts("byte-breaker");
    printf("flag> ");
    if (scanf("%127s", buf) != 1) {
        return 1;
    }

    if (strlen(buf) != sizeof(target)) {
        puts("nope");
        return 1;
    }

    for (int i = 0; i < (int)sizeof(target); i++) {
        if (transform((unsigned char)buf[i], i) != target[i]) {
            puts("nope");
            return 1;
        }
    }

    puts("correct");
    return 0;
}
