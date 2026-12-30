# 7. Statements

**Base.** Lyric 5.0 [§7](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/07-statements.md) applies, with the deviations below.

## The core

1. **The script's code.** The statements of a module are its code, run in their order
   ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). Its outermost `let` and `var` are
   the module's bindings: every function of the module sees them. `return` outside a function is
   refused (`LYS-SEM0902`): a script ends at its end, or with `exit(n)`.
2. As in Lyric 5, an expression stands alone as a statement only where it does something — a
   call, an assignment, a loop (`LYS-SEM0022`).

## Definite assignment

3. **Definite assignment** is Lyric 5's (§1 rule 5): a `var x: T` without a value is read only
   where it is assigned on every way to the read (`LYS-SEM0018`). A branch that does not come
   out — it returns, breaks, continues or gives `never` — adds nothing to what follows; a `while`
   and a `for` may not run their block; a `loop` is assigned after it what each of its breaks
   has assigned; the right side of `&&`, `||` and `??`, the value of `??=` and the arguments
   after `?.` may not be evaluated, and what they assign does not count. A clause of a `try`
   may run after any part of its body: it knows assigned only what was before the `try`, and
   after the `try` a binding is assigned where the body and every clause assign it
   ([06](06-errors.md) rule 2). A `do … while` runs its block at least once: its condition knows
   what the block assigned, and after it a binding is assigned where the condition's way and every
   `break` assign it (rule 5). A `let` declared without a value is never written
   (`LYS-SEM0019`), as in Lyric 5.
4. **A global of the script takes its value where it is declared** (`LYS-SEM0903`): a function
   may run, and read it, before any statement of the script's code assigns it.

## Loops and jumps

5. **Loops and their labels** (Lyric 5 §1 rules 1–4). `loop { … }` is worth what its breaks give,
   `never` where nothing leaves it; a value leaves only a `loop` (`LYS-SEM0148`), all its breaks
   or none (`LYS-SEM0149`). **`do { … } while (c)`** runs its block, then the condition; a
   `continue` goes to the condition. A label names a loop — `outer: for (…)`, `outer: while`,
   `outer: do`, `outer: loop`, before a `loop` where a value stands too — and `break outer`,
   `break outer value` and `continue outer` leave or continue it from a loop nested in it. After
   `break` a name is the label where a loop around carries it, and the value's start otherwise.
   A jump to a label no loop around carries is refused (`LYS-SEM0101`) — a lambda's body is a
   function of its own —, a label repeating one around it too (`LYS-SEM0102`); a label nothing
   jumps to is warned about (`LYS-SEM0103`).

## The core collections

6. **`for` over a list** visits its elements in order from the first. The binding is fresh for
   each element — a closure keeps the element it saw —, and `break` and `continue` work as in
   every loop. A change of the list's length while the loop walks it — a push, a pop, an
   insert, a removal — makes the next step panic, `LYS-RT0016` (Lyric 5's `List` iterator);
   writing an element is no change.
7. **`for` over an Iterator or an Iterable** (Lyric 5 §2 rule 1). The prelude declares
   `interface Iterator { type Item; fn next(): ?Self.Item }` — without Lyric 5's error type
   ([05](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/05-abstraktion-und-fehler.md): every call may throw) — and `interface Iterable { type Iter :: [Iterator];
   fn iter(): Self.Iter }`. `for (x in e)` over an `Iterator` pulls `e.next()` until it gives
   `null`, `e` evaluated once; over an `Iterable` it pulls the iterator `e.iter()` gives. Where
   the iterator is a `Closeable` it is closed at every way out of the loop — its end, a `break`,
   a `return`, an error (05 E7). Over a value that is neither: `LYS-SEM0007`. A list, a range
   and a coroutine are walked as rules 6 and §10 say. Every iterator **collects** (Lyric 5
   §12): the prelude declares `interface FromIterator<T> { static fn fromIter<I ::
   [Iterator<Item = T>]>(it: I): Self }`, which every list is of its element, and the blanket
   block `extend<I :: [Iterator]> I { fn collect<C :: [FromIterator<I.Item>]>(): C }`;
   `it.collect()` pulls the values into the type the position expects, `let xs: string[] =
   words.iter().collect()`, or the one written, `it.collect<int[]>()` ([03](03-types.md) rule
   12) — a type of the program that is a `FromIterator` too. Every iterator is an `Iterable`
   whose `iter()` is itself, through the prelude's blanket block `extend<I :: [Iterator]> I ::
   [Iterable<Iter = I>]` ([05](05-interfaces.md) rule 12), as in Lyric 5.
8. **Ranges as values** (Lyric 5 12 §Iteration). `a..b` and `a..=b` outside a `for` head
   are values of the prelude's `struct Range<T> { start: T, end: T }` and `struct
   RangeInclusive<T>`, `T` the bounds' type — the one the position names, `let r: Range<float> =
   0..3`, else the first bound's. A range of `int` or `char` is an `Iterable`: `r.iter()` gives a
   new `RangeIter<T>` or `RangeInclusiveIter<T>` each time, which walks it from both ends — a range
   of characters its scalar values, the surrogates passed over; an inclusive range up to its type's
   last value ends there, no bound leaving the type. A range is a value that never changes
   ([02 T7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)), an `Iterable` and not, as Lyric 5's struct with `var` bounds is, an
   `Iterator`: `r.next()` is refused (`LYS-SEM0012`) and `r.iter()` walks it; an adapter on the range
   itself, `(0..n).map(f)`, answers a list ([§12](12-stdlib.md) rule 37). `for (x in a..b)` over
   `int` bounds stays the counted loop; over a range value, or bounds of `char`, it walks `iter()`'s iterator, so a range
   walked twice walks twice. A range of an ordered type contains its values, `x in r` (Lyric 5
   05 §12 rule 10): `2.5 in 1.0..3.0`. The protocol gains Lyric 5's `fn sizeHint(): (int, ?int)`
   on `Iterator`, by default `(0, null)`, and `interface DoubleEnded :: Iterator { fn nextBack():
   ?Self.Item }`; a list's iterator walks from both ends and says its size exactly.
9. **`for` takes its items apart** (Lyric 5 §2 rule 2). `for (P in e)` with a pattern `P`
   that cannot fail — a tuple, a field pattern over a struct, of names and `_` — binds its names
   from each item, fresh each time, `for ((k, v) in m)`, `for ((i, (a, b)) in
   xs.iter().enumerate())`, under a label too; a pattern that can fail is refused
   (`LYS-SEM0098`), as after `let` ([09](09-patterns.md) rule 2).

10. **A value block that does not come out** (Lyric 5 §3): where the statements of a value block always
    return, break or continue, it gives no value and is worth `never`, so it stands beside one that gives a value,
    `let x = if (c) { return 1 } else { 2 }`, and may end a lambda, with a `using` or a `defer` in it too.
11. **What stands after a statement that never comes out** (Lyric 5 §1 rule 5, §3.2 rule 3). A
    block does not fall through as soon as one of its statements does not come out: a `return`,
    `throw`, `break` or `continue`, a `loop` without a `break`, an `if` or a `match` whose every
    arm does not, a call that gives `never`. A function, a lambda and a coroutine so ended need no
    further `return` (`LYS-SEM0017`). What follows in the block is never run and is warned about
    once, at its first statement (`LYS-SEM0073`); it is checked like any other, and definite
    assignment reads nothing there.

## Writing a field of a struct

12. **`p.f = v` where `p` is a struct** is `p = p with { f = v }` ([03](03-types.md) rules 3 and
    13), and so are `p.f op= v`, `p.f ??= v`, `p.f++`, `p.f--` and their prefix forms, with what
    they give as of any place. `p` is a place that can be assigned: a `var` — local, captured or
    the module's —, a `var` field of an object, an element of a list or of a type that is an
    `Index` and an `IndexSet`, or a field of a struct that is such a place, to any depth:
    `a[i].pos.x = 1` is `a[i] = a[i] with { pos.x = 1 }`. Every part of the place — a list, an
    index, the object before the dot — is evaluated once, and the value after them. `=` reads `p`
    after the value, so what the value's evaluation wrote into another field of `p` stays; the
    others read it before, as they do the field, and so does `=` where `p` is an optional that a
    test has narrowed. Where `p` cannot be assigned it is refused
    (`LYS-SEM0019`): a `let`, a parameter, `this`, a `for` or a pattern's binding, a call's
    result, a field that is no `var` of an object, a tuple's element, a binding named through its
    module. A struct read as an optional — an element of a `Map` — has no field to write before it
    is known to be there (`LYS-SEM0012`).

**Conformance.** `conformance/cases/07-statements/` (`since: 1.0.0`).
