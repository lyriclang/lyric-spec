#include <stddef.h>
#include <stdint.h>
int64_t sum(const int32_t *p, int64_t n) { int64_t s = 0; for (int64_t i = 0; i < n; i++) s = s * 10 + p[i]; return s; }
void twice(int32_t *p, int64_t n) { for (int64_t i = 0; i < n; i++) p[i] *= 2; }
int64_t usable(const int32_t *p) { return p != NULL && ((uintptr_t)p % _Alignof(int32_t)) == 0; }
int64_t usable64(const int64_t *p) { return p != NULL && ((uintptr_t)p % _Alignof(int64_t)) == 0; }
int64_t maybe(const int32_t *p) { return p ? 1 : 0; }
int64_t nothing(const void *p) { return p != NULL; }
int64_t bytes(const uint8_t *p, int64_t n) { int64_t s = 0; for (int64_t i = 0; i < n; i++) s += p[i]; return s; }
void put(void *p) { *(uint8_t *)p = 65; }
typedef int64_t (*summer)(const int32_t *, int64_t);
summer give(void) { return sum; }
