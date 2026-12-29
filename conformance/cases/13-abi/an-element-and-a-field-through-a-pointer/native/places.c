#include <stdint.h>
typedef struct { int32_t x; int32_t y; } Q;
typedef struct P { int32_t x; int32_t y; Q q; int32_t a[3]; int32_t offset; int32_t (*twice)(int32_t); struct P *next; } P;
static int32_t tw(int32_t v) { return 2 * v; }
static P ps[3] = {{1,2,{10,11},{7,8,9},100,tw,0},{3,4,{12,13},{4,5,6},101,tw,0},{5,6,{14,15},{1,2,3},102,tw,0}};
static int32_t ns[4] = {10,20,30,40};
P *points(void) { ps[0].next = &ps[1]; return ps; }
P *mid(void) { return &ps[1]; }
int32_t *numbers(void) { return ns; }
int64_t sum(void) { int64_t s = 0; for (int i = 0; i < 3; i++) s = s * 1000 + ps[i].x + ps[i].q.y + ps[i].a[1] + ps[i].offset; return s; }
int64_t nsum(void) { return ns[0] * 1000000 + ns[1] * 10000 + ns[2] * 100 + ns[3]; }
