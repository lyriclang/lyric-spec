# Types and values

> Source of the decisions: [02 Value model](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/02-wertmodell.md), [03 Type system](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md).

## Scope

Scalars and their aliases, widening and coercions, overflow, `as`, structs and classes, mutability, optionals, arrays, `Slice<T>`, `StringView`, ranges, tuples, enums, generics by monomorphization.

## 1. Scalars

The number tower, `bool` and `char`
([03 T1, T2](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).

**Conformance.** `conformance/cases/03-types/`.

### 1.1 The scalar types

1. The integer types are `int8`, `int16`, `int32`, `int` (signed, two's complement) and
   `uint8`, `uint16`, `uint32`, `uint` (unsigned), of the width their name says; `int` and
   `uint` are 64 bits wide. The float types are `float32` and `float`, IEEE 754 binary32 and
   binary64. `bool` holds `true` and `false`. `char` holds one Unicode scalar value.
2. `int64`, `uint64` and `float64` are **aliases** of `int`, `uint` and `float`: the same type
   under a second name, not a distinct type. A diagnostic names the type as `int`, `uint`,
   `float`.
3. There is no `usize`: at the C boundary `size_t` is `uint` ([13](13-abi.md)).

### 1.2 Literals

1. An unsuffixed integer literal takes the integer type its position expects — an
   initializer with a written type, an argument, a return, either operand beside a typed operand
   in a binary, comparison, or range operation; without one it is `int`. An unsuffixed float literal
   likewise takes the float type its position expects, `float` otherwise.
2. A literal that does not fit its type is an error, not a wrapped value: `let x: uint8 = 300`
   is refused, and so is `-129` as an `int8`.
3. An integer literal takes a float type only when the float holds its value exactly:
   `let f: float = 9007199254740993` (2⁵³ + 1) is an error, never a silent rounding.
4. An integer literal never takes `char`: `let c: char = 65` is an error. A `char` is written
   as a character literal, or reached through `uint32` (§1.4).

### 1.3 Widening

1. At a **coercion site** — an initializer with a written type, an assignment, an argument, a
   return, an arm under a written context type — an integer value stands where a wider integer
   type is expected when the wider type's range contains the narrower one's: `int8 → int16 →
   int32 → int`, `uint8 → uint16 → uint32 → uint`, and an unsigned type into every signed type
   of greater width (`uint8 → int16`, `uint16 → int32`, `uint32 → int`). `float32` stands
   where `float` is expected. The value is converted; nothing else changes.
2. Nothing else is implicit: no narrowing, no signed into unsigned, no `uint` into `int`, no
   integer into a float (`let f: float = n` with `n: int` is an error: an integer stays an
   integer), no float into an integer, no `float` into `float32`, nothing into or out of `char`
   or `bool`.
3. Widening happens at coercion sites only, never inside an expression: the operands of an
   operator have one type, and `a + b` with `a: int8` and `b: int` is an error. Arms of an
   `if` or `match` without a context type unify exactly. Coercion follows the inference, it
   does not take part in it ([03 T8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).

### 1.4 `as`

1. `x as T` converts between any two number types and always succeeds:
   - integer to integer: the value modulo 2ᵂ of the target width, reinterpreted in the
     target's signedness (`300 as uint8` is `44`, `-1 as uint8` is `255`, `128 as int8` is
     `-128`); a widening is exact;
   - integer to float: the nearest representable value, ties to even;
   - float to integer: toward zero; a value outside the target's range gives the nearest
     bound; NaN gives `0`;
   - float to float: IEEE rounding to nearest, ties to even.
2. `char` converts to `uint32` and from `uint32` and to no other type. `c as uint32` is the
   scalar value. `n as char` yields the character with that scalar value and **panics** with
   `LYR-RT0009` when `n` is a surrogate (`0xD800..0xDFFF`) or above `0x10FFFF`
   ([13 §1.4](13-abi.md)). A `char` meets `int` through `uint32`: `c as uint32 as int`.
3. `bool` converts to nothing and from nothing by `as`.
4. `as` is the one conversion operator. It never fails on numbers, so it never answers an
   optional; a checked narrowing is a method ([03 T1d](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md), form with the standard library).
5. Between any other two types `as` converts nothing (`LYR-SEM0006`; [04 D6](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/04-abstraktion.md)):
   a conversion is a method, `T.from(v)` or `v.into()` through a `From`
   ([12](12-stdlib.md)), and no `From` makes a cast of it.

### 1.5 `char` and `bool` are not numbers

1. `char` has no arithmetic and no bit operators, and does not compare with a number: `c + 1`,
   `-c`, `c << 1`, `c++`, `c < 98`, `c == 97` are errors. Two `char` values compare with `==`,
   `!=` and the four orderings, by scalar value.
2. `bool` has the logical operators and equality, and nothing of arithmetic.

### 1.6 Arithmetic and overflow

1. On integers, `+ - * / %` and unary `-` **panic on overflow** with `LYR-RT0002`, in every
   build profile that keeps its overflow checks — every one does unless it says otherwise (rule
   6): a result outside the type's range, an unsigned result below zero,
   `MIN / -1`, `MIN % -1`, `-MIN`. Division and remainder by zero panic with `LYR-RT0001`.
   `/` rounds toward zero and `%` takes the sign of the dividend, as C does.
2. `<<` and `>>` panic with `LYR-RT0002` when the count is negative or not below the width of
   the left operand's type. Otherwise bits shifted out are discarded, `>>` on a signed type
   is arithmetic (the sign is kept) and on an unsigned type logical. The **count is an integer
   of any type**, whatever the left operand's (the review's A9f): `a << n` with an `int8` and
   an `int` is an `int8`, and the count is checked as it is, in its own type — 259 is not
   below eight. The result has the left operand's type, and the left operand is what it would
   be without the shift: a literal there takes the type its position wants, as a literal alone
   does — a typed binding, a parameter, the other operand of an operator: `flags & (1 << bit)`
   is the flags' type —, or is an `int`; it does not take the count's. The other binary
   operators keep one type on both sides.
3. The **wrap operators** `+%`, `-%`, `*%` (and the compounds `+%=`, `-%=`, `*%=`) compute the
   result modulo 2ᵂ of the type's width and never panic. They bind like `+`, `-` and `*`. They
   are defined on integer types only: a float or a `char` operand is an error
   ([08 Y4](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)).
4. `& | ^ ~ << >>` and the wrap operators take integers; the arithmetic operators take
   integers and floats.
5. On floats, `+ - * / %` and unary `-` are the IEEE 754 operations in round-to-nearest-even:
   there is no overflow and no division fault — `1.0 / 0.0` is `inf`, `0.0 / 0.0` is `NaN` —
   and `%` is the remainder of the truncated division (`fmod`), `3.0 % 2.5` is `0.5`. An
   implementation computes each operation as written: no contraction of `a * b + c` into a
   fused multiply-add, no reassociation, no fast-math, unless a build asks for it explicitly —
   a profile with `fastMath` ([15 §4](15-project.md); [01 L10](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md)).
   The same program computes the same bits on every Tier 1 target.
6. A profile with `overflowChecks = false` ([15 §4](15-project.md)) takes the overflow checks
   out: `+`, `-`, `*` and unary `-` compute as the wrap operators do. A division, a remainder
   and a shift keep their checks — a zero divisor or a shift past the width is no overflow to
   wrap. No profile is without the checks unless it says so.

### 1.7 The text of a number

What an f-string hole and the converters of `std.string` write ([12 §1](12-stdlib.md)):

1. An integer is its decimal digits, with a leading `-` when negative.
2. A float is the **shortest** decimal text that reads back as the same value (design 10 B5
   Z5): `0.1`, `0.30000000000000004`, `1.5`. It is written plain for a decimal exponent from
   -4 up to below 16, an integral value with `.0` — `1.0`, `-0.0`, `100.0`,
   `1000000000000000.0` —, and with an exponent beyond, its sign always and two digits at
   least: `1e+16`, `1e+21`, `1.5e-07`, `5e-324`. `inf`, `-inf` and `nan` stand for the values
   that are no number. A `float32` is written as its own shortest text — the one that reads
   back as the same `float32` (the review's M8a-9): `0.1` as a `float32` prints `0.1`; widened
   to a `float` it prints `0.10000000149011612`, the value it holds.
3. `bool` is `true` or `false`; `char` is the character itself, UTF-8 encoded.

## 2. Structs and classes

Two forms of a composite type, chosen once at the type
([02 M1–M5, M9, M10, M14](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/02-wertmodell.md)).

**Conformance.** `conformance/cases/03-types/`.

### 2.1 Values and references

1. A `struct` is a **value**: it is stored where it is declared — in a local, inline in the
   object or the struct that holds it — and a binding, an assignment, an argument and a return
   **copy** it. A copy is shallow: a reference held in a field is copied as a reference.
2. A `class` is an **object** reached through a **reference**: a binding, an assignment, an
   argument and a return pass the reference, and every holder sees the one object.
3. A struct has no identity. A class has: two references are the same object or they are not
   (§2.5).

### 2.2 Fields and places

1. A field is **fixed** once the value holding it is built, unless it is declared `var`:
   `var balance: int`. The rule is one for structs and classes.
2. An assignment, a compound assignment, `++` and `--` write a **place**. A field `a.f` is a
   place that may be written when `f` is declared `var` **and** `a` may be changed in place:
   - a local is a place when it is bound with `var`; a `let` freezes a struct to the bottom —
     no field of it, and no field of a struct it holds, is written through it;
   - a **parameter is a `let`** — a place parameter is the caller's place (§2.3a);
   - a **reference starts the chain anew**: when `a` is of a class type, the object is the
     place, whatever the binding or the field that holds the reference says — `let c: C` does
     not keep `c.count = 1` from writing the object, and neither does a fixed field of class
     type on the way;
   - an element of an array is a place in the array, whatever holds the array;
   - `this` is a place inside a `mut fn` and nowhere else (§2.3).
3. A **temporary** is not a place: the result of a call that answers a struct cannot be
   written into, and no `mut fn` can be called on it. The program is refused; the value is
   never copied in silence so that the write has somewhere to go. A call that answers a class
   answers a reference, and that is a place.
4. Writing what is not a place is `LYR-SEM0019`; the diagnostic says which part of the chain
   refuses: the field without `var`, the `let` or the parameter at the root, the method
   without `mut`, the temporary.

### 2.3 Methods and `mut fn`

1. In a method of a struct, `this` **is the caller's value**, not a copy of it: what a method
   writes through `this`, the caller sees, and a write that happened before a panic stays.
2. On a struct, a method that writes `this` — a field of it, `this` as a whole, or by calling a
   `mut fn` on it — is declared **`mut fn`**. A struct method without the word that does so is
   refused (`LYR-SEM0019`). On a class, a reference type, regular `fn` methods may mutate fields
   of `this` and call `mut fn` on `this` through the reference; `mut fn` remains optional on class
   methods.
3. A `mut fn` is called on a place (§2.2): on a struct bound with `let`, on a parameter of a
   struct type — a place parameter aside (§2.3a) — and on a temporary the call is refused. On a
   class it is called through any reference.
4. `this = value` in a `mut fn` of a struct replaces the caller's value as a whole. The
   `this` of a class method is the reference the caller holds and is never replaced.
5. A `mut fn` of a struct has something to write: the struct has a `var` field, or the method
   replaces `this`, or it calls a `mut fn` on `this`, or an interface of the struct declares
   the method `mut`. Otherwise the declaration is refused (`LYR-SEM0023`).

### 2.3a Place parameters

([03 T12](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md))

1. A parameter written **`&x: T`** takes a **place** of the caller, not a value: the function
   reads and writes the caller's variable, field or element itself, and what it wrote stays
   written however the call ends — a return, an error, a panic. Inside the function `x` is a
   place of type `T`, written like a `var`.
2. The argument is marked as the parameter is — `swap(&a, &b)` — and is a place the caller may
   write (§2.2): a `var` local, a module-level `var`, a `var` field under a root that may be
   changed, an element of an array, a view or an inline array, a place parameter of the
   caller's own, `this` inside a `mut fn`. A `let`, a value parameter, a fixed field, an element
   of a container and a temporary are refused (`LYR-SEM0156`); so are a place parameter's
   argument without the mark and a value parameter's with it (`LYR-SEM0157`). The place's type
   is the parameter's exactly: nothing widens and nothing is wrapped into an optional
   (`LYR-SEM0001`).
3. A place parameter has no default and is no variadic parameter: either would hand it a value
   the call makes (`LYR-SEM0156`).
4. The place of an optional, `&x: ?T`, lets the function write `null` into it; the place of a
   class value lets it bind the caller's variable to another object.
5. A function type writes the mark at the parameter: `fn(&int, string) -> void` is a type of
   its own, not `fn(int, string) -> void`. An implementation of an interface member takes a
   place where the member does (`LYR-SEM0042`).
5a. A **lambda** takes a place as a function does, the mark before the parameter's name:
   `(&n) => …`, `(&n: int) => …`, and in a trailing block's parameter list `{ &n => … }`
   ([§8.2](#82-lambdas)); its type is `fn(&T) -> R`. The mark is the lambda's to write, as the
   argument's is the call's: where the position hands a place over, the parameter is marked,
   and where it hands a value, it is not (`LYR-SEM0157`) — so the implicit `it` takes no
   place, and a block that is handed one names its parameter. The mark stands before a name,
   not before a pattern (`LYR-PAR0058`), and not in the bare form `x => …`.
6. A place is the call's: no lambda captures a place parameter — a function's or a lambda's
   own — and a coroutine, whose body runs after the call has returned, takes none: neither a
   coroutine function nor a generator lambda (`LYR-SEM0158`).
7. Two places of one call may be the same place (`swap(&a, &a)`); what the function then reads
   after a write is not specified.

### 2.4 Construction

1. The **initializer** `T { field = value, … }` builds a value of a struct or a class. Every
   field without a default is given; one diagnostic names all that are missing
   (`LYR-SEM0106`). The written values are evaluated in the order they are written, then the
   defaults of the omitted fields in the order of their declaration. A default does not see
   `this`. It is checked with its type's parameters in scope —
   `items: List<T> = List<T>.new()` — and evaluated for the instance that is built.
2. A field of an optional type `?T` has the default `null` without saying so.
3. There are **no constructors**. A type name in call position, `T(args)`, is the call
   `T.new(args)` of the type's `static fn new` — an ordinary static function, which may
   validate, answer any type, and hand out an object that exists already. A type that declares
   no `static fn new` is not callable (`LYR-SEM0013`).
4. **A name alone is its field** (02 I3; N2c): `Point { x, y }` is `Point { x = x, y = y }`, the
   value the read of the binding of that name, and the two forms mix, `Point { x, y = 0 }`. A
   struct variant's initializer takes it too, `Shape.Rect { w, h }` and `.Rect { w, h }`.

### 2.5 `with`

1. **`p with { x = 3, y = 4 }`** is a **copy** of the struct `p` with the named fields
   replaced, of `p`'s type; `p` is unchanged. It is the way to change a fixed field: no
   `var` is needed, since nothing is written in place
   ([02 M6](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/02-wertmodell.md)).
2. The values are evaluated left to right and see the **old** `p`: `p with { x = p.y, y = p.x }`
   swaps. A field named twice (`LYR-SEM0070`) and a field the type does not have
   (`LYR-SEM0015`) are refused.
3. A **path** reaches into a struct the value holds by value: `line with { to.x = 9 }` is
   `line with { to = line.to with { x = 9 } }`. Every segment but the last names a struct
   (`LYR-SEM0116`).
4. `with` stands on a **struct** only: on a class — an object is changed in place, or cloned
   ([05](05-interfaces.md)) — and on a tuple, which has no field names, it is refused
   (`LYR-SEM0116`).
5. `with` is a postfix: `p with { x = 1 }.x` reads the copy's `x`, and `q + p with { … }` is
   `q + (p with { … })`. As a statement it has no effect and is refused like any other value
   (`LYR-SEM0022`).

### 2.6 Identity and equality

1. `same(a, b)` answers whether two references are one object. Both arguments are references
   — class values, arrays, coroutines — of one type. On a value it is an error
   (`LYR-SEM0003`), not `false`: a struct has no identity to ask about.
2. `==` and `!=` mean value equality and nothing else ([05](05-interfaces.md)): a class
   without it has no `==`, and never falls back to identity.

## 3. Optionals

A value or nothing ([03 T4](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md),
[01 V5](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md)).

**Conformance.** `conformance/cases/03-types/`.

### 3.1 The type

1. `?T` holds a value of `T` or nothing, written `null`. `T` is any type, an optional included:
   `??T` is a type, and its three states are distinct — nothing, a `?T` that is `null`, a `?T`
   that holds a value. Levels do not collapse: a generic `?T` at `T = ?int` is `??int`.
2. At a coercion site ([§1.3](#13-widening)) a value stands where an optional of its type is
   expected, and is wrapped once for every level the expected type has more: an `int` where
   `??int` is expected is a present `?int` that holds the value; a `?int` there is a present
   `??int` whatever it holds. `null` is the absence at the **outermost** level of the type
   expected.
3. A coercion reaches **through** an optional: at a coercion site a `?T` stands where a `?U` is
   expected when a `T` stands where a `U` is — `?Circle` where `?Shape` is, `?int8` where `?int`
   is ([03 T3](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).
   A `null` stays `null`; a value is coerced as a value of its own and wrapped again. Wrapping
   (rule 2) goes first: a `?int` where `??int` is expected is a present `??int`, whatever it holds.
4. There is no implicit way down: a `?T` does not stand where a `T` is expected, nor a `??T`
   where a `?T` is. The ways down are a test (§3.2), `??` and `!` (§3.3).
5. *(Informative.)* An optional of a class value or of a string occupies the one word of the
   reference, null when there is no value. Any other optional holds its value and a flag.

### 3.2 Tests and narrowing

1. `x == null` and `x != null` ask whether the outermost level of `x` holds a value. They are
   asked of an optional only: on a type that is never `null` the test is refused
   (`LYR-SEM0059`).
2. A **bare type parameter is opaque**: on an expression of type `T` there is no `== null`,
   no `??`, no `??=`, no `!` and no `null` pattern, whatever an instantiation binds `T` to. The
   body of a generic is checked at its declaration; it asks these of a `?T`.
3. Where a test has proven a name present, the name has the type **one level down**: inside
   the `then` of `if (x != null)`, in the body of `while (x != null)`, on the right of
   `x != null &&`, after `if (x == null) { return …; }` and the other forms that leave. A
   second test narrows again: a `??int` proven present is a `?int`, and proven present once
   more an `int`. A **negated** test proves what the test refutes and refutes what it proves:
   `!(x == null)` narrows as `x != null` does, `if (!(x != null)) { return …; }` leaves `x`
   present behind it, and a negation around `&&` or `||` follows from their own rules — where
   `!(a != null && b != null)` is false, both are present.
4. Narrowing belongs to the binding. An assignment to a `var` ends it: from there on the name
   has its declared type again. A module-level `var` and a place parameter (§2.3a) are not
   narrowed at all: a call — and for a place, a write through another name — may change them
   while the test holds. `if (let v = x)` (rule 5) reads one once.
5. `if (let v = e)` and `while (let v = e)` bind `v` to the value of the optional `e` when
   there is one, one level down, and take the branch only then.
6. A narrowed name is the value where it lies, not a copy of it: through a narrowed `var` of
   type `?S`, with `S` a struct, a `var` field of the struct is written in place
   ([§2.2](#22-fields-and-places)).
7. **Equality.** `a == b` on two `?T` is true when both hold nothing, or both hold a value and
   the values are equal through `T`'s own equality ([05 §12](05-interfaces.md) rule 5 — the
   scalars natively); `!=` is its negation. A `T` on one side coerces up to `?T` (§3.1): `x == 5`
   with `x: ?int` asks whether `x` holds a 5. A `T` without `Equatable` gives its optional no
   equality (`LYR-SEM0059`). There is **no ordering** on an optional: `<` and its siblings are
   refused (`LYR-SEM0003`), and `null` orders with nothing.

### 3.3 `??`, `!` and `?.`

1. `a ?? b` is the value of `a` when it holds one, **one level down**, and `b` otherwise. `b`
   is evaluated only when `a` holds nothing. The operator is right-associative. On a left side
   that is never `null` it is refused (`LYR-SEM0005`).
2. `a ??= b` assigns `b` to `a` when `a` holds nothing, and evaluates `b` only then.
3. `x!` is the value of `x`, one level down, and **panics** with `LYR-RT0004` when `x` holds
   nothing ([13 §1.4](13-abi.md)). On a value that is never `null` — a name proven present
   (§3.2), or a value whose type is not optional — the `!` does nothing: `x!` is the value of
   `x` (the value and not the place `x`: nothing is written through it), and the `!` draws a
   warning (`LYR-SEM0240`, the lint `useless-unwrap`) whose fix removes it. On an expression of a bare type parameter there is no `!` (§3.2 rule 2): an instantiation
   may bind the parameter to an optional, so it is refused (`LYR-SEM0005`).
4. `a?.m` reads the member `m` of the value of `a` when there is one, and is `null` otherwise.
   Chains **flatten**: the result is an optional of the member's type, and when the member's
   type is itself an optional, it is that type — `a?.b?.c` can be absent in one way only and
   is a `?C`, not a `??C`. `a?.f(args)` calls the method under the same rule and evaluates the
   arguments only when `a` holds a value. `a?.f` without a call is the closure bound to that
   value ([§8.4](#84-functions-and-methods-as-values)), so a `?fn(…)`.
5. Nothing is assigned through `?.`: `a?.f = v` is refused (`LYR-SEM0019`). Narrow first.

### 3.4 Equality and hashing

1. An optional is `Equatable` and `Hashable` where its value's type is (N2a): `null` equals only
   `null`, and a `?int` is a set's element. It is `Debug` where its value's type is (M8c S16): its
   debug text is `null` or the value's own, with no wrapper — `{d:?}`, and
   `assertEq('7'.toDigit(10), 7)` names both sides. It is no `Display`: a hole asks for a value,
   and a `null` is tested first (`LYR-SEM0006`).

## 4. Enums

One of several variants, each with a payload or none
([01 V5, V6](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md),
[02 M13](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/02-wertmodell.md),
[03 T9](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).

**Conformance.** `conformance/cases/03-types/`.

### 4.1 Variants and payloads

1. An `enum` declares its **variants**, each of which is a **unit** variant (`Red`), a
   **tuple** variant with positional payload (`Num(int)`, `Tagged(string, Point)`) or a
   **struct** variant with named fields (`Rect { w: int, h: int }`). One enum may mix the
   three forms. After the variants, separated by `;`, an enum declares methods, `mut fn`
   included, as a struct does ([§2.3](#23-methods-and-mut-fn)), and constants, `static let`,
   which are the enum's under its name as a struct's are
   ([04 §1](04-modules.md) rule 2): `Level.fallback`. The `;` is what ends the variants — a
   member where the next variant's name is expected is refused (`LYR-PAR0057`).
2. A value of the enum is exactly one variant with that variant's payload. A unit variant is
   written by its name, `Signal.Red`; a tuple variant is called, `Shape.Num(3)`; a struct
   variant is built with the initializer, `Shape.Rect { w = 1, h = 2 }`, under the rules of
   [§2.4](#24-construction): a payload's field may write a default, checked against its type with
   the enum's parameters in scope, and an initializer that leaves the field out takes it (the
   sweep after M10, X2). A variant is not a type: `Num` names no type, and a payload is
   read by a pattern ([09](09-patterns.md)) and in no other way.
3. An enum is a **value** ([§2.1](#21-values-and-references)): stored inline, copied by a
   binding, an assignment, an argument and a return, without identity. `this` in a method is
   the caller's value; a `mut fn` replaces it whole with `this = value`
   ([§2.3](#23-methods-and-mut-fn)), which is how a method moves a value to another variant.
4. A value type cannot hold itself: an enum whose payload holds the enum by value — directly,
   through a struct, a tuple or an optional — is refused (`LYR-SEM0056`); the diagnostic
   names the cycle. A recursive payload lies behind a reference: `Box<T>` of `std.core`, a
   class of one's own, or an array. `enum Tree { Leaf(int), Node(Box<Tree>, Box<Tree>) }`.
5. *(Informative.)* An enum occupies a tag and the union of its payloads, inline. An optional
   of an enum is the enum with a tag no variant has ([§3.1](#31-the-type)).

### 4.2 The enum the position names

1. **`.Red`** is the member `Red` of the enum the position expects, the enum unnamed: a unit
   variant as it stands, the callee of `.Num(3)`, the head of `.Rect { w = 1, h = 2 }`. The
   position expects an enum where a value of one is required: an initializer with a written
   type, an assignment, an argument, a return, an arm under a context type, a field of an
   initializer, a default, and either side of `==` and `!=` when the other side has the enum
   type. An expected `?E` names `E`: `let o: ?Signal = .Green` is a present optional. An argument
   expects its parameter's type; where that is a type parameter, the type argument written for it
   — `show<Signal>(.Red)` —, and a type parameter the inference is still to bind expects none.
2. Where the position expects no particular type, or a type that is not an enum, the form is
   refused (`LYR-SEM0113`), and the diagnostic says to name the enum. The qualified form
   `Signal.Red` stands everywhere, whatever the position expects.
3. In a pattern the same form tests the variant ([09 §2](09-patterns.md)); a bare name never
   does.

## 5. Arrays, views and inline arrays

Elements in a row: behind a reference, through a view, or as a value
([01 V10](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md),
[03 T13, T14](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md),
[10 C2, C7, N8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/10-stdlib.md)).

**Conformance.** `conformance/cases/03-types/`.

### 5.1 `T[]`

1. `T[]` is an **object** of a fixed length holding its elements inline and contiguous — a
   struct element lies in the array, not behind it — reached through a **reference**
   ([§2.1](#21-values-and-references)): a binding, an assignment, an argument and a return share
   the one array. The length is a property of the value, not of the type.
2. `[a, b, c]` builds an array of its elements; `[]` takes its element type from the position —
   an array's, or a view's, where an array stands as a view of itself (§5.2 rule 4):
   `take([])` for `take(s: Slice<uint8>)`. A position that gives none — the target of an index or
   a member, `[].length()`; an operand of `+`; a hole of an f-string — refuses it
   (`LYR-SEM0060`).
   Where a **`FromArrayLiteral<T>`** of `std.core` is expected at a coercion site
   ([§1.3](#13-widening)), through an optional as every coercion (§3.1),
   the literal is that type's `fromLiteral` of a fresh `T[]` of its elements, each checked
   against `T` ([10 K4](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/10-stdlib.md)):
   `let s: Set<int> = [1, 2, 2];` is a set of two, `let m: Map<string, int> = [("a", 1)];` a
   map — there is no map literal — and `[]` takes `T` from the type. A literal inside such a
   literal is checked against `T` in turn. A type of the program's own is one as the
   library's are; a type that is not one refuses the literal (`LYR-SEM0001`).
   `[x] * n` builds an array of `n` elements each a copy of `x` — a value copied, a string
   shared — and panics with `LYR-RT0007` when `n` is negative; `xs * n` is the only order.
   `xs + ys` builds a new array of the elements of both ([10 C7](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/10-stdlib.md));
   so does a view plus a view, `xs[1..] + ys[..]`, through std.core's `Add` on `Slice<T>`.
   An element that is or holds an object — a class, an array, a view, a function value, an
   interface value, directly or inside a struct, an enum, a tuple, an optional or an inline
   array — is repeated by **`clone`** ([05 §14](05-interfaces.md)), never shared into every slot:
   its type conforms to `Clone`, or the repetition is refused with `arrayOf` as the way out
   (`LYR-SEM0136`). A string is shared; nobody can tell. In a generic body an element whose type
   a type parameter or an associated type decides counts as one that holds an object: `[x] * n`
   with `x: T` repeats by `clone` under `T :: [Clone]` and is refused without it, whatever the
   instances are — the body is checked once ([§9](#9-generics); M8a S16).
3. `xs.length()` is the length, a **call** with its parentheses like every length in the
   language ([10 N8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/10-stdlib.md));
   the bare name is refused (`LYR-SEM0012`). The length and the index are the two primitives of
   an array; every other member is written in the standard library.
4. `xs[i]` is the element at `i`. The index is an **`int`**: a narrower integer widens to it as
   at any coercion site ([§1.3](#13-widening)), a `uint` or a `uint64` is converted with
   `as`, nothing else stands there (`LYR-SEM0007`). An index outside `0 ≤ i < length()`
   **panics** with `LYR-RT0003`, in every profile — a negative index like any other; there is
   no counting from the end by sign. An element is a place in the array, whatever holds the
   array ([§2.2](#22-fields-and-places)): `xs[i] = v` and `xs[i].f = v` write the array
   through a `let` as through a `var`.
5. **`^n`** inside the brackets counts from the end: `xs[^1]` is the last element, `xs[^n]`
   stands for `xs[xs.length() - n]` with `xs` evaluated once. It is sugar for that
   subtraction and nothing more — no type, no value of its own: outside `[…]`, or as a part
   of a larger index expression, it is refused (`LYR-SEM0114`). `^0` as an index panics as
   `length()` does; as the end of a range (§5.2) it is the length.

### 5.2 `Slice<T>`

1. `Slice<T>` is a **view** of the elements of an array — a pointer into them and a length,
   a value of two words that is copied by a binding and **shares the elements**: what is
   written through a view is written in the array, and what is written in the array is seen
   through every view of it. `Slice` is a primitive of `std.core`, visible without an import.
2. `xs[a..b]` is the view of the elements from `a` up to but not including `b`; `xs[a..=b]`
   includes `b`; `xs[..b]`, `xs[a..]` and `xs[..]` leave the start, the end or both open.
   The bounds are indices as in §5.1, `^n` among them, and satisfy `0 ≤ a ≤ b ≤ length()`
   or the expression **panics** with `LYR-RT0003`, in every profile; `xs[n..n]` is the empty
   view, `xs[length()..]` too.
3. A view is indexed, measured and counted from the end as the array is (§5.1), its elements
   are places in the array, `v[a..b]` is a view of the same array, and an array pattern
   matches it ([09 §2](09-patterns.md)).
4. At a coercion site an array stands where a view of its element type is expected and gives a
   view of itself, whole; a view never stands where an array is expected (`LYR-SEM0001`). A
   **receiver** is such a site for the members written on `Slice<T>` (design 03 A2): where the
   array's own blocks give no member of the name, `xs.m()` is the view's member, called on a view
   of all of `xs`, its constraints checked as for the view (`LYR-SEM0134`); a blanket member
   comes after it ([05 §13](05-interfaces.md) rule 7). The library writes such a member once.
   An array literal at such a site checks its elements against the view's element type, as
   against an array's (§5.1): `take([1, 2])` with `take(s: Slice<uint8>)` builds a `uint8[]`
   and passes a view of it.
5. There is no lifetime: the array lives as long as any view of it does, and a view kept in an
   object or returned from a function is as good as one in a local ([01 L1](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md)).
6. `StringView`, the view of a string's bytes, is written with the strings ([12](12-stdlib.md)).
7. **A type that gives a view of itself** conforms to `AsSlice<T>` of `std.core`, whose
   `asSlice()` is a `Slice<T>` of its elements; `List<T>` does. On such a value `x[a..b]` is
   `x.asSlice()[a..b]`, rule 2 over the view, its bounds and `^n` the view's — a view of the
   elements, which a write through it writes (design 03 "Review 2026-10-09" S6). Its `x[i]` stays
   its own `Index`: a second conformance for ranges would be two `index` of one arity (04 D4).
   A range on a value of any other type has no view to take (`LYR-SEM0007`).

### 5.2a Edition 5.4: views that write, and borrowed views

The rules of this section hold for the files of a package of `edition = "5.4"` ([15 §1](15-project.md)).
Edition 5 takes `Slice<mut T>` and `keep` in the same places and holds neither.

**Views that write.**

1. A `Slice<T>` only reads; a view whose elements are written is a `Slice<mut T>`. A `T[]` stands where
   either is expected. A `Slice<mut T>` stands where a `Slice<T>` is expected, never the other way round
   (`LYR-SEM0247`).
2. Writing an element through a `Slice<T>`, calling a method of `Slice<mut T>` on it and handing it on
   where a `Slice<mut T>` is expected are refused (`LYR-SEM0247`); handing it to C as a `*mut` is
   refused (`LYR-SEM0156`).
3. Inside a type that carries a view — a function type, an interface method's signature, a type's
   arguments — the two are alike on both sides or the conversion is refused (`LYR-SEM0247`).
4. A `Slice<T>` in the signature of a package of edition 5 counts as one that writes for code of
   edition 5.4, since that package says no more.

**Borrowed views.**

5. A view a function is handed in a parameter is **borrowed** for the length of the call, unless the
   parameter says `keep`. A borrowed view is not kept in a field of a class, an element of an array, a
   variable of the module, an interface value or a `keep` parameter (`LYR-SEM0246`). A struct, tuple,
   enum, optional or closure is as borrowed as what it holds. A class, an array and a string are never
   borrowed, and neither is a value of an `extern "C" fn` type, which captures nothing. A value of a type
   parameter may be a view. A lambda's parameters are borrowed like a function's; a lambda is borrowed
   for what it captures.
6. `keep` stands before a parameter's name, in a function type (`fn(keep Slice<int>) -> void`) and at a
   lambda's parameter; after the return type, before `throws`, `keep this` says the receiver is kept and
   `keep T` or `keep I.Item` that values of that type are, which the call then holds.
7. A method keeps no more than the signature of the interface it answers says, and a function that keeps
   does not stand where a function type says it does not (`LYR-SEM0246`); one that keeps less does.

### 5.3 `T[N]`

1. `T[N]` is a **value** of exactly `N` elements, `N` a positive decimal literal or the name of a
   constant (rule 7), laid out
   inline where it lies — in a local, in a struct, in an object, in an element of an array —
   with the size and the identity of a struct ([§2.1](#21-values-and-references)): a binding,
   an assignment, an argument and a return **copy** it. The length is part of the type:
   `int[3]` and `int[4]` are two types, and neither stands for `int[]` nor `int[]` for
   them. `T[N][M]` is an inline array of inline arrays; `T[N][]` is an array of inline arrays.
2. It is built from a literal of exactly `N` elements, or from `[x] * n` whose count is fixed
   when the program is compiled and equals `N`, where a `T[N]` is expected: a number, a `const`
   or `+ - * /` over them, and for a length that is a value parameter
   ([§9.5](#95-value-parameters)) that parameter by itself. Another length is refused
   (`LYR-SEM0228`); a count that is not fixed makes a `T[]`. The count's arithmetic is that of its
   types: one that leaves its type on the way, where the program would panic, is refused
   (`LYR-SEM0244`).
3. It is indexed, measured and counted from the end as an array is (§5.1), with the same
   check. An element is a place when the array is one — a `var` local, a `var` field of a
   place, an element of an array — as a field of a struct is ([§2.2](#22-fields-and-places));
   a `let` freezes it (`LYR-SEM0019`).
4. A view of an inline array (§5.2) is taken where the array lies in the **heap** — a field of
   an object, an element of an array or of a view, a struct inside those — never of a local,
   a parameter, or a field of a struct local, whose frame may end before the view
   (`LYR-SEM0115`); such an array is copied or passed whole. A value type cannot hold itself
   through an inline array ([§4.1](#41-variants-and-payloads)).
5. An array pattern of the one length covers the type ([09 §3](09-patterns.md)).
6. An inline array has **`length()`, `isEmpty()` and `toArray()`** wherever it lies (the review's
   M4-2); `toArray()` is a new `T[]` holding copies of its elements. Where it lies in the heap
   (rule 4) it has the **members of a view** too, called on a view of all of it, as an array has
   them (§5.2 rule 4): `board.cells.contains(x)`, and `board.cells.sort()` sorts the array
   itself. Where it lies in a frame no view of it exists,
   and such a member is refused where it is called, with the way out — a copy,
   `xs.toArray().contains(x)` (`LYR-SEM0115`). An extend block does not target an inline array
   (`LYR-SEM0047`): a member written on `Slice<T>` is the one that reaches it.
7. **Equality and hashing.** `T[N]` is `Equatable` where `T` is, and `==` compares the two
   element by element; it is `Hashable` where `T` is, and `hash` writes its elements into the
   hasher in order — nothing after them, as the length is the type's (design 10 C8). Wherever it
   lies: `d == sha256(x)`, and a `uint8[16]` is a key of a `Map`. An element type that is
   neither leaves the array neither (`LYR-SEM0059` for `==`).
8. **Text.** `T[N]` is `Debug` and `Display` where `T` is `Debug`, as an array is
   ([12 §Arrays and views](12-stdlib.md#arrays-and-views)): `[1, 2, 3]`, each element in its debug text, the display text
   the same — `{x.toBytesLE()}`, and a width pads it. Wherever it lies: `names.show()` on an array
   in a frame is its own member, not a view's (M8c S16).
7. A **length may name a constant** ([11 §2.1](11-metaprogramming.md#21-const)): `int[size]`,
   `int[Frame.size]`. The name means what it means in an expression at that place: a nearer name
   that is no constant is refused (`LYR-SEM0244`). The type is the one the number gives — `int[size]` with `size` of 4 is
   `int[4]`. A constant of a module or a type may be computed by anything its evaluation allows
   ([11 §2.1](11-metaprogramming.md#21-const) rule 1); one declared in a block names a length only
   where its value is written as a number, as `-`, `+`, `-`, `*`, `/`, `%`, `<<` or `>>` over
   numbers and other constants, or as another constant's name. A constant whose value depends on a
   length that names it — directly, through the functions it calls, or through other constants —
   is a circle (`LYR-SEM0242`), and the error names it. A name that is no constant and a value
   that is no positive integer are refused (`LYR-SEM0244`). The brackets hold one number or one
   name, no computation.

## 6. Tuples

Positional elements in one value
([03 T16](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md),
[01 V11](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md)).

**Conformance.** `conformance/cases/03-types/`.

1. `(A, B)` and on, from two elements — there is no tuple of one and no empty tuple (`void`
   stays what it is) — is a **value** of positional elements laid out inline where it lies,
   copied like a struct ([§2.1](#21-values-and-references)); it has no identity. `(1, "a")`
   builds one. Its elements are not written; the tuple is replaced whole.
2. `t.0`, `t.1`, … read the elements by position; a position the tuple does not have is refused
   (`LYR-SEM0012`).
3. A written type may **label** its elements: `(x: int, y: int)`, and `p.x` reads `p.0`. A
   label is a name for the reader and no part of the type: `(x: int, y: int)` and `(int, int)`
   are **one type**, a value of either stands where the other is expected, and the label is
   seen through the type of the binding it was written on, not through another's. A label
   twice in one type is refused.
4. A tuple is taken apart by a pattern ([09 §2](09-patterns.md)) and by `let (a, b) = t;`.
   Equality, hashing and display: rule 6.
5. A tuple **literal** takes the types the position expects of its elements (T8): where a tuple
   of its length is expected — a binding with a type, an assignment, an argument, a return, a
   field — each element stands where its element type is expected, as a binding's value does:
   `return (0, null);` for a `(int, ?int)`, `(1, [])` for a `(int, int[])`, `(.Red, 1)` for a
   `(Color, int)`. An element that does not fit is the element's error (`LYR-SEM0001`). A tuple
   that is no literal is one value of its type and is converted by nothing: an `(int, int)` is
   no `(int, ?int)`.
6. A tuple of **two to eight** elements is `Equatable`, `Hashable`, `Debug` and `Display` where
   each of its elements is (04 D7, T16; the audit of 2026-10-07 found none built): `==` compares
   the elements in order, `hash` feeds them in order, `{t:?}` writes `(1, "x")` and `{t}`
   `(1, x)` — so `(1.5, 2) == (1.5, 2)` holds and `(int, string)` is a set's element. std.core
   gives them through blocks, each under its own condition ([05 §13](05-interfaces.md) rule 6); a
   longer tuple has none of them.

## 7. Ranges

The values `a..b` and `a..=b`
([03 T13 A3](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).

**Conformance.** `conformance/cases/03-types/`.

1. `a..b` is a value of `Range<T>` and `a..=b` of `RangeInclusive<T>`, structs of `std.core`
   holding their bounds as `start` and `end`; `T` is the bounds' one type, a number type or
   `char` — two characters bound a range of characters, `'a'..='z'`; other bounds are refused
   (`LYR-SEM0003`). The
   open forms `a..`, `..b` and `..` are the structs `RangeFrom<T>`, `RangeTo<T>` and
   `RangeFull` and are written inside `[…]` only, where they take a view ([§5.2](#52-slicet)).
2. In a **`for` head**, `for (i in a..b)` and `for (i in a..=b)` with the range written there
   are the counted loop: no value is built, and `for (i in ..b)` is refused. A range held in
   a binding is walked as an `Iterator` ([05](05-interfaces.md)), and so is a range of
   characters in a head: its walk passes over the surrogates ([12](12-stdlib.md) §Iteration).
3. A range is an ordinary value everywhere else: bound, stored in a field or an array, passed
   and returned. A range is not an integer (`LYR-SEM0001`).

## 8. Function values

Functions as values, and the lambdas that make them
([03 T17](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md),
[01 V8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md),
[02 M8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/02-wertmodell.md),
[08 Y11, F6, F8, F9](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)).

**Conformance.** `conformance/cases/03-types/`.

### 8.1 The type

1. `fn(A, B) -> R` is the type of a function value taking `A` and `B` and answering `R`;
   `fn() -> void` takes nothing and answers nothing; `fn(A) -> R throws E` may throw, its set part
   of the type ([06 §8](06-errors.md#8-function-values-that-throw)). A free function, a lambda and
   a method bound to its object are values of it alike (V8): what a value of the type is made of is
   not observable. The type has no variance: `fn(int) -> int` and `fn(int8) -> int` are two types.
   That a value throwing less fits a type throwing more is a coercion of its own (06 §8 rule 3), not
   a variance.
2. A value of a function type is **called** with `f(a, b)`; it is copied by a binding, held in
   a field, an array or an optional, passed and returned. Two function values are not compared.
3. *(Informative.)* A function value is a pointer to the code and the environment it runs in,
   two words; a function without an environment costs no allocation.

### 8.2 Lambdas

1. A lambda is written in **three forms** (Y11 F1): parenthesized, `(n: int): int => n + 1`,
   with the types and the return type as written or, when the position expects a function
   type, taken from it (F11); bare, `x => x * 3`, one parameter, its type from the position;
   trailing, `xs.map { it * 2 }` — a block after a call's parentheses, or after the callee
   alone, is the call's **last argument**, its one parameter the implicit `it`, or none when
   the position expects a function of none.
2. A trailing block may name its parameters before `=>`: `fold(xs, 0) { acc, x => acc + x }`,
   `{ (k, v) => v }` with a pattern (F2), `{ &n => n += 1; }` with a place
   ([§2.3a](#23a-place-parameters) rule 5a). The body is then the rest of the block.
3. The body is an expression or a block; a block's last expression without `;` is its value
   (F3). An empty block is a body of no statements, a trailing one too: `labelled("row") { }`,
   `() => { }`. `return` leaves the lambda, never the enclosing function; `break` and `continue`
   belong to loops inside the lambda (F5) — but in a lambda an inline function's call sets in
   place ([§8.5](#85-inline-functions)).
4. Without a position that expects a function type, the parameters of a bare or trailing
   lambda have no type and are refused (`LYR-SEM0045`); the parenthesized form writes them.
5. **A brace after a name alone** is an initializer's ([§2.4](#24-construction)) or a trailing
   block's, and what it holds says which
   ([08 Y4](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)). An
   initializer holds nothing, or begins `name = value` followed by a `,` or the closing brace,
   or is a **list of names** ([§2.4](#24-construction) rule 4), `{ x, y }`, `{ x, y = 0 }`,
   that no `=>` ends — the names before a `=>` are a trailing block's parameters,
   `{ acc, x => … }`. **One name alone**, `S { v }`, is the shorthand initializer where `S`
   names a struct, a class or a struct variant — a type takes no trailing block, its factory is
   called with parentheses — and a trailing block's everywhere else, `run { v }`; after type
   arguments, `Box<int> { v }`, it is an initializer.
   Anything else is a block — and a block may begin with an assignment: a **`;` behind that
   first value** makes it a statement, `run { total = 5; }`. An assigning block without its `;`
   therefore reads as an initializer of the name before it, and is refused where that name is
   no type (`LYR-SEM0011`). An initializer begins no statement — its value would be dropped
   (`LYR-PAR0055`) — and a call with a trailing block does.

### 8.3 Captures

1. A lambda uses the bindings of the scopes around it. A captured **`let`** — a parameter
   included — lies in the closure as a **copy** taken when the lambda is made, which nothing
   can tell from the original since it cannot change; a captured **`var`** lies in a **box**
   the closure and the enclosing scope share, from its declaration on: what either side writes,
   the other reads (M8).
2. A loop binding is fresh per pass: the closures of `for (i in 0..3) { fs = fs + [() => i]; }`
   answer 0, 1 and 2 (M8 C1).
3. `this` of a class is captured as the shared reference; `this` of a struct as a copy of the
   value (M8 C2).

### 8.4 Functions and methods as values

1. A **free function** named without a call is a value of its type; a **static function**
   named through its type, `Point.new`, likewise (F10). A function of another module is a value
   by every name that reaches it ([04 §4](04-modules.md)): the name a selective import binds —
   its own, or another, `import app.util { twice as double }` —, the module's, `util.twice`,
   and those of a module that passes it on. A module's binding that holds a function value is
   called by the name an import gives it, as the function is. A generic function is not a value
   until instantiated ([§9.4](#94-instantiated-functions-as-values)).
2. `obj.method` without a call is a closure **bound** to `obj` (F10): it holds the object — a
   class shared, a struct copied at the binding — and calls the method on it; its type is the
   method's without the receiver. It is called like any function value, and a call through it
   on a struct's copy changes the copy. Every instance method is one, whatever reaches it — a
   type's own, a block's, an interface's through its value or a type parameter, a generic type's
   on an instance, a coroutine's own ([10 §1](10-concurrency.md) rule 5) —, and a call through
   the value runs what a call on `obj` runs. A method that
   only a call can bind is no value ([§9.4](#94-instantiated-functions-as-values) rule 3).
3. `arrayOf(n, f)` of `std.core` builds an array of `n` elements, the element at `i` the value
   of `f(i)` — fresh elements each, where `[x] * n` copies one ([§5.1](#51-t)).

### 8.5 Inline functions

1. **`inline fn`** ([08 F6](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)) declares a function whose body is **set in place** at every
   call: a free function, a type's method or static, a block's, an enum's. The words stand
   `[static] inline [mut] fn`; `inline static` is refused (`LYR-PAR0032`). The call is a call as
   any other ([08 §1](08-expressions.md#1-calls)): its arguments are evaluated first, left to
   right, each once, its type arguments are bound as a generic call binds them, and the body's
   `return` gives the call's value. It has no frame of its own and is nothing to point at, and
   what runs in the body stands at the call: a panic in it names the call's line in the trace
   (M9a S12b; `assert`'s does), a lambda set in place its own.
2. A **lambda literal** at one of its function parameters is set in place where the body calls the
   parameter — no closure is made. Its `return` leaves the function that **wrote** it, through the
   body's `defer`s; its `break` and `continue` reach that function's loops and never the body's;
   what it throws leaves through the body. A block gives its value as its last expression
   (`LYR-SEM0046` where a value is wanted and none stands). So
   `xs.iter().forEach { if (it > limit) { return it; } }` leaves the function that wrote it. A
   function **value** at the parameter — a binding, a function's name — is called as any value is.
3. A function parameter of an inline function is **called**, or passed on as the argument of
   another inline function's function parameter, which sets the same lambda in place there; kept,
   returned, captured or passed to anything else it is refused (`LYR-SEM0181`).
4. An inline function that reaches itself through calls of inline functions is refused at the
   call that closes the cycle (`LYR-SEM0182`): setting it in place would not end. An inline
   function is called and is **no value** (`LYR-SEM0183`).
5. What a body set in place cannot hold is refused at the declaration (`LYR-SEM0184`): an
   **interface's** member — it is called through its conformer's table —, a function **without
   a body**, a **`mut fn`** — its receiver would be the caller's place —, a **place parameter**
   ([§2.3a](#23a-place-parameters)), a body that **yields** — a coroutine's body runs where it is
   pulled, not where it is called.
6. *(Informative.)* Kotlin's `inline fun` is the model: a lambda set in place is code of the
   caller, which the C compiler sees whole. `std.core`'s `forEach` is inline
   ([12 §Iteration](12-stdlib.md)).

### 8.6 Local functions

1. A **local `fn`** ([08 F8](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)) in a block is a **named closure**,
   `fn fact(n: int): int { return if (n <= 1) 1 else n * fact(n - 1); }`. It binds its name as a
   `let` binds one ([07 §4](07-statements.md#4-bindings)) — from its statement on, once in its
   scope — and the name is in its own body: it calls itself. It captures as a lambda does
   ([§8.3](#83-captures)), a `var` it writes in the box the scope shares; it is a value of its
   function type, its `throws` included; its `return`, `break` and `continue` are its own.
2. A closure is **one function** ([08 F9](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/08-syntax.md)): a local `fn` takes no type parameters, and its
   parameters take no default and no variadic rest (`LYR-PAR0060`).

## 9. Generics

Type parameters, their inference, and what an instance is
([03 T5–T8, T17, T18](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md),
[01 C3](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/01-laufzeit.md)).

**Conformance.** `conformance/cases/03-types/`.

### 9.1 Type parameters and instances

1. A function, a struct, a class, an enum, an interface and a type alias ([§10](#10-aliases))
   may declare **type parameters**,
   `fn ident<T>(x: T): T`, `struct Pair<A, B> { … }`; a parameter may carry **constraints**,
   `<T :: Show & Eq<T>>`, the interfaces an argument must satisfy ([05](05-interfaces.md)) — one also
   without the brackets, `<T :: Show>`, where a `,` after it begins the next parameter. Only an
   interface bounds a parameter, and each bound is written once — `From<int>` and `From<string>`
   are two (`LYR-SEM0078`, as in a conformance list).
   Inside the declaration a value of type `T` has the members its constraints give it and no
   others (T18): the body is checked once, at the declaration, not per instance.
2. An **instance** names the arguments: `Pair<int, string>`, `ident<int>`. Two argument lists
   that differ are two types with no relation between them (T3): nothing coerces
   `Pair<int, string>` to `Pair<int8, string>`, and a `T[]` at `T = int8` is an `int8[]`, laid
   out as one. An instance is an instance of **one declaration**: what else carries the name —
   the module's function beside a type's static, the statics of two types, two of a name that
   differ in their count ([08 §1.2](08-expressions.md#12-one-name-several-counts)) — is another
   function under the same arguments too. `Small.make<int>`, `Tiny.make<int>` and `make<int>`
   are three.
3. The number of arguments is the number of parameters (`LYR-SEM0026`); an argument that does
   not satisfy its parameter's constraints is refused (`LYR-SEM0028`), written or inferred
   alike. A **written** instance is checked where it is written — a parameter, a result, a
   field, an annotation —, once for the place: `fn f(s: Set<NoHash>)` is
   the signature's error, not first that of a call that builds the set. A block's target names
   the type with the block's own parameters, and those carry the type's constraints with them:
   `extend<I, E> MapIter<I, E>` is checked as `MapIter` is declared. A concrete argument in a
   block's target is checked like any written instance: `extend Set<NoHash>` is refused, once, at
   the argument. An alias's right side is
   checked where the alias is used, with the use's arguments in place: `type Table<K> = Map<K, int>`
   asks nothing of `K`, and `Table<NoHash>` is the use's error; an alias without parameters names
   one type, and is checked where it is declared, once.
4. Every instance is compiled as code of its own — **monomorphization** —
   with `T` replaced throughout: an `int8` field takes one byte, a call on a `T` is a direct
   call. The compiler collects the instances of a program and compiles each once (C3). The
   set must be **finite** (T19): a chain of instances, each body asking for the next, is refused
   at a depth of 128 (`LYR-SEM0197`), the message naming the chain by its first links and its
   last — `fn grow<T>(x: T, n: int)` that calls `grow(W<T> { v = x }, n - 1)` asks for
   `grow<W<T>>` at every level and is refused, whatever `n` is at run time; a program that asks
   for more than 500 000 instances is refused alike, whether they end or not.
   A type argument is bounded too, with the same code: it is written with at most 1000 types —
   `(int, Box<string>)` is four: the tuple, `int`, `Box` and `string` — and no type in it stands
   more than 200 deep. A type that doubles with every instance, `mk<(T, T)>`, passes the first
   long before the chain is 128 long.
5. A type parameter may carry a **default** (T18): `interface Add<Rhs = Self> { … }`,
   `class Map<K, V, H = DefaultHasher>`. A use that writes fewer arguments takes the defaults
   for the trailing ones, resolved where the type is declared — `Self` there is the conforming
   type, so `Vec2 :: [Add]` is `Vec2 :: [Add<Vec2>]`, and the constraint `T :: [Add]` is
   satisfied by either spelling.
6. A constraint may fix an **associated type** of its interface, `T :: [Iterator<Item = int>]`,
   and the declaration names one as a type path, `T.Item` ([05 §8](05-interfaces.md#8-associated-types)).
7. A type parameter may stand for **`void`** — a lambda that returns nothing binds it so,
   `run(() => { println("x"); })`. A value of type `void` is nothing: a parameter, a local, a
   field or an element of that type holds nothing, a `?void` holds only whether one was given,
   and a call of a function that returns nothing gives that value wherever one is expected —
   passed, stored, wrapped, returned. *(Informative: such a place costs one byte.)* Written,
   `void` is a type like any other — `?void`, `void[]` — but a **name** for its one value says
   nothing: a binding that holds a `void` and a parameter written with it are warned about
   (`LYR-SEM0173`; the review's M6-5). In generic code there is no warning: the binding is a
   `T`. `==` and `!=` on a `void` are refused (`LYR-SEM0003`): there is nothing to compare.
8. A **function's** type parameter that nothing in it names — no parameter, the result, the body
   — is warned about (`LYR-SEM0200`): no call can infer it. A **type's** is not (T18): a type
   may carry a parameter only its name uses, a **phantom** — `struct Id<T> { raw: int }` makes
   `Id<User>` and `Id<Order>` two types.
9. A type parameter may stand for a **set of thrown types** — what `throws E` binds where an
   argument throws several ([06 §8](06-errors.md#8-function-values-that-throw) rule 6), what a task
   throws ([10 §2](10-concurrency.md) rule 8), what a join of two differing types is
   ([12 §Iteration](12-stdlib.md)). The set is an argument as a type is and makes the instance,
   `Task<int> throws [A, B]`, `Result<int, [A, B]>` — in no order: `[A, B]` and `[B, A]` make one.
   Where the parameter stands in a set, its members stand there, and a type named twice is named
   once: `throws [E, TimedOut]` at `E = [A, B]` throws `A`, `B` and `TimedOut`, at `E = TimedOut`
   only `TimedOut` ([03 TM9](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).
   A set is thrown, not held: where the parameter is a value's type — a variable, a field, a
   payload, an element — the set stands as the root `Error`, and it satisfies a constraint as the
   root does. The `Err` of a `Result<int, [A, B]>` is an `Error`, and the instance is no `Debug`
   because `A` and `B` are. A set is written where a thrown type is
   ([02 §3](02-grammar.md#3-types), `TypeSet`), not as a type argument of its own.

### 9.2 Inference at a call

1. A call of a generic function may **omit** the type arguments: `ident(3)` is `ident<int>(3)`.
   Each argument's type binds the parameters that occur in the parameter type it is passed
   to, at any depth — `firstOf([1, 2])` binds `T = int` through `T[]` — and a lambda's type
   binds through `fn(T) -> U` once its own parameters are known from the position. A parameter
   a **fixation** names takes the answer of the parameter it constrains, as in a block
   ([05 §13](05-interfaces.md) rule 2): in `fn countOf<I :: [Iterator<Item = T>], T>(it: I)` the
   argument binds `I`, and `T` is `I`'s `Item`; a fixed structure, `Item = (K, V)`, binds what it
   names by matching. A plain value where `?U` is asked binds `U` with it, the widening an
   assignment makes: `orNone(3)` binds `U = int`, and a lambda whose body gives an `int` at
   `fn(string) -> ?U` is a `fn(string) -> ?int` — `mapNotNull((s) => try int.parse(s))`. `null`
   binds nothing. An **array literal** at a parameter that still holds a type parameter is
   checked after the other arguments, with the type they bound as its target (T8): in
   `assertEq(x.toBytesBE(), [2u8, 1u8])` the literal is a `uint8[2]`, and so it is in
   `assertEq([2u8, 1u8], x.toBytesBE())`; where they bind nothing, it binds as any argument.
2. What the arguments leave open, the **expected type** of the call's position binds (T8):
   `let xs: int[] = empty();`, `return empty();`, `count(empty())`. The arguments bind first
   and the position never overrides them: `let xs: int[] = ident("x");` is the assignment's
   error, not a different instance.
3. A parameter that occurs in no argument, in no fixation of a bound parameter's constraint, and
   not in the expected type is not inferred:
   `let xs = empty();` is refused (`LYR-SEM0060`), with the instruction to write it.
4. Type arguments may be **written**, `empty<int>()`, at a method as at a function:
   `it.collect<List<int>>()`, `s.parse<int>()` — without a `::` before them. Written ones bind
   before any argument, and an argument that does not fit them is the argument's error,
   `ident<int>("x")`; they meet their constraints with the parameters of the block the method
   stands in bound by its receiver (`collect`'s `C :: [FromIterator<I.Item>]` with `I` the
   receiver's iterator). After a member, `<` opens type arguments where a `(` follows its `>`;
   else it is a comparison. A
   **placeholder** `_` stands for one argument the inference fills (T8): `collect<_, string>(1, f)`
   writes `U` and infers `T`. A placeholder nothing determines is refused as in rule 3.
5. `_` stands only in a list of type arguments — of a call, of an initializer ([§9.3](#93-generic-types-in-an-initializer)),
   of an instantiated function ([§9.4](#94-instantiated-functions-as-values)). Anywhere else,
   `let p: Pair<_, int> = …` included, it is refused (`LYR-SEM0117`).
6. A **static function of a generic type**, a **variant that takes values** and a static of a
   generic block ([05 §13](05-interfaces.md)) may be called through the type's bare name —
   `Cell.of(3)`, `Opt.Some(7)`, `Map.new()` —, and the call binds the type's parameters as it
   binds its own (the review's M8a-2). For the type's parameters the **expected type comes
   first**, as for an initializer ([§9.3](#93-generic-types-in-an-initializer)): in
   `let a: Atomic<?int> = Atomic.new(1);` the `1` is checked as a `?int`; then the arguments
   bind what is open. A parameter neither determines is refused (`LYR-SEM0060`), with the form
   to write, `Cell<…>.none(…)`. Nothing else determines it — not a statement before, not a use
   behind. Without a call the bare name of a generic type names no member (`LYR-SEM0063`).

### 9.3 Generic types in an initializer

1. An initializer of a generic type takes its arguments from what is **written**,
   `Pair<int, string> { first = 1, second = "x" }`, else from the **context** — a binding with
   a type, an argument, a return, a field — `let p: Pair<int, string> = Pair { first = 1, second = "x" };`,
   else from its **field values**, each binding the parameters in its field's type as an
   argument binds a call's ([§9.2](#92-inference-at-a-call); the review's M8a-2):
   `Pair { first = 1, second = "x" }` is a `Pair<int, string>`. The context comes before the
   values — `let c: Cell<?int> = Cell { v = 3 };` is a `Cell<?int>`. A parameter no field value
   determines is refused (`LYR-SEM0060`), with the form to write.
2. A written list may hold placeholders: `Pair<_, string> { first = 3, second = "x" }`. A
   placeholder is filled from the context when the position names an instance, else from the
   **field values**, each checked with as much of its field's type as is known; a value that
   fixes no type of its own (`[]`, `null`) fills nothing (`LYR-SEM0060`).

### 9.4 Instantiated functions as values

1. A generic function with its arguments written, `ident<int>`, is a **value** of the
   instance's type, `fn(int) -> int` (T17): held, passed and called like any function value
   ([§8](#8-function-values)). A static method through its type likewise, `Counter.make<bool>`,
   and through an instance of a generic type, `Pair<int>.of`;
   an instance method through its type is no value (`LYR-SEM0055`) — it becomes one through
   its object, `obj.method` ([§8.4](#84-functions-and-methods-as-values)).
2. A placeholder in the list is filled from the **function type the position expects**:
   `let s: fn(string) -> string = ident<_>;`, `apply(ident<_>, 4)` with `apply(f: fn(int) -> int, …)`.
   Where the position expects no function type, or one still holding an open parameter of
   its own, the argument is written.
3. The bare name of a generic function is no value (`LYR-SEM0052`): a function value is
   monomorphic. Nor is a generic method named through its object or its type, `c.convert`,
   `Counter.make` — through its object also with its arguments written, `c.convert<int>` —,
   nor a block's member with a parameter only a call binds
   ([05 §13](05-interfaces.md) rule 9), `m.into` — also where the position names a function
   type: nothing but a call binds them. A lambda that calls it is the value,
   `() => m.into()`.
4. The arguments of the value form follow [§9.1](#91-type-parameters-and-instances) rule 3 —
   their number, also for a function that is not generic (`plain<int>`), and their
   constraints.

### 9.5 Value parameters

*Since 5.3.0.*

1. `const N: int` in a list of type parameters declares a **value parameter**: the argument is a
   number, not a type. `const` is that word only before a name in such a list. The type is `int`;
   a value parameter has no constraint and no default (`LYR-SEM0245`).
2. Its **argument** is an integer literal without a suffix, the name of a `const`
   ([11 §2.1](11-metaprogramming.md)) or a value parameter of the surrounding declaration,
   written where a type argument stands: `Vec<float32, 8>`, `zeros<width>()`. A call and an
   initializer infer it where they leave it out: from an argument's generic type, from the
   length of an inline array, `T[N]`, and by counting the elements of an array literal. A value
   where a type is taken, and a type where a value is taken, are errors (`LYR-SEM0245`).
3. Inside the declaration `N` is a value of type `int`, and `T[N]` is the inline array of `N`
   elements. `N` is no type. A parameter that is the length of an inline array takes a positive
   number, and so does one whose value is handed on to such a parameter, through any number of
   declarations and modules. The error is said where the number or the constant is written
   (`LYR-SEM0245`).
4. Two instances are the same instance where their values are equal, however the argument is
   written: `Ring<4>` and `Ring<four>` with `const four = 4` are one type.

## 10. Aliases

A **type alias** names a type ([03 T15](https://github.com/lyriclang/lyric/blob/main/design/v5/spec/03-typsystem.md)).

1. `type Name = T;` names `T`: the alias and `T` are one type — a value of either is a value of the
   other —, and the alias is as visible as its word says ([04](04-modules.md)).
2. **`opaque type` is refused** (`LYR-SEM0175`; the audit of 2026-10-07 found it taken in silence).
   A struct of one field takes its place: it has the layout of its field (03 T15), and its
   conformances, `with` and the field reach what an opaque type reached through `as` twice.
3. An alias may take **type parameters**, `type Pair<T> = (T, T);` (03 T15; N2b): a use names
   the arguments, and `Pair<int>` is `(int, int)`. They follow [§9.1](#91-type-parameters-and-instances)
   — as many as the alias has parameters (`LYR-SEM0026`), a default for the trailing ones, the
   constraints checked at the use (`LYR-SEM0028`). An alias has no associated type of its own,
   so a named argument fixes nothing (`LYR-SEM0128`). An alias defined through itself is
   refused (`LYR-SEM0064`); `Pair<Pair<int>>` is none — the argument is expanded first.
