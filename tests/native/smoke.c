/* Native smoke test for the optional C + ASM library. */
#include <assert.h>
#include <string.h>

#include "smart.h"

int main(void) {
    const char *text = "hello world";
    char copy[12] = {0};

    assert(smart_strlen(text) == 11);
    assert(smart_strlen("") == 0);
    assert(smart_memcpy(copy, text, 12) == copy);
    assert(strcmp(copy, text) == 0);
    assert(smart_hash(text, 11) == smart_hash(text, 11));
    assert(smart_estimate_tokens(text) > 0);

    /* The vectorized strlen must work at every alignment and length. */
    char aligned[96];
    for (size_t offset = 0; offset < 32; offset++) {
        memset(aligned, 0xAA, sizeof(aligned));
        memset(aligned + offset, 'x', 33);
        aligned[offset + 33] = '\0';
        assert(smart_strlen(aligned + offset) == 33);
    }

    float a[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    float b[8] = {8, 7, 6, 5, 4, 3, 2, 1};
    float dst[8] = {0};
    smart_vec_add(dst, a, b, 8);
    for (size_t i = 0; i < 8; i++) {
        assert(dst[i] == 9.0f);
    }

    size_t offsets[8] = {0};
    size_t count = smart_chunk("hello world foo bar", 19, 6, offsets, 8);
    assert(count >= 2);
    assert(offsets[0] == 0);

    return 0;
}
