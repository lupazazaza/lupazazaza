/* Carrier Shadow (CSCTF 2026): dump the hidden program when the carrier finishes loading it.
 *
 *   gcc -shared -fPIC -o hook.so hook.c -ldl
 *   LD_PRELOAD=./hook.so timeout 20 ./carrier-shadow </dev/null
 *
 * The addresses come from an strace of the carrier: the payload is mapped at 0x400000, and
 * mprotect(0x408000) is the last call before it starts. Run unknown binaries only in a sandbox.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <sys/mman.h>

int mprotect(void *addr, size_t len, int prot)
{
    static int (*real)(void *, size_t, int);
    if (!real)
        real = dlsym(RTLD_NEXT, "mprotect");
    if ((unsigned long)addr == 0x408000) {
        FILE *f = fopen("payload.bin", "wb");
        if (f) {
            fwrite((void *)0x400000, 1, 0x8000, f);
            fclose(f);
        }
    }
    return real(addr, len, prot);
}
