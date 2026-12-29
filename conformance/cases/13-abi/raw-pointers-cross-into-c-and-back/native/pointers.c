#include <stddef.h>
#include <stdint.h>

static int64_t cells[4] = { 10, 20, 30, 40 };
static int64_t *slot = &cells[2];

int64_t *cells_mut(void) { return cells; }
int64_t **slot_at(void) { return &slot; }
int64_t *nothing(void) { return NULL; }
int64_t sum2(const int64_t *a, const int64_t *b) { return *a + *b; }
int64_t read_void(const void *p) { return *(const int64_t *)p; }
int64_t deref2(const int64_t *const *pp) { return **pp; }
int64_t or_minus(const int64_t *p) { return p ? *p : -1; }
void bump(int64_t *p) { *p += 1; }

typedef struct { const int64_t *ro; int64_t *rw; } Pair;
Pair pair(void) { Pair p = { &cells[0], &cells[1] }; return p; }
int64_t sum_pair(Pair p) { return *p.ro + *p.rw; }
