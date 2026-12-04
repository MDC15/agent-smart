// smart.h - SMART lib C + ASM v1.1
#pragma once
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
size_t smart_strlen(const char *s);
void *smart_memcpy(void *dst, const void *src, size_t n);
uint64_t smart_hash(const void *data, size_t len);
void smart_vec_add(float *dst, const float *a, const float *b, size_t n);
size_t smart_chunk(const char *text, size_t len, size_t chunk_size, size_t *offsets, size_t max_chunks);
size_t smart_estimate_tokens(const char *text);
#ifdef __cplusplus
}
#endif
