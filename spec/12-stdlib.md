# 12. Standard library contract

**Base.** Lyric 5.0 [§12](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/12-stdlib.md) applies, with the deviations below.

**Status.** The core written (S2), the standard library's modules (S7a), its iterators (S7c6),
collections (S7d), the strings' members, reading values from text, builders of text, the
format language and `std.fmt` (S7e), the number tower (S7f1), `std.math` (S7f2), `std.encoding`,
`std.hash` and `std.uri` (S10a), `std.toml` (S10c), `std.codec` with the typed reading and writing of `std.json` and `std.toml`
(S10e), `std.net` (S10f), `std.net.http` (S10g); the rest a skeleton, written with the milestone that builds it — until then the design documents decide.

## Written (S2, the core)

1. **The prelude's output** ([07 I8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)): `print(x)` and
   `println(x)` write one value of a core type — `int`, `float`, `bool`, `char`, `string` — as
   text, `println` with a line end; `println()` writes the line end alone. They need no import.
   Other values follow with `Display`.

## Written (S7, the standard library's core)

2. **Modules of the standard library** ([12 Src](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)). `import std.<m>` names a
   module of the standard library, which comes with the toolchain: a path that begins with `std`
   is never a file of the program nor a package (Lyric 5 §4), and one the library does not have is
   `LYS-RES0003`. Its modules are compiled with the program; what one of them keeps `internal`
   stays its own, and only they reach the VM's natives. Its modules and the rights they ask for
   ([17](17-host.md) rule 1) so far: `std.fs` — `exists(path): bool`; `std.os` —
   `env(name): ?string`; `std.fmt` — `format(template, args: Display...)` (rule 12), no right;
   `std.math` (rule 14), no right. The rest come with the milestones that build them.
3. **The adapters of every iterator** (Lyric 5 12 §Iteration; S7c6b1). `std.iter` holds them,
   members of blanket blocks over `I :: [Iterator]` that reach every module without an import —
   the loader adds the module to a program that names one of them: `it.map(f)`, `filter(p)`,
   `take(n)`, `skip(n)`, `takeWhile(p)` — ended for good once `p` failed —, `skipWhile(p)`,
   `stepBy(n)` — the first value and then every `n`th, `n` below 1 a panic (`LYS-RT0008`) —,
   `enumerate()`, each value with its position from 0, `inspect(f)`, `zip(other)` with an
   `Iterable`, `chain(other)` of the same items, `mapNotNull(f)`, `flatMap(f)` and, over an
   iterator of `Iterable`s, `flatten()`, `dedupBy(same)` and, of an `Equatable` item, `dedup()`,
   `scan(init, f)` — `init` first —, `peekable()` with `peek()`, and `rev()` of a `DoubleEnded`
   iterator ([07](07-statements.md) rule 8), and `cycle()` of a `Clone` iterator — its values over
   and over, from a clone each time, none where it has none: a list's walk and a range's clone
   ([05](05-interfaces.md) rule 19). Each gives a class of its own under Lyric 5's name
   (`MapIter`, `FilterIter`, …), lazy: a pull takes from the iterator below what it needs. A
   program imports a class where it writes the type, `import std.iter { MapIter }` (`LYS-SEM0011`
   otherwise). An adapter over a `Closeable` iterator is `Closeable` and passes `close()` on —
   `rev` excepted —, so a loop that leaves `gen().map(f)` early closes the coroutine; `zip` and
   `chain` close both of theirs where both are; `cycle` passes no `close()` on, as Lyric 5's.
4. **The terminators of every iterator** (Lyric 5 12 §Iteration; S7c6b2), `std.iter`'s too: each
   walks the iterator — a class one where it stands, so what a terminator leaves stays left — to
   an answer. `count()`; `fold(init, f)` and `reduce(f)`, the latter `null` without a value;
   `first()`, `last()` and `nth(n)`, `null` where there is no such value, a negative `n`
   included; `any(p)`, `all(p)` (`true` for none) and `none(p)`, stopping at the value that
   decides; `find(p)`, the index of the first value `p` holds for, and `firstWhere(p)`, that value, each
   `null` without one; `forEach(f)`, a function as any — there is no `inline
   fn` ([03](03-types.md) rule 11), so a `return` in its lambda leaves the lambda; `toArray()` and
   `toList()`, the values in a list in one pass, a `List<T>` being a `T[]`; `minBy(key)` and
   `maxBy(key)` over a `TotalOrder` key, the first of equal ones, `null` without a value;
   `partition(p)`, two lists in order; `chunks(n)`, the last shorter, and `windows(n)`, none where
   there are fewer, `n` below 1 a panic (`LYS-RT0008`); `join(sep)`, each value as `{x}` writes
   it — every value prints ([03 Eq](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md)) — with `sep` between each two. Of an element kind:
   `sum()` and `product()` of a `Num`'s values (rule 13), its `zero` and its `one` where there is
   none; `average()` of `int` or of `float` values, a `float` summed as one, `null` where there is
   none; `min()` and
   `max()` of an `Ordered` value, the first of equal ones, `null` without a value. Where the
   items are of no such kind the terminator is not there (`LYS-SEM0012`). `sorted()` of a
   `TotalOrder` item and `sortedBy(cmp)` put the values in a list, stably sorted ([03](03-types.md)
   rule 16; S7c6c2); `groupBy`, `toMap` and `toSet` are std.collections' (rule 6).
5. **Maps** (Lyric 5 12 §Collections; Script [12 Src](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md); S7d2). `std.collections`
   holds `class Map<K :: [Hashable], V>`, whose names are the prelude's: the loader adds the
   module to a program that names `Map` or writes a map literal ([03](03-types.md) rule 14).
   `import std.collections { Map }`, as Lyric 5's own modules write it, names the prelude's own,
   `{ Map as Dict }` under a name of its own — its types and `List`; a name it does not declare
   is `LYS-RES0004`, the module named as a whole `LYS-RES0003` (S7d4). A
   map holds each key once, in the order the keys came — a key taken out and put back comes last.
   `m[k]` is the value under `k` or `null`, `m[k] = v` puts `v` there, `m[k] = null` takes `k`
   out (`IndexSet<K>` of `?V`), `k in m` asks the keys. Its members are Lyric 5's:
   `Map.new()`, `Map.withCapacity(n)` — a negative `n` a panic —, `Map.from(pairs)`, a later
   value of a key replacing the earlier one; `insert(k, v)` and `remove(k)`, the value replaced
   or taken, `null` where there was none; `get(k)`, `containsKey(k)`, `getOr(k, d)`,
   `getOrInsert(k, make)`, `update(k, f)` — whether there was a value —, `retain(p)` — how
   many went —, `length()`, `isEmpty()`, `clear()`. A map is an `Iterable` of its entries,
   `(K, V)`, walked in their order, as `entries()`, `keys()` and `values()` are; a key put in or
   taken out, or the map cleared, while an iterator walks makes its next pull panic
   (`LYS-RT0016`) — writing the value of a key that is there is no change. Pairs collect into a
   map (`FromIterator<(K, V)>`). Two maps are equal where they hold the same keys under equal
   values, in any order, where `V` is an `Equatable`; a map is a `Clone` where `K` and `V` are, a
   map of the clones in the same order. Its Debug form is `{"a": 1, "b": 2}`, `{}` empty. A key
   that is no `Hashable` — a `float`, a list — is refused (`LYS-SEM0028`).
6. **Sets** (Lyric 5 12 §Collections; S7d3). `std.collections` holds `class Set<T :: [Hashable]>`,
   a map's keys, in the order the values came; a program that names `Set`, `Deque` or `Heap`
   gets the module as one that names `Map` does. `Set.new()`, `Set.of(xs)`, `Set.withCapacity(n)` — a negative `n` a
   panic —; `insert(v)`, whether `v` was not there, `remove(v)`, whether it was, `contains(v)` and
   `x in s`, `length()`, `isEmpty()`, `clear()`. A list literal where a set is taken builds one
   (`FromArrayLiteral<T>`), `let s: Set<int> = [1, 2, 2]`, so do `collect()` and `toSet()`. Its
   operations are methods that make a new set, this one's values first, or answer a question:
   `union`, `intersect`, `difference`, `symmetricDifference`, `isSubset` — the empty set is a
   subset of every set —, `isSuperset`, `isDisjoint`. A set is an `Iterable` of its values in
   their order; a value put in or taken out while it is walked makes the next pull panic,
   `LYS-RT0016` naming the set. Two sets are equal where they hold the same values, in any
   order; a set is a `Clone` where `T` is; its Debug form is `{1, 2}`; a value that is no
   `Hashable` — a `float`, a set — is refused (`LYS-SEM0028`). Over every iterator, std.collections
   gathers as Lyric 5's does, a program that names one of them getting the module: `groupBy(key)`,
   a map from each key, in the order the keys came, to its values in their order; `toMap()` of an
   iterator of pairs, a later value of a key replacing the earlier one; `toSet()` of hashable
   values. Where the items are of no such kind the member is not there (`LYS-SEM0012`).
7. **Deques and heaps** (Lyric 5 12 §Collections; S7d4). `class Deque<T>` takes and gives values
   at either end — `pushBack`, `pushFront`, `popFront`, `popBack`, `peekFront`, `peekBack`, the
   last four `null` where it is empty —, `Deque.new()`, `Deque.withCapacity(n)`, `length()`,
   `isEmpty()`; `d[i]` is the value `i` places from the front (`Index<int>`, never written,
   `LYS-SEM0019`), a panic outside `0 ≤ i < length()` (`LYS-RT0003`, a list's text). It is an
   `Iterable` front to back — a push or a pop while it is walked makes the next pull panic,
   `LYS-RT0016` naming the deque —, equal where its values are, in order, where `T` is an
   `Equatable`, a `Clone` where `T` is; its Debug form is a list's, `[1, 2]`. `class Heap<T ::
   [TotalOrder]>` is a binary min-heap: `push(v)`, `peek()` and `pop()` the least value or `null`,
   `Heap.new()`, `Heap.withCapacity(n)`, `Heap.of(xs)` built in linear time, `length()`,
   `isEmpty()`; its Debug form is its values as it holds them, a list's; a `Clone` where `T` is.
   A list literal builds either where it is taken, `let d: Deque<int> = [1, 2]`, so does
   `collect()`.
8. **Strings and characters** (Lyric 5 12 §Strings, §Characters; Script [03 Str](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md); S7e1).
   A string is UTF-8: `length()` counts its bytes, `charCount()` its characters, `isEmpty()`.
   `s[i]` is the character that begins at byte `i` — outside the bytes, or at a byte that
   continues a character, a panic (`LYS-RT0003`); `^n` is no index of a string, a bound of a range
   alone (`LYS-SEM0114`), and a character is never written through the index (`LYS-SEM0019`).
   `s[a..b]`, in a range's every form, `^n` among its bounds, is a **new string** of those bytes
   (03 Str), a bound outside them or inside a character a panic (`LYS-RT0003`). `chars()` gives
   the characters from either end, `charIndices()` each with the byte it begins at;
   `string.fromChars(it)` joins an iterator's characters. A **pattern** is a string, a
   character or a test of characters, `fn(char) -> bool` (S7e2), `interface Pattern` of the
   prelude with Lyric 5's members `matchAt`,
   `matchBefore` and `nextIn` over a string's bytes: `contains(p)`, `startsWith(p)`,
   `endsWith(p)`; `find(p)` and `rfind(p)`, the byte of the first and the last match or `null`,
   an empty pattern at 0 and at the length; `findFrom(p, from)`, the first at or after byte `from`,
   which begins a character or is the length, else a panic (`LYS-RT0003`); `firstOf(chars)`, the byte
   of the first character that is one of the string `chars`' or `null`; `count(p)`, none overlapping another; `c in s` for a
   character; `trimMatches(p)`, `trimStartMatches(p)`, `trimEndMatches(p)`, again and again;
   `stripPrefix(p)` and `stripSuffix(p)`, the rest or `null`; `replace(p, with)` and
   `replaceN(p, with, n)` — a pattern that matches the empty text panics. `split(sep)` gives the
   parts in order, empty ones kept, `splitN(sep, n)` at most `n`, the last the rest,
   `splitOnce(sep)` the parts before and after the first or `null`, `rsplitOnce(sep)` the last, `findAll(p)` the matches,
   `lines()` the lines — split at `\n`, a `\r` before it taken off, no empty line after a last
   `\n` —, each a new string; a separator that matches the empty text panics (S7e2). `trim()`,
   `trimStart()`, `trimEnd()` take off the white space — the property White_Space —, `isBlank()`
   holds for nothing but it, `isAscii()` where every character is below U+0080; `repeat(n)` is
   `s * n`; `equalsIgnoreCase(o)` and `compareIgnoreCase(o)` compare character by character, each by
   its simple lowercase mapping (Lyric 5.0; SC0e); `toUpper()` and `toLower()` map each character simply, one for one,
   no locale; `padStart(width, fill = ' ')` and `padEnd(…)` count characters; `s * n` is the text
   `n` times, `n * s` refused, a negative `n` a panic (`LYS-RT0007`). A character has its
   `category()` (`UnicodeCategory`), `isAlpha()`, `isDigit()`, `isAlphanumeric()`,
   `isWhitespace()`, `isUpper()`, `isLower()`, `isControl()` of any script, `toUpper()`,
   `toLower()`, the ASCII tests, `toDigit(radix)` and `char.fromDigit(n, radix)` — `null` where
   there is no such digit, a radix outside 2–36 a panic. A scalar's or the string's static is
   called through its name, `char.fromDigit(…)`, `string.fromChars(…)`.
9. **Values from text** (Lyric 5 12 §Parsing; S7e2). `interface Parse { static fn parse(s:
   string): Self }`: `bool.parse(s)` takes `true` and `false` exactly, `int.parse(s)` and
   `int.parse(s, radix)` an optional sign, ASCII digits of the base and `_` between two of them,
   `float.parse(s)` a float's form — an optional sign, then `inf`, `nan`, or digits with an
   optional fraction and exponent —, read to the nearest float; `s.parse<T>()` is `T.parse(s)`,
   `T` from where the result goes, `let n: int = s.parse()`. A text that is none throws a
   **`ParseError`** — its `kind` `Empty`, `Invalid` for a character outside the form however many
   digits run before it, `Overflow` for a well-formed number beyond the type's range; `detail` and
   `offset` where the parser says more; `message()` Lyric 5's words. A radix outside 2–36 panics.
10. **Builders of text** (Lyric 5 12 §Strings; S7e3). `class StringBuilder` builds a text a part
   at a time in one buffer that grows, no chain of concatenations: `StringBuilder.new()`,
   `appendStr(s)`, `appendChar(c)`, `append(v)` of any `Display` through its `showTo`, `length()`
   in bytes, `clear()`, `toString()`. `Display` and `Debug` write into one
   ([05](05-interfaces.md) rule 21). The VM holds its text, so its Debug
   form is its type, `<StringBuilder>`, as a task's is ([10](10-concurrency.md) rule 19).
11. **The format language** (Lyric 5 12 §2 rules 1–3; S7e4b). A hole names a format after a
   colon, `{x:>8}`, `{n:#x}`, `{f:.2f}`, `{v:?}`, in Lyric 5's language,
   `[[fill]align][sign][#][0][width][grouping][.precision][type]`, checked where it is written: an
   `int` takes all but a precision and a float's type, a `float` all but `#` and an integer's type,
   a `string` fill, alignment, width and a precision, a `char`, a `bool` and any other value fill,
   alignment and width on its text — a `Display`'s `show()`, else its Debug form —, `?` the same on
   its Debug form; a spec that is no format or holds a part the type does not take is refused
   (`LYS-SEM0164`). The text is Lyric 5's own formatting, its defaults and its rounding — half away
   from zero on the value's exact binary digits. A type with formats of its own conforms to
   `interface Format { fn format(spec: string, out: StringBuilder) }` and reads the spec as written,
   unchecked, `?` staying its Debug form; the scalars and the string conform, and a spec they read
   at run time is checked as the compiler checks one, its fault a panic (`LYS-RT0008`).
12. **Templates read at run time** (Lyric 5 12 §2 rule 5; S7e4c). `std.fmt.format(template: string,
   args: Display...): string` reads its template when it runs, in the language of rule 11: `{}`
   takes the next value and `{i}` the i-th from 0 — the two mix, `{}` counting only itself —, either
   with `:spec`, `?` for the value's Debug text; `{{` and `}}` write a brace, and a value no hole
   names is left out. A value is passed as a `Display`; one that reads specs itself, a `Format` —
   the scalars too —, takes its spec, any other has its text padded. What the compiler refuses in
   an f-string panics here (`LYS-RT0008`), in Lyric 5's words: a brace left open or closed without
   being opened, a value named that is not given, a spec that is no format or holds a part the
   value's type does not take. Every value has a Debug text, so `?` never panics for want of one.
13. **The number tower** (Lyric 5 12 §Numbers; S7f1b). The prelude declares `Num` — `Equatable`,
   `Ordered`, `Add` … `Rem` each `<Out = Self>` ([05](05-interfaces.md) rule 22), `Display`,
   `Debug`, `Parse`, `Default`; `static let zero, one: Self`, `isZero()` —, `Signed` (`Num`,
   `Neg<Out = Self>`), `Integer` (`Num`, `TotalOrder`, `Hashable`, the bit operators; `min`,
   `max`, `bitWidth`, `isSigned`) and `Float` (`Signed`; `epsilon`, `infinity`, `nan`, `min`,
   `max`, `leastPositive`, `fromBits(b)`). `int` is a `Num`, a `Signed` and the `Integer`, `float`
   a `Num`, a `Signed` and the `Float`. A constant stands at the scalar's name, `int.max`,
   `float.epsilon` (`LYS-SEM0012` for one it has not). What else an integer does is a free function
   of `std.math` over `Integer`, as in Lyric 5.0: `checkedAdd(a, b)` … `checkedRem` give `null` where the result does not fit — a zero divisor, `min / -1`; a remainder by `-1` is `0` —,
   `saturatingAdd(a, b)`, `…Sub`, `…Mul` hold at `min` or `max` by the sign the result would have,
   `wrappingAdd(a, b)` … `wrappingRem` reduce as `+%`, `-%`, `*%` do, `min / -1` wrapping to `min`;
   `leadingZeros(x)`, `trailingZeros(x)`, `popCount(x)` count bits at the width, `bitWidth` for zero, and
   `rotateLeft(x, n)`, `rotateRight(x, n)` rotate modulo it, a negative `n` the other way. A float's
   `isNan()`, `isInfinite()`, `isFinite()` tell the value, `toBits()` gives its 64 bits.
   The member names these had, and `toBytes`, `matches`, `position` and `clamp`, are gone: a use is
   `LYS-SEM0012` with the name it has now as its help. So is a function of `std.math` called as a
   number's method, `5.abs()`, `2.0.sqrt()`, `5.min(3)`: the help names it, `it is 'abs(x)' of
   std.math`, where the number may be given to it.
14. **What one computes with numbers** (Lyric 5 12 §`std.math`; S7f2). `std.math` holds free
   functions, generic over the tower, and the constants `pi`, `e` and `tau`, typed `float`. Over
   `Float`: `floor(x)`, `ceil(x)`, `round(x, digits: int = 0)` — a half away from zero, with
   `digits` the number `f"{x:.2f}"` shows, a negative one rounding to tens and hundreds —, `trunc(x)`; `sqrt(x)`,
   `cbrt(x)`, `exp(x)`, `ln(x)`, `log2(x)`, `log10(x)`; `sin`, `cos`, `tan`, `asin`, `acos`,
   `atan`, `sinh`, `cosh`, `tanh`, in radians; `atan2(y, x)`, the angle of the point (x, y), -π to
   π; `hypot(x, y)`. `pow(x, e)` is over `interface Pow { type Exponent; fn pow(e: Self.Exponent): Self }`,
   which `std.math` gives to `int` and `float`, `x.pow(e)` being the same call; an `int`'s multiplies by
   squaring, an overflow panicking as `*` does. They are Lyric 5's own functions: a script computes the bits a
   compiled program does, on every platform. `lerp(a, b, t)` is `a` at `t = 0` and `b` at `t = 1`
   exactly. Over `Signed`: `abs(x)`, `0.0` for `-0.0`, and `signum(x)`, `-1`, `0` or `1` in the
   type, a float's NaN staying NaN. Over `Ordered`: `min(a, b)` and `max(a, b)`, `a` where the two
   are equal or unordered, and `clamp(x, lo, hi)`: `lo` below it, `hi` above it, the value itself between,
   a value unordered with the bounds as it is; `lo` above `hi` panics (`LYS-RT0008`). Over `Integer`: `gcd(a, b)` and `lcm(a, b)`, never negative, `gcd(0, 0)`
   is `0`; a result beyond the type overflows and panics (`LYS-RT0002`), as `abs(int.min)` does.
   Of a `float[]`, which stays as it is (SCk2a; Lyric 5 has none):
   `median(xs)`, `geomean(xs)` and `percentile(xs, p)`, `p` from 0 to 100 and the value interpolated
   between the two nearest ranks, another `p` a panic (`LYS-RT0008`); each `null` for no values, the order
   `totalCompare`'s. A program's own `Float` reaches what is written over the tower — `lerp`, `abs`, `signum`,
   `min`, `max` —; an elementary function computes in `float`, and such a value at one is
   `LYS-SEM0028`.
15. **Conversions** (Lyric 5 12 §Conversions; S7f3). The prelude declares `interface From<T> { static
   fn from(v: T): Self }`, a conversion into a type, which the type writes, `Cm.from(m)`, and
   `interface Into<T> { fn into(): T }`, which follows from it through `extend<T, U :: [From<T>]> T ::
   [Into<U>]` ([05 rule 23](05-interfaces.md)): `let c: Cm = m.into()`, the type the position expects
   choosing the target. A constraint `T :: [Into<X>]` holds for every type `X` is a `From` of, and a
   value of `Into<X>` is made from such a type. No type is a `From` of itself unless it writes that,
   and `?Cm` is another target than `Cm`. `as` converts numbers only.
16. **`BigInt`** (S7f4; Lyric 5 has none, [02 T1](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)). `std.math` holds `struct BigInt`, a
   whole number of any size up to 2^31 bits. It is a `Signed`, `TotalOrder`, `Hashable`, `Clone`,
   `Default`, `From<int>`, `FromIntLiteral`, `Shl`, `Shr` and, with an `int` exponent, `Pow` (SC0e), not an `Integer`, which is a fixed width.
   `BigInt.zero` and `BigInt.one`; `+`, `-`, `*`, `/`, `%`, unary `-`, of two `BigInt`s: `/` truncates
   and `%` takes the dividend's sign, as an `int`'s do, and a zero divisor panics (`LYS-RT0001`).
   `x << n` and `x >> n` take an `int`, `>>` rounding toward negative infinity; a negative count, and a
   result past 2^31 bits from a shift or a product, panic (`LYS-RT0002`). `BigInt.parse(s)` and
   `BigInt.parse(s, radix)` read what `int.parse` reads and throw its `ParseError`, `Empty` or
   `Invalid`, never `Overflow`. `x.toString()`, `x.toString(radix)`, lowercase; a radix outside 2 to 36
   panics. `x.toInt()` is the `int` where it fits, else `null`; `x.toFloat()` the nearest float, a tie
   to the even one, past the range an infinity. `x.pow(e)`, a negative exponent panicking; `x.gcd(y)`,
   never negative; `x.divRem(y)`; `x.bitLength()`, the bits of the magnitude, `0` for zero. A literal in
   a place of the type is an `int`'s, so a longer one is `LYS-PAR0007` and comes from `parse`; an
   operand is no place with a target type ([03 Lit](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md)), so `x + 1` is `LYS-SEM0003`.

   **What it costs** ([01 S5c](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A native knows its cost from its operands and takes it
   from the budget **before** it works; where the budget does not cover it, the instance is suspended
   at that call and nothing is computed. With `n` and `m` the operands' words of 32 bits, one unit
   being what a backward jump or a call costs: `+`, `-`, a comparison, `-x`, a hash, `>>`: `1 + max(n,
   m) / 8`; `<<` by `c`: `1 + (c / 32 + n + 1) / 8`; `*`: `1 + n * m / 8`; `/`, `%`: `1 + (n - m + 1) *
   m / 8`, `1 + m / 8` where `n` is below `m`; `toString`: `1 + n * n / 4`; `parse` of `b` bytes, with
   `w = b / 8 + 1`: `1 + w * w / 4`. `toInt`, `toFloat`, `bitLength` cost nothing of their own.
17. **`Bytes`** (S7f5; [02 T1](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md), [09 Y7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)). `class Bytes` is binary data, what `uint8[]` is in Lyric 5: a list
   of bytes that grows and changes in place, named without an import. An element is an **`int` from 0
   to 255**: `b[i]` reads one, `b[i] = v` sets one, and a value outside that range, set, pushed, filled
   or given in a list, panics (`LYS-RT0002`). An index outside panics (`LYS-RT0003`). `^n` counts from
   the end, as on a list. `b[a..e]`, in a range's every form, is a **new `Bytes`** (03 S). `b"…"`
   ([§1 D3](01-lexical.md)) makes a new one each time it is evaluated. It is an `IndexSet<int>`,
   `Iterable`, `Contains<int>`, `Add`, `TotalOrder`, `Hashable`, `Clone`, `Default`, `Display` and
   `FromArrayLiteral<int>`. It compares by its elements, then its length, and prints as the list of its
   numbers, `[65, 0]`. `Bytes.new()`, `Bytes.withCapacity(n)`, `Bytes.zeroed(n)`, `Bytes.of(xs)`,
   `Bytes.from(it)`; `length`, `isEmpty`, `get`, `first`, `last`, `push`, `pop`, `pushAll`, `clear`,
   `truncate`, `fill`, `reverse`, `reversed`, `find`, `contains`, `startsWith`, `endsWith`, `iter`,
   `toList`, of a list's meaning, `find(x)` being a list's `indexOf(x)`. What else a list can do goes through `toList()` and `Bytes.of`. What
   the field of a `Bytes` or a `BigInt` holds is the VM's object: a script can read it and give it back,
   but asking it for anything, its Debug form too, panics (`LYS-RT0007`).

   `s.bytes()` gives a string's bytes as a new `Bytes`. `string.fromUtf8(b)` gives the text the bytes
   are and throws a **`Utf8Error`** with its `offset`, the first byte that is not well-formed, an
   `Error` as Lyric 5's is. `string.fromUtf8Lossy(b)` replaces each maximal part that is not
   well-formed by U+FFFD.

   **What it costs.** A native of `Bytes` that walks `n` bytes costs `1 + n / 32` and takes it before
   it works, as rule 16 says: `Bytes.zeroed`, `s.bytes()`, `Bytes.of`, `toList`, a slice of `n` bytes,
   `pushAll` of `n` bytes, a comparison over the shorter's `n`, a hash, `fill`, a byte string's making.
   `fromUtf8` is two such natives, the check and the text; `fromUtf8Lossy` one. `length`, an index, a
   set and a push cost nothing of their own. The rest is written in Script and costs what its loops
   and calls cost.
18. **Random numbers** (Lyric 5 12 §Random numbers; S7f6). `std.random` holds `class Random`, Lyric 5's
    ChaCha8 under it: `Random.seeded(seed)` gives **the stream Lyric 5's generator gives** that seed,
    an `int` being read as its 64 bits, and it asks for no right, a seeded stream being determinism's
    own ([01 S8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). `nextInt()`, the draw, `nextUint64` having no type here; `nextInRange(r)`,
    `nextFloat()`, `nextBool()`, `nextBytes(into)` into a `Bytes`, `nextNormal(mean = 0.0, stdDev =
    1.0)`, `shuffle(s)`, `choice(s)`, `sample(s, k)`, of a list, taking the draws Lyric 5's do. An empty
    range, and a `k` outside the list, panic (`LYS-RT0008`).

    What draws from the system is the module **`std.random.system`**, of the right `clock`
    ([17 rule 1](17-host.md)): `fresh()`, Lyric 5's `Random.fresh()`, and the free forms `nextInRange`,
    `nextFloat`, `shuffle` over the program's one generator, keyed when the module is loaded. A program
    without that import, and without the other rights, repeats itself. A draw costs what a call costs.
19. **Input and output over bytes** (Lyric 5 12 §Input and output; S7g1). **`IoError`** is the one error
    input and output throw: `kind: IoErrorKind`, `path: ?string`, `detail: string`, `inner: ?Error`, its
    `message()` the kind in words, then the path and the detail where there are any: `not found: data.txt
    (opened to read)`. `IoErrorKind` names `NotFound`, `PermissionDenied`, `AlreadyExists`, `IsDirectory`,
    `NotDirectory`, `InvalidInput`, `InvalidData`, `UnexpectedEof`, `TimedOut`, `ConnectionRefused`,
    `ConnectionReset`, `AddrInUse`, `BrokenPipe`, `Closed`, `Unsupported`, and `Other { code }`, a system's
    code no kind names. The two are **the prelude's**, since `readLine()` throws them, and `import std.io {
    IoError }` names what every module sees; `std.io` itself holds the rest, of no right. A later release may
    name another kind: `IoErrorKind` is `@NonExhaustive` (rule 55).

    **`Reader`** has `read(into: Bytes): int`: it fills `into` from the front and answers how many bytes it
    put there, **0 only at the end**, and at once for empty bytes; fewer than `into` holds is no end.
    **`Writer`** has `write(from: Bytes): int`: it takes from the front and may take fewer; `flush()` hands on
    what it holds back, the default does nothing. **`Seek`** has `seek(to: SeekFrom): int`, `SeekFrom.Start(n)`,
    `.End(n)` or `.Current(n)`, and answers the position from the start. `read`, `write` and `flush` throw
    `[IoError, Cancelled]`, `seek` `IoError`; an implementation throws what it may less (§6 rule 6). Bytes have
    no view: what Lyric 5 hands as a slice, a Script reader takes whole, and from a place inside bytes
    through a slice, a copy, or `b.copyInto(into, at, from, to)`, which copies `from..to` to `at` in `into`,
    does not grow it, may have one bytes on both sides, and charges as a slice does (rule 17). A range
    outside either panics (`LYS-RT0003`).

    What every reader can do: `readExact(into)` fills it whole or throws `UnexpectedEof`, the bytes that came in
    the detail; `readToEnd()` is everything in new `Bytes`; `readToString()` the same as UTF-8, bytes that are
    no UTF-8 throwing `InvalidData`, the `Utf8Error` as the cause. What every writer can do: `writeAll(from)`
    until all of it is taken, a writer that takes no byte of bytes that have some throwing `Other { code = 0 }`
    rather than being asked forever; `writeString(s)`, the text's UTF-8. **`copy(r, w): int`** copies all `r`
    holds into `w` and answers how many.

    **`ByteReader.new(b)`** reads `b`, not copied, and seeks: a position past the end reads nothing, one before
    the start panics; `position()`. **`ByteBuffer.new()`** appends what is written and reads from the front
    what was not yet read, with `length()` and `toBytes()` of what it holds. **`BufReader.new(r)`** reads `r`
    8 KiB at a time; a read at least as large, while the buffer is empty, goes to `r` directly.
    **`BufWriter.new(w)`** holds back what it is handed until its buffer is full, a `flush()` or a `close()`; a
    write at least as large goes to `w` directly, after what is held. A flush that throws keeps what `w` did
    not take. `close()` flushes and leaves `w` open.

    **`TextReader.new(r, skipBom: false)`** reads UTF-8 through a buffer of its own. `readLine()` is the next
    line without its end, a `\n` or a `\r\n`, a `\r` alone being text, or `null` at the end; a last line without an
    end is a line, the end of the last line starts none. `lines()` iterates the same, `chars()` the
    codepoints, `readToEnd()` is the rest. A codepoint split between two reads waits for its rest. Bytes that
    are no UTF-8 throw `InvalidData`, a `Utf8Error` as the cause whose offset counts from the reader's start;
    a line that throws is consumed. A byte order mark is text unless `skipBom` drops it from the front.
    **`TextWriter.new(w)`**: `write(s)`, `writeLine(s)` that and a `\n` on every system; it holds nothing back.
20. **The console** (Lyric 5 12 §The console; S7g2): the program's standard input, output and error, of no
    right. `print`, `println`, `eprintln` and `readLine` are the prelude's, and `import std.io { … }` names what
    every module sees; **`eprint`**, **`flush`**, **`stdin`**, **`stdout`** and **`stderr`** are `std.io`'s.
    `eprint(v)` and `eprintln(v)` write `v`'s text on the standard error as `print` and `println` on the output.

    Each stream is buffered as Lyric 5's: the output a line at a time where it is a terminal, a block at a time
    otherwise, the error always a line at a time. **`flush()`** writes what both hold, the output's first, and
    drops a failure. What they hold is written at every end of the program: its end, a panic's report, an error
    that leaves it, the output before the report. Output through one pipe shows the modes: the error's lines
    come as they are written, the output's block at the end or at a flush.

    **`readLine()`** is the next line of the standard input without its end, a `\n` or a `\r\n`, `null` at the end
    of the input. It throws `IoError` where the read fails, or `InvalidData` for bytes that are no UTF-8, the
    offset in its detail, no cause; the line is consumed. **`stdin()`** is a `Reader` over the one buffer of the
    input, with `readLine()`, `lines()`, an iterator of the same, and `read(into)`, which takes what a line's
    read left first; 0 at the end, and at once for empty bytes. All three wait (§10 rule 18), so a cancel ends
    them: they throw `[IoError, Cancelled]`, where Lyric 5's console is not cancelled. `read` is charged by the
    bytes of `into`, as a native of `Bytes` is.

    **`stdout()`** and **`stderr()`** are `Writer`s over the buffers `print` and `eprint` write into, so what the two
    write keeps its order. `write` takes all it is handed, `flush()` throws what the system says, a pipe nobody
    reads being `BrokenPipe`; the console is not `Closeable`. `write` is charged by its bytes. A write to the
    console does not wait: a full pipe holds up the instance, for `print` and for these alike. A standard output
    nobody reads ends a printing program as Lyric 5's does, the error's lines written first; a `Writer` of
    `stdout()` throws instead.
21. **Paths** (Lyric 5 12 §Paths; S7g3): `std.path`, of no right: a path is a string, there is no `Path` type, and
    these take one apart and put one together lexically, as Go's `path/filepath` does; none asks the file system.
    **`separator`** is `\` on Windows and `/` elsewhere. On Windows both separate, a path may start with a volume, a
    drive `C:` or a share `\\server\share`, two names compare without regard to the case of ASCII letters, and what
    these build they build with `\`.

    **`normalize(p)`** is Go's `Clean`: separators run together, `.` dropped, a `..` takes the element before it, is
    dropped above the root and kept in a relative path, no separator at the end but the root's, and `.` for nothing.
    **`join(parts...)`** joins the parts that are not empty by the separator and normalizes, empty for no such part;
    on Windows a drive alone joins without one, `C:a`. **`fileName(p)`** is the last element, `.` for nothing, the
    separator for one of separators alone; **`parent(p)`** the rest, normalized; **`extension(p)`** the last element's
    extension with its dot, from its last dot, of `.bashrc` all of it; **`stem(p)`** the last element without it;
    **`withExtension(p, ext)`** the path with another, a dot added to `ext` where it has none, dropped for an empty one.

    **`isAbsolute(p)`**: it starts with the root, on Windows a drive with the root, or a share. **`relative(base,
    target): ?string`** is the path that names `target` from `base`, `.` for the same place, `null` where none exists:
    one rooted and the other not, two volumes, a base that climbs above where the target is. **`components(p)`** lists
    the root with its volume, then the elements, without the empty ones and `.`, keeping `..`; nothing is normalized.
22. **Files** (Lyric 5 12 §Files; S7g4): `std.fs`, of the right `file`. **`File.open(path)`** opens to read,
    **`File.create(path)`** to write, made where it is not there, cut to nothing where it is,
    **`File.openWith(path, options)`** as an **`OpenOptions`** says: `read`, `write`, `append` (writes at the end),
    `create`, `truncate`. Options that read and write nothing, cut without writing from the start, or create without
    writing are `InvalidInput`, before the system is asked.

    A file is a `Reader`, a `Writer` and a `Seek` at its position, and `Closeable`. `read` and `write` may take part of
    the `Bytes`, as rule 19 allows. What a file cannot do is an `IoError` with its path and what was done, `opened to
    read`, `opened to write`, `read`, `written`, `sought`, `closed`: `not found: data.txt (opened to read)`; other
    failures are `Other { code }`, the system's number. Whether a directory opens as a file and fails at the read, or
    fails to open, is the system's. After `close()` every call throws `Closed`, a second `close()` does nothing; a `File`
    built by a script holds no file and panics (`LYS-RT0007`).

    A file's call waits as rule 20 says, charged before it starts, by the path's bytes, by the bytes of what it reads
    or writes, or as one; the other tasks go on. It ends in a bounded time and no cancel ends it: in a cancelled task
    it runs to its end, and the next wait throws `Cancelled`. So a `File` declares `IoError` alone; its `readToEnd`,
    `readToString`, `writeAll` and `writeString` are its own for that, as are the conveniences.

    **`fs.readText(path)`** is the file's UTF-8, bytes that are none `InvalidData` with the path and the decoder's error
    as the cause, a byte order mark text; **`fs.readBytes(path)`**, **`fs.writeText(path, text)`** and
    **`fs.writeBytes(path, bytes)`** make or cut the file as `File.create` does, **`fs.appendText(path, text)`** writes at
    its end and makes it where it is not there. Each closes its file on every way out; what the close throws counts
    where nothing went wrong before. **`fs.lines(path)`** gives the lines as `TextReader.readLine` gives them, through a
    **`FileLinesIter`** that is `Closeable`: it closes the file at its end and at its first error, a loop that leaves it
    early closes it, and so does `close()`. After its end or an error it gives no more; after `close()` a call throws
    `Closed`, and what it had read ahead is not given.
23. **Directories** (Lyric 5 12 §Directories; S7g5): `std.fs` further, of the same right; each call of the
    system's as a file's (rule 22): the other tasks go on, a cancel does not end it, and it declares
    `IoError` alone. **`fs.metadata(path)`** says what a path names, through links: `size`, `isFile` and
    `isDir` — neither for what is neither —, `readonly`, and `isSymlink`, whether the path itself is a link; a
    link that leads nowhere is not found. `modified` comes with `std.time`. **`fs.exists(path)`** is
    whether `metadata` answers. **`fs.createDir`**, **`fs.remove`**, **`fs.removeDir`** and
    **`fs.rename(from, to)`** say what they cannot do with the path and `made`, `removed`, `renamed to <to>`;
    a directory that is not empty is `Other` with the system's code. **`fs.readDir(path)`** gives
    `DirEntry`s, `name`, `path` — the directory's joined with the name —, `isFile`, `isDir`, `isSymlink` of the
    entry itself, and `metadata()` that follows it; its iterator lets the directory go at its end, at an
    error, at a `for` that leaves early and at `close()`, after which it throws `Closed`. **`fs.canonicalize`**
    is the path as the system names it, and must be there; **`fs.absolute`** asks nothing more of the file
    system than the working directory. **`fs.createDirAll`** makes every directory above that is not there;
    something else there is `NotDirectory`. **`fs.removeAll`** removes all that is in it: a link is removed,
    never followed into, nothing there is nothing to do, and it removes what it can and throws the first
    error. **`fs.copy(from, to)`** answers the bytes copied; from a directory `IsDirectory`, onto the same file by
    `canonicalize` `InvalidInput`, before anything is written. **`fs.walk(path)`** gives what is under the path:
    depth first, a directory before what is in it, each directory's entries in the byte order of their names,
    links not followed, nothing held open; an error ends it. **`fs.tempDir(prefix = "")`**, the name beginning with
    `prefix` (a path separator in it `InvalidInput`), and **`fs.tempFile()`** make
    a new place under the system's directory for temporary files and answer its path; neither is removed
    by itself. These calls take from the budget as a file's do, by the bytes of their paths, before they
    start; what is put together here takes for each call it makes. A `ReadDirIter` a script built itself
    panics with `LYS-RT0007`.
24. **`fs.glob(pattern)`** ([12 Um](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md); S7g6)
    answers the paths a pattern names as a `string[]`, each once, in the byte order of their text; Lyric 5 has
    no such function. Each part between separators is matched against the names of a directory: `*` any run of
    characters, `?` one, `[abc]`, `[a-z]`, `[!abc]` one of those or none of them, anything else itself, case
    counted on every system. `**` as a whole part is any number of directories, or as the last part all that
    is under them, not the place itself. A trailing separator asks for directories alone, a link to one among them. A name that begins
    with `.` is matched only by a part that begins with `.`, and `**` does not go into it. `**` does not
    follow a link; the other parts do. A part without any of these is a name: what it names is asked of the
    system, through links, not looked for in the directory; `.` is dropped and `..` joined as `path.join` does,
    by the text. What is not there, and a file where a directory
    would be, is no match; any other failure is its `IoError`. A `[` that is not closed and a `**` beside
    anything else in its part are `InvalidInput`.
25. **`args` and `exit`** (02 K1a; S7h1), in the prelude, of no right. `args` is a `string[]`: what follows the
    script's file on the command line ([14](14-cli.md) rule 4), without the script's name; a host gives an
    instance its own. **`exit(code): never`** ends the run from any task or coroutine with that code: what
    the console holds is written, and no `defer`, no `using` and no other task runs; a native that some
    task waits for is not waited for. An instance's host sees it as an outcome.
26. **`std.os`** (Lyric 5 12 §The system; S7h2), of the right `os`: **`os.args()`** is the script's name as the
    command line gave it, then `args`, a new list each call. **`os.env(name)`**, `null` where it is not set;
    **`os.envs()`**, a snapshot as a list of `(name, value)` pairs in the byte order of the names — Lyric 5 answers a
    `Map` in an order it leaves open; a map here would cost every program that imports `std.os` the collections
    at its start —;
    **`os.setEnv(name, value)`** for the process and those it starts: a name that is empty or holds `=` or a NUL,
    or a value that holds a NUL, panics. **`os.cwd()`**, absolute, and **`os.setCwd(path)`** say what they
    cannot do as an `IoError` with the path. **`os.exit`** is the prelude's. **`os.platform()`** (`Linux`,
    `MacOS`, `Windows`, `Other`) and **`os.arch()`** (`X86_64`, `Aarch64`, `Other`) have the target triples' words for
    text. **`os.homeDir()`** is `HOME`, on Windows `USERPROFILE`, or `null` where it is not set or empty;
    **`os.tempDir()`**, absolute; **`os.hostname()`**, **`os.cpuCount()`**, one at least, **`os.pid()`**. A
    text the system holds that is no UTF-8 is taken with U+FFFD for its bad bytes. `cwd`, `setCwd` and
    `hostname` are calls of the system as a file's (rule 22); `envs` and `setEnv` take from the budget by their
    bytes. **`os.Signal`** names a signal abstractly as Lyric 5's does (`Interrupt`, `Terminate`, `Hangup`, `Quit`,
    `User1`, `User2`, `WindowChange`, `Other(n)`).
27. **`std.process`** (Lyric 5 12 §Processes; S7h3), of the right `process`: **`Command { program, args, cwd, env,
    stdin, stdout, stderr }`**, the streams `Stdio.Inherit` by default, `Piped` or `Null`. **`spawn()`** starts the
    child as a **`Child`**: a program not there is `NotFound`, one that may not run `PermissionDenied`, the program
    as the path; a variable's name that is empty or holds `=`, or a NUL in the program, an argument, a variable or
    the directory, is `InvalidInput` — Lyric 5 does not look at the directory. Its piped streams are
    `stdin: ?PipeWriter`, `stdout` and `stderr: ?PipeReader`, a `Writer` and `Reader`s that are `Closeable`; a
    second close does nothing, a call after the close is `Closed`. What the console holds is written before the
    child starts, so that a child that inherits a stream writes after it. **`wait()`** closes a piped input, then
    waits for the end: an **`ExitStatus`** with `success()`, `code(): ?int` and `signal(): ?Signal`, its text
    `exit code 3` or `signal 9`. **`kill()`** ends the child, SIGKILL on POSIX, on Windows with code 1;
    **`signal(s)`** sends it `s`, `Unsupported` on Windows; neither touches a child that has ended.
    **`output()`** starts it with no input and the other two piped, takes both to their ends at once and waits: an
    **`Output { status, stdout, stderr }`**, the two as `Bytes`, `text()` the first as a
    string, `string.fromUtf8Lossy`, nothing trimmed; **`status()`** starts it with the parent's
    streams and waits. Each call runs on a task of the host as a file's (rule 22), but a wait and a pipe's read or
    write end at a cancel, as Lyric 5's do: a read a cancel ended may still take what comes next, which is then
    lost; a reader goes on reading from such a pipe at that risk.
28. **`os.signals(s…)`** (Lyric 5 10 §12; S7h4), of the right `os`, gives a **`Channel<Signal>`** the given
    signals come in on instead of doing what the system does with them. Each comes to every channel that asked
    for it; two that come before the first was received may arrive as one, and one that finds the channel's
    sixteen places taken is lost for that channel. **Closing** the channel ends its subscription at once: a
    signal no channel asks for any more is the system's again. The run's end ends every subscription it left
    open; while one is open, a run whose tasks all wait waits for a signal. A signal comes in while the
    script's tasks wait or switch: a task that computes on without either holds it back. `KILL`, `STOP` and the
    faults never come, and on Windows only `Interrupt` and `Terminate` do.
29. **`std.time`** (Lyric 5 12 §Time rules 1–4; S7h5), of the right `os`. **`Duration`** is the prelude's
    (P17), so that a script waits without an import; `std.time` gives it the rest of Lyric 5's: `+` and `-`
    with a `Duration`, `*` and `/` with an `int`, an overflow panicking (`LYS-RT0002`) and a division by zero
    too, `asSecsFloat()`, the order, the hash, zero as its default, **Go's text** and **`Duration.parse`** of
    Go's form, all as Lyric 5 says. They are there where a module of the program imports `std.time`.
    **`Instant`**, a moment on the wall clock in nanoseconds since 1970 — `now()`, `epochSecs()`,
    `epochMillis()` rounded down, `ofEpochMillis(n)` its inverse, a moment it cannot hold an overflow
    (`LYS-RT0002`; SC0e), `+` a `Duration`, `since`, the order —, lives in `std.time.instant`, which
    `std.time` hands on: `std.fs` names it alone for **`Metadata.modified`**, the moment a path was last
    written, so that a program reading a file's metadata does not pay for the calendar. **`Monotonic`**
    reads the run's own clock, the one its timers keep: `now()`, `elapsed()`.
30. **The calendar** (Lyric 5 12 §Time rules 5–8; S7h5b), in `std.time`. **`Date`**, **`Time`**,
    **`Weekday`**, **`TimeError`** with its **`TimeErrorKind`**, **`Zone`** and **`DateTime`** are Lyric 5's:
    the proleptic Gregorian calendar over every year an `int` holds, `Date.of` and `Time.of` throwing
    `TimeError` for what is no date or no time of day (no second 60), `isLeapYear()`, `dayOfWeek()`,
    `plusDays(n)`; dates and times compare, order and hash by their fields; their texts ISO 8601's and
    RFC 3339's, read back by `parse`. A zone is `Zone.utc` or `Zone.fixed(offset)`, whole minutes under a
    day, its name the offset's text; `name()`, `offset()`; two equal by name and offset. A `DateTime` is a
    date and a time at a zone's offset: `DateTime.of(date, time, zone)`, `date()`, `time()`, `offset()`,
    `toInstant()`; two equal by date, time and offset. **RFC 3339** is the text of a `DateTime` and of an
    `Instant` — in UTC —, parsed as strictly as Lyric 5 parses it. `std.time` gives `Instant` its text,
    `Instant.parse` and `instant.toDateTime(zone)` by `extend`: they are there where a module of the program
    imports `std.time`. A date-time outside the years an `Instant` reaches panics with an overflow
    (`LYS-RT0002`) on the way to one; its patterns are rule 32.
31. **The zones of rules** (Lyric 5 12 §Time, the zones, rules 1–2; S7h6a), in `std.time`. A zone is UTC, a
    fixed offset, or a zone of rules: **`Zone.load(name)`** from the system's database (`TZDIR` or
    `/usr/share/zoneinfo`), **`Zone.fromTzif(name, bytes)`** of a `Bytes`, **`Zone.fromPosix(name, tz)`**,
    **`Zone.local()`**, each reading what Lyric 5 reads and throwing the `TimeError` it throws — `NoZoneData`
    where the system has no database, `NoSuchZone` for a name it lacks or that is none. The host reads the
    data and keeps the rules, Lyric 5's own; Script asks them for the offset at a moment and resolves local
    times itself. `isFixed()`, `offsetAt(instant)`, **`infoAt(instant)`** — a **`ZoneInfo { offset, isDst,
    abbreviation }`** —, `offset()` of a zone of rules its offset now; two zones equal by name, offset and
    kind. `instant.toDateTime(zone)` takes the offset in force at the moment; `DateTime.of(date, time, zone)`
    resolves a local time as Lyric 5 does — once, that moment; twice, the earlier; in a gap, forward by it.
    A `DateTime` keeps its zone: `zone()`, `zoneInfo()`, `withZone(zone)`, `plusDays(n)` at the offset then
    in force. A zone of rules answers for the moments an `Instant` reaches: a local time in one beyond them,
    or within a day of their ends, panics with an overflow (`LYS-RT0002`), where Lyric 5, whose rules count
    seconds, reads on. Loading a zone takes `std.time`'s right, `os`.
32. **The patterns** (Lyric 5 12 §Time, the zones, rule 3; S7h6b), in `std.time`, in Script. **`dateTime.
    format(pattern)`** writes the fields of UTS #35 as Lyric 5 writes them, English names, `'…'` as it is, `''`
    a quote; a letter the pattern does not know or a quote not closed is the `TimeError` Lyric 5 throws, its
    message Lyric 5's. **`DateTime.parseWith(pattern, text, zone = Zone.utc)`** reads them back as Lyric 5
    does — the digits a number finds (a padded field at least its width), names without case, a fraction cut
    to nine digits, `yy` as 1970–2069, 1970-01-01 00:00:00 for what the pattern does not name, a fixed zone
    for an offset field, `zone` resolving the local time without one —; what does not fit is `ParseError {
    kind = .Invalid }`, a date or time that does not exist with `Date.of`'s or `Time.of`'s message as its
    detail. Where Lyric 5 does not read back what it writes (lyric#690), Script does: `ZZZZ` reads `GMT` and
    an offset after it or none, `ZZZZZ` reads `Z`, and a year other than `yy` its sign, `-` or `+`.
33. **The assertions** (Lyric 5's `std.test`; S7i1), in **`std.test`**, a module of no right, in Script.
    `assertEq`, `assertNotEq`, `assertTrue`, `assertFalse`, `assertNull`, `assertNotNull` (giving the value),
    `assertClose` (NaN close to nothing), `assertLess`, `assertGreater`, `assertContains` (over `Contains<T>`),
    `assertEmpty` (over `Iterable`), `assertThrows<E>(f)` (giving the error of type `E`; another goes on out of
    it) and `fail(message): never`, each with a last `message = ""`. One that does not hold panics
    (`LYS-RT0008`) with Lyric 5's message: `got 2, expected 3`, the values as `Debug` writes them, then `: ` and
    the message; two values too long to compare by eye get their first difference below it, as Lyric 5 names it.
    Lyric 5 writes the expression of the call before the value (`xs.length() = 2`, through `@callerExpr`);
    Script has no such attribute, and writes `got` and the value, as Lyric 5 does where no
    call's text reaches it. `assertPanics(f)` (SC0e) runs `f` in a task of its own, whose panic ends the task
    and not the run, and gives the `PanicInfo` it left; it fails where `f` returns or throws. `Test` marks a
    test ([§11](11-metaprogramming.md) rule 24). `subtest(name, body: fn())` (S11) runs a part of a test in a task
    of its own, told as `test/name` ([§14](14-cli.md) rule 10): a panic or an error that leaves `body` fails the
    part, the test goes on and fails at its end. Outside `lyric-script test` it calls `body`.
34. **Comma-separated values** (RFC 4180; S7i2), in **`std.csv`**, a module of no right, in Script; Lyric 5 has
    none in its standard library. **`parse(text, options = CsvOptions { }): string[][]`** gives the records of
    `text`, each a list of its fields. A record ends at CRLF or LF, the last one's break is free, an empty line is
    no record, and a byte order mark at the start is skipped. A field in `"` holds the separator, line breaks and
    `""` for a quote; elsewhere a lone CR and the spaces around a field are its characters. A quote in a field
    without them, a quote left open, text after a closing quote and a record of another number of fields than the
    first throw **`CsvError { line, column, detail }`**, `"{detail} at {line}:{column}"` (`a quote in an
    unquoted field at 1:3`): from 1, columns in characters, at the quote, the opening quote, the text, a record's
    start. **`format(rows, options = CsvOptions { }): string`** writes a field in quotes where it holds the
    separator, a quote, CR, LF or a byte order mark, doubles the quotes in it and ends every record with CRLF; a
    record of one empty field is `""`, one of none an empty line. Records of one number of fields, at least one,
    `parse` reads back as `format` got them. **`CsvOptions { separator: char = ',', crlf: bool = true }`**;
    `crlf = false` writes LF. A quote, CR or LF as the separator panics (`LYS-RT0008`).
35. **Log lines** (S7i3), in **`std.log`**, a module of no right, in Script; Lyric 5 has none in its standard
    library. **`Level { Debug, Info, Warn, Error }`**, the least first, shown `DEBUG`, `INFO`, `WARN`, `ERROR`.
    **`debug(message)`**, **`info`**, **`warn`** and **`error`** write the line `LEVEL message` (`INFO server
    started`) where its level is at least the threshold: `Info` at the start, set with **`setLevel(level)`**,
    asked with **`enabled(level): bool`**. A line goes to stderr, or, after **`setSink(to: fn(string) -> void)`**,
    to `to`, without its line break. A line has no time stamp and no fields: a message carries them.
36. **The command line** (S7i4), in **`std.cli`**, a module of no right, in Script; Lyric 5 has none in its
    standard library. **`Cli.new(name, about = "")`** declares, a part at a time, each giving the `Cli` back:
    **`flag(name, short = null, help = "")`**, **`option(name, short = null, help = "", default = null, kind, choices,
    repeated = false)`**, **`positional(name, help = "", optional = false)`**, **`rest(name, help = "")`** and **`version(text)`**;
    **`command(name, about = "")`** gives the command's own `Cli`, named after both. **`parse(args): Args`** reads
    `args` (rule 25): a flag `--name` or `-s`, flags bundled `-vq`; an option `--name value`, `--name=value`,
    `-s value` or `-svalue`, the last one given counting; arguments in their order, options among them, all of it
    an argument after `--`, and `-` alone one; where commands are declared the first argument names one and its
    `Cli` reads what follows. **`Args`** gives **`flag(name): bool`**, **`option(name): ?string`** (its default
    where it is not given), **`all(name): string[]`**, every value of a `repeated` option in
    the order given, its default or none without one (SCk2a), **`positional(name): ?string`**, **`rest(): string[]`** and **`command(): ?(string,
    Args)`**. `--help` or `-h` writes the help, made from the declarations — the about line, the usage, then the
    arguments, the options with their defaults and the commands, each beside its help in one column — to stdout,
    and `--version`, where a version is set, the version; either ends the run with 0. What does not fit — an
    option not declared, an option without its value, a flag with one, an argument missing or one too many, a
    command missing or not declared — is written to stderr as `error: ` and what it is, then the usage line, and
    ends the run with 2. **`tryParse(args)`** throws instead a **`CliError { kind, detail, usage }`**, `kind`
    **`CliErrorKind { Help, Version, Invalid }`**, `detail` the help, the version or what does not fit. A
    declaration that would read two ways — a name or a short twice, `help`, `version`, `-h`, a required argument
    after an optional one, arguments beside commands — panics (`LYS-RT0008`), as `Args` asked for a name not
    declared, or for a flag that is an option, does.

## Decided (SC, the script character)

Rules of the milestone SC, written before the toolchain has them (decided 2026-12-10); each gets its cases with the slice that builds it, and its diagnostic codes are named there. Rules 37, 38 and 41 are built (SCa, SCb, SCe).

37. **Adapters at the collections** ([15 C6](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). A list `T[]`, a `Range<T>`, a
    `RangeInclusive<T>`, a `Set<T>` and a `Deque<T>` have the adapters of an iterator (rule 9)
    as members of their own, and there each answers a **list**: `map`, `filter`, `flatMap`,
    `mapNotNull`, `take`, `skip`, `takeWhile`, `skipWhile`, `enumerate`, `zip`, `chunks`,
    `windows`, `dedup`. `xs.map(f)` is `xs.iter().map(f).toList()`, element for element and
    error for error. They have the terminators too, with an iterator's answers: `any`, `all`,
    `none`, `count`, `find`, `firstWhere`, `fold`, `reduce`, `sum`, `product`, `min`, `max`,
    `minBy`, `maxBy`, `join`, `groupBy`, `toMap`, `toSet`, `sorted`, `sortedBy` — `sum` and
    `product` of every `Num`, `sorted` of a `TotalOrder`, `min` and `max` of an `Ordered`, as
    on an iterator. A member a list already has keeps its meaning: a list's `dedup()` works in
    place and answers nothing, where a range's, a set's and a deque's answers a list. On an iterator the adapters stay lazy, and a type of
    the program that is an `Iterable` reaches them through `iter()`. A map's `entries()`,
    `keys()` and `values()` are iterators. Lyric 5 has the adapters on iterators alone, and its
    range is its own iterator; in Script `(0..n).map(f)` is a list (STATUS P24).
38. **`sortedByKey` and `words`** ([15 C6](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). `sortedByKey<K :: [TotalOrder]>(key)`, on
    an iterator and on the collections of rule 37, gives a new list in the order of the keys,
    stable; `sortedBy` stays Lyric 5's, with a comparison. `s.words()` iterates the pieces of a
    string between runs of whitespace (`char.isWhitespace()`), never an empty one, each a new
    string; Lyric 5 has neither.
39. **Patterns** ([15 C4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md); Lyric 5's `std.regex`), in **`std.regex`**, a module of no
    right, an adapter over Lyric 5's, matching in linear time. A `Regex` is a `Pattern` (rule
    13): `contains`, `find`, `split`, `replace`, `startsWith` and the others take it.
    `Regex.parse(text)` throws `RegexError` with the place in the pattern. `re.captures(s)`
    gives `?Captures` for the first match: `c[0]` the whole match, `c[i]` and `c["name"]` a
    group's text as `?string`, `null` for a group that took no part; an index past the groups
    panics, an unknown name gives `null`. A literal `re"…"` ([§1](01-lexical.md) D3a rule 2)
    needs no import. Matching charges the budget by the text's length: one and a
    thirty-second of the bytes a call may look at, before it looks; compiling by the pattern's.
    The syntax is RE2's: no backreference and no lookaround, each a `RegexError`, whose
    `offset` counts the pattern's bytes. `matchBefore` is the earliest start of a match that
    ends at the byte, and `^`, `$` and `\b` see the end of the text there. `replace` takes its
    replacement as written, no `$1`. A `Regex` prints as its literal, `re"…"`, its text unescaped. Built (SCd1, SCd2).
40. **`ProcessError`**, in `std.process`: `struct ProcessError :: Error { program: string, code:
    ?int, signal: ?Signal }`, what a command literal throws ([§8](08-expressions.md) rule 7);
    its message names the program and the code or the signal.
41. **JSON of an unknown shape** ([02 K4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)), in **`std.json`**, a module of no
    right. `enum Json { Null, Bool(bool), Int(int), Float(float), String(string), Array(Json[]),
    Object(Map<string, Json>) }` conforms to the literal protocols (03 Lit), so a literal at a
    place of type `Json` builds one. `json.parse(text)` throws `JsonError` with line and
    column; a number without fraction or exponent that fits is an `Int`. `json.format(j,
    indent: int = 0)` writes it, an object's members in their order. `j[key]` and `j[index]`
    give a `Json`, `Null` where there is none or the value is of another kind; the methods
    `j.string()`, `j.int()`, `j.float()`, `j.bool()`, `j.array()`, `j.object()` give `?T`,
    `j.float()` an `Int`'s value too — methods, Script having no computed member (STATUS P52).
    `json.of(v)` builds a `Json` from a value that is `Into<Json>`: an `int`, a `float`, a `string`, a
    `bool`, a `Json`, a `T[]`, a `?T` and a `Map<string, T>` of such, the map's order kept, and a type of the
    program that says so (SCk2a, SCk2b); a map of another key is `LYS-SEM0028`.
    A whole number that does not fit an `int` is a `Float`. Two values are equal where they
    are of one kind and hold the same: an `Int` is no `Float`, an object's order does not
    count. A member named twice keeps its last value at its first place. Nesting deeper than
    256 is a `JsonError`, as are a lone surrogate and a control character in a string. A
    position is the line and the character in it, from 1. `format` writes a `Float` with a
    `.` or an exponent, NaN and the infinities as `null`. The module is written in Script: it
    pays as a script does. `decode` and `encode` come with `Codable` (S10).

## Written (S8, the budget)

42. **What a native over text or a list costs** ([01 S5c](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); S8b4). Under a budget (chapter 13), a native whose work grows
    with its operands pays for it before it starts, as `Bytes` does (rule 17): printing, joining,
    comparing, searching, cutting, trimming, changing the case of, repeating or formatting text, a
    builder's text and what is appended to it, a text made of characters — a unit for every 32 bytes
    it reads or writes, and one for the call; a format's width and precision count as bytes it
    writes; sorting a list — a unit for every 32 of the n·⌈log₂ n⌉
    comparisons it may make, and one for the call. A native that cannot pay does nothing, and the
    call halts before it; what the budget had left stays for the call's `resume`. What the standard
    library does in Script pays its fuel as any script does.

## Written (S10, the rest of the standard library)

43. **Bytes as text** (Lyric 5 12 §`std.encoding`; S10a), in **`std.encoding`**, a module of no right: the text is
    a `string`, the data `Bytes`. **`Base64`** (RFC 4648 §4, `+` and `/`) and **`Base64Url`** (§5, `-` and `_`)
    each have the static **`encode(data): string`**, padded with `=` to a multiple of four,
    **`decode(s): Bytes`**, **`encodeUnpadded(data)`** and **`decodeUnpadded(s)`**; **`Hex`** has `encode`, two
    small digits a byte, and `decode`, either case. **`Utf16.encode(s): int[]`** gives the code units of RFC
    2781, a character above U+FFFF as a surrogate pair, and **`Utf16.decode(units): string`** reads them back. The
    decoders are strict: they take no whitespace, the padded ones ask for the padding, the unpadded ones take no
    `=`, and bits past the last byte must be zero. A text that is none throws **`EncodingError { offset,
    detail }`**, `"{detail} at offset {offset}"`: the byte of the text, or the code unit, where it goes wrong —
    for a Base64 text that ends inside a group, its length. A number outside 0 to 65535 is no code unit. Each
    call charges the budget by its input's length (rule 42), a code unit two bytes. Lyric 5 has the unpadded
    forms at `Base64Url` alone, and its fixed-width integers read from bytes are not here.
44. **Hashes and checksums** (Lyric 5 12 §`std.hash`; S10a), in **`std.hash`**, a module of no right; none of them
    is cryptography. Each reads `Bytes` or a `string`, its UTF-8, and gives the same value in every run.
    **`crc32(data, running = 0)`** (ISO-HDLC), **`crc32c(data, running = 0)`** (Castagnoli) and
    **`adler32(data, running = 1)`** (RFC 1950) give an `int` from 0 to 4294967295 and continue from `running`,
    the checksum of what came before; a `running` outside that range panics (`LYS-RT0008`). **`Fnv1a64`**
    (64-bit FNV-1a) and **`FixedHasher`** (SipHash-1-3 under a zero key) have the static `new()` and
    `hash(data)`, and as values `writeByte(b)`, the low eight bits of `b`, `writeInt(v)`, its eight bytes the
    lowest first, `write(data)` and `finish()`, which may be read on after. Their hash is the unsigned 64-bit
    value's bits read as an `int`, so half of them are negative; **`hex64(h): string`** writes the 16 small
    hexadecimal digits of the unsigned value. Each call charges the budget by its input's length (rule 42).
    Lyric 5's `DefaultHasher`, keyed anew in each process, is not here: its values would be chance without the
    right `clock` (rule 18).
45. **URI references** (RFC 3986; Lyric 5 12 §`std.uri`; S10a), in **`std.uri`**, a module of no right.
    **`Uri { scheme: ?string, userinfo: ?string, host: ?string, port: ?int, path: string, query: ?string,
    fragment: ?string }`**, the host without its brackets; `Uri.parse(s)` reads a reference and checks every
    part against its grammar, the empty text being the empty reference, and throws a `ParseError` of kind
    `Invalid` whose `offset` is the byte it refuses — for a character a part does not allow, the byte where that
    part's check begins; for brackets that hold no IPv6 address, the byte after `[`. A `Uri` writes itself back
    (§5.3), is equal to one of the same parts and a map's key, and has `isAbsolute()`, `authority(): ?string`,
    **`resolve(ref)`** (§5.2, strict), **`normalize()`** (§6.2: scheme and host in small letters, an encoded
    unreserved character decoded and the others' digits in capitals, dot segments removed, an empty path with an
    authority `/`, the default port of `http`, `ws`, `https`, `wss` and `ftp` dropped) and `queryPairs()`.
    **`removeDotSegments(path)`** is §5.2.4. **`Percent.encode(s, component)`** encodes the bytes of `s` that
    the `Component` — `Userinfo`, `Host`, `Path`, `Segment`, `Query`, `Fragment`, `Pair` — does not keep, and
    **`Percent.decode(s)`** reverses it, a `+` staying a `+`; a `%` without two hexadecimal digits, or bytes that
    are no UTF-8 (at byte 0), throw `ParseError`. **`Query`** holds pairs in their order: `new()`, `parse(s)` —
    split at `&`, an empty part skipped, a part without `=` a key of the empty value, `+` a space, then decoded,
    the `offset` of an error counted in `s` —, `pairs()`, `get(key): ?string`, `all(key)`, `has`, `length`,
    `isEmpty`, `add`, `set` (the key's first pair, its others removed, or a new one at the end), `remove`; it
    writes itself with `Pair`'s encoding, a space as `%20`. The calls that read a text charge the budget by its
    length (rule 42).

46. **Compression** (RFC 1950, 1951, 1952; Lyric 5 12 §`std.compress`; S10b), in **`std.compress`**, a module of no
    right. **`Gzip`**, **`Zlib`** and raw **`Deflate`** each have the static **`compress(data: Bytes, level = 6):
    Bytes`** and **`decompress(data: Bytes): Bytes`**. A level is 0 (stored) to 9, -1 being 6; another throws
    **`CompressError { detail }`**, whose `message()` is the detail. Data that is not the format, ends early or
    fails its checksum or length throws an `IoError` of kind `InvalidData` whose `cause()` is a `CompressError` of
    the same detail (rule 19). A gzip header's extra field, name, comment and header checksum are passed over, and
    members in a row are one; bytes after a member that begin no other are an error, while bytes after the end of a
    zlib or a raw stream are not looked at. A zlib stream with a preset dictionary is refused. Raw DEFLATE has no
    checksum.
    **`GzipWriter`**, **`ZlibWriter`** and **`DeflateWriter`** compress into any `Writer`: `new(inner, level = 6)`,
    which throws `CompressError` as `compress` does, `write`, `flush` and `close`. A writer hands `inner` what is
    done as data arrives, and makes of the pieces it is given what `compress` makes of the whole. `flush` ends a
    block, so that what was written is readable from what `inner` then holds, and flushes `inner`; `close` writes
    the end and flushes `inner`, which stays open. A second `close` does nothing, a `flush` after it does nothing,
    and a `write` after it throws an `IoError` of kind `Closed`. Where `inner` throws, what it did not take is
    handed on by the next call. `GzipWriter` has `bytesIn()`, `DeflateWriter` `bytesIn()` and `bytesOut()`, the
    block under way not counted.
    **`GzipReader`**, **`ZlibReader`** and **`DeflateReader`** are `Reader`s of what another `Reader` holds
    compressed. The first `read` of bytes reads the source to its end; a source that throws is read on by the next
    call, nothing lost. Where the data is wrong, `read` gives the bytes before the error and then throws, and every
    `read` after throws the same. A checksum stands at the end, so bytes are known to be right once `read` has
    answered 0. `DeflateReader` has `bytesOut()`, the bytes decompressed so far, and `isDone()`, whether all of the
    stream has been given out.
    The bytes a compression gives are not those of Lyric 5: a sync flush stands after every 16383 bytes taken, at
    every level but 0.
    **Cost** (rule 42): compressing charges by the input and the level, for the worst input of that level —
    for 32 bytes 4 units at level 0, 32 at 1, 40 at 2 and 3, 64 at 4 and 5, 128 at 6, 192 at 7, 640 at 8 and 2048
    at 9 —, and a writer, a flush and a close cost a fixed number besides. Decompressing charges 256 units for 32
    bytes of compressed input, 320 for each further gzip member, and 4 for 32 bytes of output. It works in steps of
    at most 64 KiB of output, each charged before it starts and what it did not give given back, so that a small
    input that expands a thousandfold halts a run at its budget; a `resume` goes on where it halted, no byte lost
    or repeated.
47. **Digests and HMAC** (FIPS 180-4, RFC 1321, RFC 2104; Lyric 5 12 §`std.crypto`; S10b), in **`std.crypto`**, a
    module of no right. **`Digest`** has the static `size` and `blockSize`, the static `new()`, `update(data)` and
    `finish(): Bytes`; **`Sha256`** (32 bytes over blocks of 64), **`Sha512`** (64 over 128), **`Sha1`** (20 over 64)
    and **`Md5`** (16 over 64) are digests, and a script's class may be one. Data is `Bytes` or a `string`, its
    UTF-8. `finish` leaves the digest as it was, which may be fed further and finished again. **`sha256(data)`** is
    the hash of the whole. **`Hmac<D>`** over a digest `D` has `new(key)`, `update(data)` and `finish()`; a key
    longer than a block of `D` is hashed first. **`constantTimeEq(a: Bytes, b: Bytes): bool`** takes a time that
    depends on the length alone; different lengths are `false`. SHA-1 and MD5 are not collision-resistant: they
    are for formats that require them. A call charges the budget by its input's length: 2 units for 32 bytes a
    digest reads.
48. **Random bytes of the system** (Lyric 5 12 §`std.crypto`; [01 S8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); S10b), in **`std.crypto.system`**, a module of the
    right `clock` ([17 rule 2](17-host.md)): **`randomBytes(n): Bytes`**, `n` bytes of the system's generator, a
    negative `n` panicking (`LYS-RT0003`) and the budget charged by `n` before anything is allocated, and
    **`randomInt(): int`**, 64 random bits, Lyric 5's `randomUint64`.

49. **TOML** ([TOML 1.0.0](https://toml.io/en/v1.0.0); S10c), in **`std.toml`**, a module of no right. `enum Toml {
    Null, String(string), Int(int), Float(float), Bool(bool), Datetime(TomlDatetime), Array(Toml[]),
    Table(Map<string, Toml>) }` conforms to the literal protocols and is built by `From`, `Into` and `toml.of(v)`, as
    `Json` is (rule 41); a `TomlDatetime` is `Into<Toml>` too. `t[key]` and `t[index]` give a `Toml`, **`Null`**
    where there is none or the value is of another kind, and the methods `string()`, `int()`, `float()`, `bool()`,
    `datetime()`, `array()` and `table()` give `?T`, `float()` an `Int`'s value too. TOML has no null: `parse` never
    gives `Null`. **`toml.parse(text): Toml`** gives the document's `Table`, its keys in the order they are first
    written, and accepts what TOML 1.0.0 says and nothing else, but that an integer beyond the 64 bits of an `int`
    is refused and that a time's second is at most 59, though RFC 3339 writes a leap second as 60. A float beyond
    its range is an infinity; a fraction of a second beyond nanoseconds is cut off; a `\r\n` in a multi-line
    string is `\n`; a byte order mark is refused. It throws **`TomlError`** with `line`, `column` and `detail`, a
    position as `JsonError`'s (rule 41), that of a key or a header being where it starts. A **`TomlDatetime`** is one
    of `Offset(TomlDate, TomlTime, int)`, the offset in minutes, `Local(TomlDate, TomlTime)`,
    `LocalDate(TomlDate)` and `LocalTime(TomlTime)`, a `TomlDate` holding `year` (0 to 9999), `month` and `day`, a
    `TomlTime` `hour`, `minute`, `second` and `nano`; `show()` is TOML's form, an offset of 0 written `Z`, and two
    are equal where they are of one form with equal parts. **`toml.format(t): string`** writes a document: a key
    bare where it may be, else quoted; first the keys of a table that stand in place, then its sub-tables under
    `[headers]` and its non-empty arrays of tables under `[[headers]]`; a sub-table holding only such has no header;
    a table in another array is inline; a float has a `.` or an exponent, or is `inf`, `-inf` or `nan`. It throws
    **`TomlFormatError`** with `path` and `detail` for what TOML cannot say: a value that is no `Table`, a `Null`
    anywhere, a date or time that does not exist. Tables and arrays nest at most **256** deep, the document's table
    being the first: deeper is a `TomlError` in `parse` and a `TomlFormatError` in `format`, which a value that
    holds itself therefore ends with. `parse(format(t))` equals `t` for every `t` that `format` writes, a NaN
    apart. The module is written in Script: it pays as a script does, and its work grows linearly with the text.

50. **The network** (Lyric 5 12 §`std.net`; [01 S1, S3](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); S10f), in **`std.net`**, a module of the right `net`
    ([17 rule 1](17-host.md)). **Addresses:** `enum IpAddr { V4(int, int, int, int), V6(int, int, int, int, int,
    int, int, int) }` and `struct SocketAddr { ip: IpAddr, port: int }`, both equal by their parts, hashable, `Display`,
    `Debug` and `Parse`, their text forms Lyric 5's, an IPv6 address as RFC 5952 writes it and in brackets before a
    port. `int` being wider than an address's parts and ports, a value may hold a part outside 0 to 255 (version 4) or
    0 to 65535 (version 6), or a port outside 0 to 65535: it is refused where it is used to bind, connect or send, an
    `IoError` of kind `InvalidInput`; `parse` gives no such value. **TCP:** **`TcpListener.bind(addr)`** (port 0 asks
    for a free one), `accept(): TcpStream`, `localAddr()`, `close()`. **`TcpStream.connect(addr)`**, a `Reader`, a
    `Writer` and a `Closeable`: `read`, `write`, `writeAll`, `shutdown(how)` with `enum Shutdown { Read, Write, Both }`,
    `setNoDelay(on)`, `peerAddr()`, `localAddr()`, `close()`. **UDP:** **`UdpSocket.bind(addr)`**,
    `sendTo(from, addr): int`, `recvFrom(into): (int, SocketAddr)`, `localAddr()`, `close()`. **Names:**
    **`resolve(host): IpAddr[]`**. Failures are `IoError`s, those of `bind`, `connect`, `sendTo` and `resolve` with the
    address or name as `path`. One `read`, `write` or `recvFrom` moves at most 65536 bytes.

    `connect`, `accept`, `read`, `write`, `sendTo`, `recvFrom`, `bind` and `resolve` let the other tasks go on. A
    cancel ends the wait of all but `bind` and `resolve`, after which it shows at the task's next wait. A call ended
    by a cancel **took nothing**: no byte, datagram or connection is lost to it — what had arrived is the next
    call's —, and a `connect` leaves no socket; a `writeAll` may have written its earlier pieces. A call that had
    already done its work when the cancel came gives its result. `close` ends the wait of every task on the socket with
    `Closed`, as every later call is but `close`, which then does nothing. **One task at a time waits** in `accept`,
    `read` or `recvFrom` of a socket; a second is refused with `InvalidInput`. Tasks that write or send wait their
    turn; the pieces of two `writeAll`s may interleave.

    The instance's end — a script's `exit`, a host's abort or close — closes the sockets still open and ends the
    waits on them; a call the budget halted keeps them for `resume`. Waiting costs no fuel; the bytes moved are
    charged as `std.fs`'s are. Under scopes of `net` a call reaches only what [17 rule 6](17-host.md) says.

51. **HTTP** (Lyric 5 12 §`std.http`; [02 Daten](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md); S10g), in **`std.net.http`**, HTTP/1.1
    (RFC 9110, 9112) client and server over rule 50, of the right `net`, whose scopes ([17 rule 6](17-host.md)) hold
    for every connection, a redirect's too. **Values:** `Method` (`Get`, `Head`, `Post`, `Put`, `Delete`, `Patch`,
    `Options`, `Other(string)`), `Status` (`code`, `reason`), `Headers` (names compared without case; `get`, `all`,
    `has`, `set`, `add`, `remove`, `length`, `pairs`), `Request` (`new`, `get`, `post`, `setBody`, `setText`), `Response`
    (`of`, `withText`, `withJson`, `stream`, `empty`); both read their body with `bytes()`, `text()`, `json()` — a
    `Json`, of the same bytes however often — and `Body` is a `Reader`. **Client:** `get(url)` and
    `post(url, body, contentType)` make one request, follow redirects and give the response with its body read;
    **`Client.new(ClientOptions)`** (`get`, `post`, `send`, `close`) keeps connections, and follows redirects where
    `followRedirects` says so, at most `maxRedirects` (10). **Server:** **`Server.bind(addr, ServerOptions)`**,
    `localAddr()`, `serve(handler: fn(Request) -> Response)`, `shutdown()`, `close()`. Each connection is served by a
    task of its own; `serve` returns after `shutdown` once the requests under way are answered, and a cancel closes the
    server and every connection. Failures are `HttpError` (`kind`: `Protocol`, `Redirects`, `Unsupported`), `IoError`,
    and `TimedOut`.

    **No TLS:** `https` without `ClientOptions.transport` (a `fn(host, port) -> Stream`) is `Unsupported`, and says so.
    No HTTP/2, cookies or proxy.

    **One reading of a message.** `Content-Length` together with `Transfer-Encoding`, a second `Content-Length`, a
    length that is not digits alone, a `Transfer-Encoding` other than `chunked` or in HTTP/1.0, a blank before a
    header's colon, a folded line, and a line that ends in LF alone (which RFC 9112 §2.2 lets a recipient take) are
    refused: by a server with 400, the connection closed, by a client as `Protocol`. A CR, LF or NUL in a header, a
    method, a target or a reason the script gives is refused when it is sent, before a byte goes out.

    **Bounds.** A line 16 KiB, a head 64 KiB and 128 fields, a chunk-size line 4 KiB, trailers as a head; 16 interim
    responses. `bytes()`, `text()` and `json()` read at most `maxBodyBytes` (16 MiB by default), counted after
    decompression (`gzip` and `deflate`, `ClientOptions.decompress`); a server answers a longer body 413, and past the
    bound a body can still be read in pieces. A compressed body is read whole, under the same bound. A server waits
    `headTimeout` (30 s) for a request's head and `ioTimeout` (30 s) for each read or write after it, and answers 408
    where a head or body stalls; `ClientOptions.timeout` (none by default) spans an exchange from the connection to
    the body's last byte. A connection is closed on every way out that does not keep it for the next request.

    A redirect to another scheme, host or port carries no `Authorization`, `Cookie` or `Proxy-Authorization`; one from
    `https` to `http` is not followed (`Redirects`). 303, and 301 and 302 after a POST, make a GET without a body; 307
    and 308 send the body again, which a `Reader` cannot give. A request is sent a second time only on a kept
    connection that answered nothing, and only a GET, HEAD, PUT, DELETE or OPTIONS with a body of bytes.

    A handler that throws answers 500 without the error's text, which goes to `ServerOptions.onError`, by default
    standard error. A panic in a handler ends the run ([10](10-concurrency.md), a detached task's).

52. **The terminal** (Lyric 5 12 §`std.term`; S10h), in **`std.term`**, a module of no right, as `std.io`.
    **Questions:** `isTerminal(StdStream)`, `size() : ?(int, int)` (columns and rows of the standard output),
    `colorsEnabled()` — `NO_COLOR` set and not empty says no, else `FORCE_COLOR` set and not empty says yes, else
    `TERM=dumb` says no, else a terminal on the standard output says yes; a script learns the answer, not the
    variables. **Styles:** `Color` (the 16, `Index`, `Rgb`; a part held within 0 to 255), `Style` (`fg`, `bg`,
    `bold`, `dim`, `italic`, `underline`, `inverse`, `strike`; `isPlain`, `sgr`, `apply`, which styles only where
    colours are enabled, `force`), `reset()`. **Sequences**, each a `string` to print: `cursorUp`, `cursorDown`,
    `cursorForward`, `cursorBack`, `cursorNextLine` (a move by less than 1 is the empty string), `cursorTo` (both
    numbers held at 1 or more), `cursorHide`, `cursorShow`, `cursorSave`, `cursorRestore`, `clearScreen`,
    `clearToEnd`, `eraseLine`, `eraseToEndOfLine`.

    **Events:** `TermEvent` (`Key(KeyEvent)`, `Mouse(MouseEvent)`, `Resize(int, int)`, `Paste(string)`, `Eof`),
    with `KeyCode`, `KeyMods` and `MouseKind`. **`TermDecoder.new()`** (`feed(Bytes)`, `nextEvent()`,
    `flushTimeout()`, `hasPending()`) makes events of a terminal's bytes, however they are cut: no bytes make it
    panic, a number in a sequence is held at 1114112, and decoding takes time linear in the bytes. A sequence it
    does not know gives no event; ESC with nothing after it is the key once `flushTimeout` says so.

    **A session** is `TermSession.enter()`: the standard input in raw mode — no echo, no lines, Ctrl+C a key —
    with bracketed paste on; `close()`, and so `using`, ends it. `enter` throws `IoError`: `Unsupported` where the
    standard input is no terminal or the host has not given it ([13 rule 2](13-embedding.md)), `AlreadyExists`
    while a session is open. `enableMouse`, `disableMouse`; `readEvent(timeout: ?Duration = null) : ?TermEvent`
    gives the next event, `null` only once the time is over, `.Eof` at the end of the input; a duration of zero
    asks without waiting; other tasks run meanwhile, a cancel throws `Cancelled`, and a read that timed out or was
    cancelled loses no byte. A lone ESC waits 25 ms for what may follow it. `events()` iterates them to the end of
    the input. A closed session's `readEvent` is `IoError` `Closed`.

    **Every end restores the terminal**: the script's end, an error or a panic that leaves it, `exit`, a deadlock,
    and a host's `close` or `abort` of its instance — before the error's text is written. A host closes its
    instance: one it only drops restores nothing. A call of a host that ends well keeps the session, and so does a
    reload that keeps the state. A halt for the budget restores the terminal, and `resume` switches raw mode, paste
    and mouse on again; where that fails the session counts as closed. What a signal from outside does is the
    system's: a process it ends leaves the terminal as it was then.

    On Linux and macOS raw mode does not turn a line end into carriage return and line feed: a script writes
    `\r\n` there. A limit of the reference toolchain on Windows, not a rule of the language: a character outside
    the Basic Multilingual Plane that the console reports on a key's release — as a pseudo console does for text
    sent to it — is lost.

53. **Values written and read, `std.codec`** (Lyric 5 §14 rules 6–9, 12 §`std.codec`; Script [05 Syn](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/05-abstraktion-und-fehler.md),
    [02 K4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md); S10e), a module of no right. `interface Encode { fn encode(e: Encoder) }` throwing
    `EncodeError`, `interface Decode { static fn decode(d: Decoder): Self }` throwing `DecodeError`, and
    `interface Codable :: Encode & Decode`. A format implements `Encoder` and `Decoder`; over them lies the layer a
    conformance writes with (`e.field`, `e.element`, `e.entry`, `d.field<T>`, `d.optional<T>`, `d.next<T>`, …). `Encoder.encodeDateTime(text)`,
    a date, a time or both as RFC 3339 writes it, is `encodeString` unless a format has date-times of its own; a
    `Date`, `Time`, `DateTime` and `Instant` write through it.
    **`Codable` needs no import**: a module that declares and imports no `Codable` of its own means this one; every
    other name is imported.

    **Conformances:** `bool`, `int`, `float`, `string`, `char`; `Bytes` (with `std.codec`), `BigInt` (digits in a
    string, with `std.math`), `Instant`, `Duration`, `Date`, `Time`, `DateTime` (their text, with `std.time`), and
    `?T`, `T[]`, tuples of two and three, `Map`, `Set`, `Deque` of what conforms. A range does not.

    **Synthesis.** A struct, a class or an enum that lists `Codable`, `Encode` or `Decode` without writing the member
    has it synthesized; a generic type conforms where its arguments do, `Page<T> :: Codable` where `T` is. A struct's
    fields, private ones too, are written in the order declared; an enum's variant without a payload as its name, a
    payload with names as `{variant: {fields}}`, one value as `{variant: value}`, several as `{variant: […]}`. A part
    that does not conform is refused at the declaration (`LYS-SEM0020`), a tuple of more than three parts too, and
    without `import std.time` a time type, `Duration` too, naming the import.

    **A field the data lacks** takes its default where one is declared, else `null` for an optional, else `Missing`.
    Lyric 5 reads an optional field with a default as `null`; here the default holds. A `null` in the data is a
    value: for a field with a default that is no optional it is `TypeMismatch`.

    **`@Codec`** (a data attribute, [11](11-metaprogramming.md) rule 5): `name` and `skip` on a field, `tag` on an
    enum, `rename` (`.CamelCase`, `.SnakeCase`) and `denyUnknown` on a type. A skipped field is not written and reads
    as one the data lacks. Refused at the declaration (`LYS-SEM0020`): a skipped field with no default that is not
    optional, two fields written under one name, under `tag` a payload field of the tag's name and a value without a
    name.

    **Errors.** `DecodeError` (`kind`: `Missing`, `TypeMismatch`, `Invalid`, `UnknownField`, `UnknownVariant`;
    `path`, such as `users[0].mail`; `detail`), `EncodeError` (`path`, `detail`, `inner`). A tuple refuses an array
    of another length. Reading and writing are linear work, counted as the script's own.
54. **Values of the script's types in `std.json`** (Lyric 5 12 §`std.json`; [02 Daten](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md); S10e).
    `json.decode<T>(from)` reads a `T` out of a text or a `Json`; `T` may come from the position
    (`let r: Repo = json.decode(text)`). `json.encode(v, indent)` gives the text, indented as `json.format`'s, and
    `json.toJson(v)` the tree; `Json` is itself `Codable`. A text that is no JSON throws `JsonError`, a value of another
    shape `DecodeError`. A map's keys are strings or `int`s written as their digits; `NaN`, an infinity and another
    key are `EncodeError`. Encoding and decoding nest at most 256 deep, as `json.parse` does: a value that holds
    itself ends in `EncodeError`.

    **`std.toml`** has the same three: `toml.decode<T>(from)` out of a text or a `Toml`, `toml.encode(v)` the document,
    `toml.toToml(v)` the tree; `Toml` and `TomlDatetime` are `Codable`. A text that is no TOML throws `TomlError`.
    Where TOML differs: a struct and a map are tables, `Bytes` an array of integers, the times of `std.time` and a
    `TomlDatetime` date-times, each read from its text too (a `Duration` stays a string). TOML has no null: a field or
    a map's value that is `null` is left out, so reading it gives the field's default where one is declared; a `null`
    elsewhere (an element, a variant's payload) is `EncodeError`, and so is a document that is no table and a time
    TOML cannot write. Lyric 5 writes the times as strings, and a variant's `null` payload as an empty table, which it
    cannot read back.

    **Only a script that asks pays:** importing `std.json` or `std.toml` without naming `Codable` or calling `decode`,
    `encode`, `toJson` or `toToml` loads nothing of `std.codec`.
55. **Enums that may grow** (S14a; [§9 rule 3](09-patterns.md), [§18](18-stability.md)).
    `@NonExhaustive` are `IoErrorKind`, `HttpErrorKind`, `DecodeErrorKind`, `CliErrorKind`, `TimeErrorKind`,
    `ParseErrorKind`, `KeyCode`, `MouseKind`, `TermEvent`, `TypeKind`, `Signal`, `Platform` and `Arch`. A
    `match` over one of them in a script writes a `_`. The library's other enums have all their
    variants for good.

## Deviations (skeleton, written with later milestones)

- The functions an adapter or a terminator takes throw what they throw, without a `throws` clause
  ([12 Src](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md); [07](07-statements.md) rule 7: an iterator has no error type).
- A list's `indexOf(x)` keeps its name, where Lyric 5.0 calls it `find(x)`: a list here has the
  terminator `find(p)` too (rule 37), and the two would differ by the argument's type alone
  ([09 Cmp](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)).
- One integer and one float type (03 K3): `Integer`'s and `Float`'s members are `int`'s and
  `float`'s, written there, no defaults of the interface; no `exact` and `clamping`, which narrow
  to another integer type; `fromBits` and `toBits` take and give the bits as an `int`, Script
  having no `uint64`; `pow` takes an `int` and panics on a negative one (`LYS-RT0007`), Lyric 5's
  taking a `uint`.
- A builder has none of Lyric 5's `sized`, `putInt` and the other members f-strings write
  through: Script's f-strings concatenate. `Format.format` takes the spec as a `string`, Script
  having no `StringView`; a width or a precision of more than nine digits is no spec.
- A string's `contains` takes every pattern, but a string is no `Contains<char>` to a constraint
  (STATUS P29).
- A map has no hasher parameter `H`: one hasher,
  the prelude's ([05](05-interfaces.md) rule 20); `Map.from` takes a list. The VM keeps where
  each hash lies; the program hashes the keys and compares them — keys of `int`, `char`, `bool`
  and `string` too, whose way through the VM alone (STATUS P27) is measured with P21 (S7k). A
  set has no hasher parameter either; `Set.of` takes a list.
- `std.hash` has no `DefaultHasher` (rule 44), and a hasher's `writeUint` is `writeInt`, as the prelude's
  `Hasher` has it. An error of `std.uri`'s IPv6 address and of a `Query` counts its offset in the whole text, where
  Lyric 5 counts it within the part (rule 45).
- A reader of `std.compress` reads its source to its end at the first `read` (rule 46), where Lyric 5's reads it as
  it decodes: its decoder draws from its source itself, and the VM cannot call a script's `Reader` from within it.
  A reader therefore holds the compressed data whole, and serves no stream that does not end.
- A compression of `std.compress` flushes every 16383 bytes (rule 46), so its bytes differ from Lyric 5's and are
  slightly more: Lyric 5.0's and 5.1's `DeflateWriter` writes wrong data where a block fills by itself.
- `Digest.update` of `std.crypto` takes `Bytes` or a `string`; `randomUint64` is `randomInt`, and the random bytes
  stand in `std.crypto.system`, under the right `clock` (rules 47, 48).
- `std.toml` (rule 49) is Script's own, not Lyric 5's: Lyric 5.0's and 5.1's parser extends inline tables, defines
  a table twice and takes forbidden control characters, and its work grows with the square of a table's keys; this
  one follows TOML 1.0.0 and is linear. Its value is `Toml`, shaped as `Json`, where Lyric 5 has `TomlValue` and
  `TomlTable`, with `Null`, `[i]` and `string()` … `table()` for Lyric 5's `?TomlValue`, `at` and `asString` …
  `asTable`, and no `path`; a `TomlDatetime` holds parts of its own, not `std.time`'s, which are of the right
  `clock`; `format` is a function that throws where Lyric 5's `show()` writes. `decode` and `encode` come with
  `Codable`.
- Lyric 5's API adapted to Lyric-Script's types, plus the batteries `cli`, `csv`, `log`, `fs.glob`, and `reflect`; no `sync`, `thread`, `ffi`, `meta`, `syntax`, `build` ([12](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)).
- `std.net` (rule 50): `resolve` gives an `IpAddr[]`, the parts of an address and its port are `int`, and the calls take
  `Bytes`. Where Lyric 5 leaves a second task that reads a socket undefined, it is refused here, and writers wait their
  turn; `writeAll` is the stream's own, linear in what it writes.

- `std.net.http` (rule 51) is Lyric 5's `std.http` under `net`, its parent, and stricter where RFC 9112 asks or
  allows: one framing, no bare LF, names and values checked, chunk lines parsed whole. A handler's error text is not
  sent, the server waits a bounded time for a head, `get` leaves no connection open, redirects drop credentials for
  another origin and never leave TLS, and `ClientOptions.timeout` covers the body.

**Conformance.** `conformance/cases/12-stdlib/` (`since: 1.0.0`).
