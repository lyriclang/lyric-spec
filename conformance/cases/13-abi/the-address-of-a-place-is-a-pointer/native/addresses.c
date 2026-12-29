#include <stdarg.h>
#include <stdint.h>
typedef struct { int32_t x; int32_t y; } P;
void set(int32_t *out) { *out = 41; }
int32_t get(const int32_t *in) { return *in + 1; }
void swap_p(P *p) { int32_t t = p->x; p->x = p->y; p->y = t; }
int32_t sum_p(const P *p) { return p->x + p->y; }
void maybe(int32_t *out) { if (out) *out += 100; }
void fill(void *out) { *(int32_t *)out = 7; }
void chain(int32_t **pp) { **pp += 1000; }
int32_t first(const uint8_t *b) { return b[0]; }
