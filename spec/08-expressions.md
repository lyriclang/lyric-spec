# 8. Expressions

**Base.** Lyric 5.0 [§8](https://github.com/lyriclang/lyric-spec/blob/38ea610e6fcfa76dc7222b442a30c3e44eb4a00e/spec/08-expressions.md) applies, with the deviations below.

**Status.** The core written (S2); the rest a skeleton, written with the milestone that builds it — until then the design documents decide.

## Written (S2, the core)

1. **Mixed arithmetic.** An arithmetic operation or a comparison with an `int` and a `float`
   operand widens the `int`; `int / int` stays the integer division
   ([03 Mix](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md)). `+` joins two strings; it joins nothing else to a string
   (`LYS-SEM0003`) — an f-string does.
2. **`as`** converts between `int`, `float` and `char` alone (`LYS-SEM0006`).

## Written (S7, the core collections)

3. **Indexing a list** ([03 Index](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md)). `xs[i]` is the element at the `int`
   index `i`, counted from 0; `xs[i] = v` writes it, and `xs[i] op= v` reads and writes it with
   the list and the index evaluated once. An index below 0, or at the length or above, is a
   panic, `LYS-RT0003` (Lyric 5's), the list unchanged. `xs[a..b]` and `xs[a..=b]` are a
   **slice**: a new list of those elements ([03 S](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md)), a panic (`LYS-RT0003`) where the range is not
   within `0..=length()` or ends before it begins. In the brackets `^n` counts from the end —
   the length less `n`, `^1` the last element, `^0` past it — at an index, at a write and at an
   end of a range, the list evaluated once (Lyric 5 03 T14); a range may leave out its ends:
   `xs[a..]` is `xs[a..^0]`, `xs[..b]` is `xs[0..b]`, `xs[..]` the whole list. `^` counts from the
   end in a list's brackets, in those of a `Length` (rule 4), and as a bound of a string's range ([12](12-stdlib.md) rule
   8). Indexing a map is by its key (rule 5 there), a string by its bytes (rule 8 there).
4. **Indexing a type of one's own** (03 Index; Lyric 5 `Index<K>`, `IndexSet<K>`; S7c2). The
   prelude declares `interface Index<K> { type Output; fn index(k: K): Self.Output }` and
   `interface IndexSet<K> :: Index<K> { fn setIndex(k: K, v: Self.Output) }`. `x[k]` is
   `x.index(k)` where `x`'s type is an `Index` — on the type, through a constraint, through an
   interface value —, else `LYS-SEM0007`; `x[k] = v` is `x.setIndex(k, v)` where it is an
   `IndexSet`, else `LYS-SEM0019`; `x[k] op= v` reads and writes with `x` and `k` evaluated once.
   The place's element type is what the right side is written for, a map's value type too:
   `m[k] = []` and `m[k] = [:]` need no type of their own (SCk2b).
   `x[^n]` is `x.index(x.length() - n)`, and a write `x.setIndex(…)`, on a type that is an
   `Index<int>` and conforms to the prelude's `interface Length { fn length(): int }`, `x`
   evaluated once (Lyric 5.0 §5 §12 rule 9; SC0c). A list, a `Deque` and `Bytes` conform, a string
   does not. Without `Length`, or with an `Index` of another key, `^n` is `LYS-SEM0114`; in a
   range's bounds `^` is a list's, a string's and `Bytes`' alone (`LYS-SEM0007`).

5. **`++` and `--`** (Lyric 5 §6, §3 rules 2–3; S7c5c3) step an `int`'s place — a `var`, a field,
   an element of a list or of an `IndexSet` —: `x++` and `x--` are worth the old value, `++x` and
   `--x` the new; what leads to the place is evaluated once; a place that cannot be written is
   refused (`LYS-SEM0019`), one that holds no `int` too, a `float`
   included (`LYS-SEM0003`, Lyric 5.0's rule; `x += 1.0` is written).

## Written (SC0c, `if (let …)` as an expression)

5a. **`if (let P = e) a else b`** is an expression as `if (c) a else b` is (Lyric 5.0 §2 rule 1):
   the `else` is required (`LYS-PAR0036`), `e` is evaluated once, the names of `P` stand in `a`
   alone, and the branches unify as an `if`'s. A bare name takes the value of an optional. At the
   start of a statement it is the statement, as Lyric 5 §7 §3 rule 2 says.

## Written (S7e4a, variadic parameters)

6. **Variadic parameters** (Lyric 5 §8 §1.1 rule 1; S7e4a). `xs: T...` takes the remaining
   positional arguments as a `T[]`, the empty array where there are none; it stands last and has
   no default (`LYS-SEM0024`), takes no name in a call (`LYS-SEM0119`), and a local function's
   parameter is none (`LYS-PAR0060`). Each remaining argument is one element, an array too where
   `T` takes it. `xs...` spreads an array over the parameter — one spread, at it, alone in the rest
   (`LYS-SEM0166`), the array itself, no copy. A function value of a variadic function is a
   `fn(T[]) -> R`, called with the array.

## Decided (SC, the command literal)

Rules of the milestone SC, written before the toolchain has them (decided 2026-12-10); each gets its cases with the slice that builds it, and its diagnostic codes are named there.

7. **A command literal** ([15 C2](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md); [§1](01-lexical.md) D3a rule 3) starts the program
   its first word names with the other words as its arguments, waits for its end, and gives its
   standard output as a `string` without one last line end. No shell takes part: a word is one
   argument, whatever it holds.
   1. **Holes.** A hole that is a word of its own takes a `string`, any `Display` value — its
      text — or a `string[]`, each element an argument of its own, none for an empty list. A
      hole inside a word is a `string` or a `Display` value and joins the word; a `string[]`
      there is refused (`LYS-SEM0908`), between quotes too; a hole of another type is
      `LYS-SEM0907`, a list as the first word `LYS-SEM0909`.
   2. **Streams.** Where the literal's value is used, the child's output is taken and its error
      stream and input are the script's. Where the literal is a statement — its value used by
      nothing — all three streams are the script's. Embedded, the host says what the streams
      are; none unless it does. A statement is an expression statement that is the literal,
      under `try`, `try?` and `try!` too; the last expression of a block that gives a value
      is used. The output is read as UTF-8, a byte that is none becoming U+FFFD.
   3. **Failure.** A child that ends with another code than 0, or by a signal, throws
      `ProcessError { program, code: ?int, signal: ?Signal }` ([§12](12-stdlib.md) rule 40); a
      program that cannot be started throws the `IoError` that `Command.spawn` throws. The
      literal throws `Cancelled` as a wait does; the child is not ended by it (STATUS P54).
      `program` is the first word as written.
   4. **The right.** A module that holds a command literal asks for `process`, as an import of
      `std.process` does, with the line of the module's first literal as its place ([§17](17-host.md) rule 1);
      the report says `a command literal`, not an import.
   5. **The program** is found as `Command` finds it. On Windows that is through `PATH` and
      `PATHEXT`, the working directory not among them; a `.cmd` or `.bat` file runs through
      `cmd.exe /d /s /c`, its line — the file and each argument between double quotes —
      given in a variable of the environment that `cmd.exe` expands once, so `%`, `^`, `&`
      and `|` in an argument stay text. An argument with a `"` or a line end, and a line of
      more than 8000 characters, throws `IoError { kind = .InvalidInput }`. `Command` does
      the same. Built (SCf).

## Deviations (skeleton, written with later milestones)

- Mixed `int`/`float` arithmetic widens to `float`; `int / int` stays integer division; `as` only between `int`, `float` and `char`; no prefix `&`, no `comptime` ([03 Mix](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/03-werte-und-typen.md), [09](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)).

**Conformance.** `conformance/cases/08-expressions/` (`since: 1.0.0`).
