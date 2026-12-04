// smart.c - Lop C + fallback + logic thong minh cho AI Agent
#include "smart.h"
#include <string.h>
#if defined(__x86_64__) && defined(SMART_USE_ASM)
extern size_t smart_strlen_asm(const char *s);
extern void *smart_memcpy_asm(void *dst, const void *src, size_t n);
extern uint64_t smart_hash_asm(const void *data, size_t len);
extern void smart_vec_add_asm(float *dst, const float *a, const float *b, size_t n);
#endif
size_t smart_strlen(const char *s) {
    if (!s) return 0;
#if defined(__x86_64__) && defined(SMART_USE_ASM)
    return smart_strlen_asm(s);
#else
    size_t n = 0; while (s[n]) n++; return n;
#endif
}
void *smart_memcpy(void *dst, const void *src, size_t n) {
    if (!dst || !src || n == 0) return dst;
#if defined(__x86_64__) && defined(SMART_USE_ASM)
    return smart_memcpy_asm(dst, src, n);
#else
    unsigned char *d = (unsigned char*)dst; const unsigned char *s = (const unsigned char*)src;
    for (size_t i = 0; i < n; i++) d[i] = s[i]; return dst;
#endif
}
uint64_t smart_hash(const void *data, size_t len) {
    if (!data || len == 0) return 14695981039346656037ULL;
#if defined(__x86_64__) && defined(SMART_USE_ASM)
    return smart_hash_asm(data, len);
#else
    uint64_t h = 14695981039346656037ULL; const unsigned char *p = (const unsigned char*)data;
    for (size_t i = 0; i < len; i++) { h ^= p[i]; h *= 1099511628211ULL; }
    return h;
#endif
}
void smart_vec_add(float *dst, const float *a, const float *b, size_t n) {
    if (!dst || !a || !b || n == 0) return;
#if defined(__x86_64__) && defined(SMART_USE_ASM)
    smart_vec_add_asm(dst, a, b, n);
#else
    for (size_t i = 0; i < n; i++) dst[i] = a[i] + b[i];
#endif
}
size_t smart_chunk(const char *text, size_t len, size_t chunk_size, size_t *out_offsets, size_t max_chunks) {
    if (!text || !out_offsets || chunk_size == 0 || max_chunks == 0) return 0;
    size_t count = 0; size_t pos = 0;
    while (pos < len && count < max_chunks) {
        out_offsets[count++] = pos;
        if (pos + chunk_size >= len) break;
        size_t end = pos + chunk_size; size_t back = 200; if (back > chunk_size) back = chunk_size;
        size_t cut = end;
        for (size_t i = 0; i < back; i++) { char c = text[end - i]; if (c == ' ' || c == '\n' || c == '.' || c == ',') { cut = end - i + 1; break; } }
        pos = cut;
        while (pos < len && (text[pos] == ' ' || text[pos] == '\n')) pos++;
    }
    return count;
}
size_t smart_estimate_tokens(const char *text) {
    if (!text) return 0;
    size_t len = smart_strlen(text); if (len == 0) return 0;
    size_t utf8 = 0; for (size_t i = 0; i < len; i++) if ((unsigned char)text[i] > 127) utf8++;
    if (utf8 * 2 > len) return len / 2 + 1;
    return len / 4 + 1;
}
