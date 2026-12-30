# 2. Grammar

**Base.** Lyric 5.0 [§2](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/02-grammar.md) applies, with the deviations below; the
forms of expressions and statements are Lyric 5's
([§7](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/07-statements.md),
[§8](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/08-expressions.md)) — the precedence table, comparisons
and ranges that do not chain, a `-` that belongs to the number right after it.

Source of the decisions: [09 NL, Ret, Cmp, Y2, Y7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md),
[02 L](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md),
[07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md).

## Deviations

### D1. Statement ends

1. A statement ends at a line end token ([§1](01-lexical.md) D1), at `;`, or before the `}` or
   the end of the file that closes it. Anything else after a whole statement is refused
   (`LYS-PAR0001`).
2. Where a body follows a header — after `if (…)`, `while (…)`, `for (…)`, `else`, a function's
   signature, a type's name — line ends before its `{` are whitespace.

### D2. A module is declarations and statements

1. A module is a sequence of **items**: declarations (`fn`, `struct`, `class`, `enum`,
   `type Name = T`) and statements, in any order; its statements are the script's code
   ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). A visibility word stands before a declaration
   or a module's binding, its outermost `let` or `var` ([04](04-modules.md) rule 5), only
   (`LYS-PAR0053`).
2. A function's body is a block, or **`= expression`** after the signature: `fn twice(x: int) =
   x * 2` (09 Ret).

### D3. Members end at line ends

1. The fields of a struct or a class, the variants of an enum and the fields of an initializer
   end at `,` or at a line end (09 Y2). Two fields on one line without `,` are refused
   (`LYS-PAR0029`); a variant is a name with its payload, `(…)` or `{…}`, if it has one
   ([03](03-types.md) rule 10), and anything else after it but `,` or a line end is refused
   (`LYS-PAR0001`) — a value after `=`, which Lyric 5 takes in its grammar, is one.
2. An enum's methods follow its variants without `;`: a method starts with its words. An enum
   holds no field (`LYS-PAR0901`).

### D4. Initializers

1. A name that begins with a capital letter, followed by `{`, opens an **initializer**:
   `Point { x = 1, y = 2 }`, `Point { x, y }`; after any other name the brace is a block's.
   Lyric 5 tells the two apart by what ends the first value, `;` or `,`; a line end ends both
   here, so the form of the name decides.

### D5. Collection literals

1. `[a, b]` is a list, `["a": 1, "b": 2]` a map, `[:]` the empty map, `[]` the empty list
   ([02 L](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)). An entry of a map without `:` is refused (`LYS-PAR0902`).

### D6. Bounds and codes

1. The parser refuses what reaches past its bounds (`LYS-PAR0045`), and no text a script or a
   host writes ends the run that compiles it: every program compiles or is told why not. Two
   bounds, each with a floor every implementation takes:
   - **nesting** — expressions, blocks, prefix operators, types, patterns, import lists and the
     holes of an f-string within one another: at least **128** levels, Lyric 5's floor;
   - **a chain** — what reads as a list and makes a tree as deep as it is long: `a + b + …`,
     `a.b().c()…`, `a ?? b ?? …`, `x = y = …`, a link of an `else if` chain, the `[]` of `T[][]`:
     at least **1000** links. Chains within one another count together along the path.
   The reference toolchain takes 128 levels and 2000 links, and reports at the level or the link
   too many. What no bound of the text names — declarations that lead one into the next, further
   than the compiler carries — is refused with the same code. A **function** — the statements
   outside every function are one — may be too long for the instructions it is made of: it is
   refused (`LYS-SEM0943`), never compiled to something else. Every implementation takes literals
   of 10000 elements together in one function; the reference toolchain refuses a jump or a
   constant past the 65536th, which a longer literal reaches beside other code, not in a function
   of its own.
2. A code means what Lyric 5's `LYR-PAR` code of the same number means; Lyric-Script's own
   codes start at 0900 (§16). `LYS-PAR0900` is a digit beyond its literal's
   base (`0b12`).

### D7. The forms of Lyric 5 that are none here

1. A form of Lyric 5 that means the same is taken: `;`, `throws`, `try`, `pub`, `internal`, `fn main`,
   `List<T>`, `mut fn` on a class's method, `StringView` ([09 Cmp](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)).
2. One that has no meaning here is refused once, by what it is, with what to write instead
   (`LYS-PAR0920`): a place, `&x`, as a parameter or an argument; an inline array, `T[N]`; `comptime`;
   `quote`, `macro` and a macro's call, `name!(…)`; `inline fn`; `extern "C"`; `module;`; an attribute
   as a value, `@name`; a `throws` after a parameter's type.
3. A name of Lyric 5's that Script has not — `Slice`, `Ptr`, `Box`, `Thread`, `Mutex`, `RwLock`, `Once`,
   `Atomic…`, `unsafe`, and an attribute before a declaration, `@Test`, `@When`, that no type in scope
   is named and the compiler's list ([11](11-metaprogramming.md) rules 1 and 2) lacks — is the unknown name's own error (`LYS-SEM0011`,
   `LYS-SEM0002`) with such a hint.
   A script may declare it.

**Conformance.** `conformance/cases/02-grammar/` (`since: 1.0.0`).
