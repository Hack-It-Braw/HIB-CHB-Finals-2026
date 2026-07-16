#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

struct session {
    char name[32];
    unsigned int access;
};

static void win(void) {
    const char *flag = getenv("GZCTF_FLAG");
    if (!flag) {
        flag = "HIB{greeting_overflow_local}";
    }
    puts(flag);
}

int main(void) {
    struct session state = { .name = {0}, .access = 0 };

    setbuf(stdout, NULL);
    puts("Welcome to the guest portal.");
    puts("Tell me your name:");
    read(0, state.name, 64);

    if (state.access == 0x13371337) {
        puts("Access granted.");
        win();
        return 0;
    }

    puts("Access denied.");
    return 0;
}
