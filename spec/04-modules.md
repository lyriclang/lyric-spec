# 4. Modules

**Base.** Lyric 5.0 [§4](https://github.com/lyriclang/lyric-spec/blob/38ea610e6fcfa76dc7222b442a30c3e44eb4a00e/spec/04-modules.md) applies, with the deviations below.

**Status.** The modules of one root written (S5a, S5a2): a program of files below the entry's
folder, the three forms of import and `pub import`, `private` on declarations and members, the
bindings of an imported module, the names a module sees, a type through its module, the
prelude's names hidden, the entry's `fn main`. The manifest, its dependencies and the rights
from imports come with S5b–S5e — until then the design documents decide.

## Written (S5a, the modules of one root)

1. **The root** ([07 Path](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md); Lyric 5 §2 rule 1). A program is
   its entry script and the modules its imports reach. Without a manifest the entry's folder is
   the root, without a prefix: `import a.b` names the file `a/b.lyrs` below it, and that module's
   path is `a.b`. An import of a module no such file provides is refused (`LYS-RES0003`). A
   folder is a namespace and no module; `a.lyrs` beside `a/` is a module of its own. A path
   names its file **exactly**, case included, on every platform (Lyric 5 §2 rule 4): `import
   Util` does not find `util.lyrs`, also where the file system would (`LYS-RES0003`). With a
   manifest Lyric 5's path rule holds instead ([15](15-project.md) rule 2).
2. **A file is one module** (Lyric 5 §2 rule 5). A module several others import is read once,
   and its bindings exist once. Imports form no cycle: one that does is refused, and the error
   names the modules on it (`LYS-RES0005`).
3. **Only the entry runs its statements** ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md); Lyric 5 §1 rules 1–2).
   An imported module's `let`s and `var`s are its **bindings**: they are filled before the
   entry's code runs, a module's before those of every module that imports it, in the order
   they stand within it. Its other statements do not run, and each is warned
   (`LYS-SEM0905`, Script's own: a Lyric 5 module holds no statement).
4. **A declaration is its module's** (Lyric 5 §2 rule 9): two modules may declare one name, and
   the two are two declarations; two types of one name stay two types — a value of one is no
   value of the other, `is` included.
5. **Visibility** ([02 V](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md); Lyric 5 §3 rules 1–3). A declaration
   without a word is seen beyond its file — Script's default; Lyric 5's is `internal` —, as one
   with `pub` or `internal` is; `private` keeps it to its file. A `private` function is named by
   its own module alone: an import of it and a call through its module are refused
   (`LYS-RES0009`). A module's binding, its outermost `let` or `var` (rule 3), takes the words as
   a declaration does (Lyric 5 §3 rule 1, `pub let`): a `private` one is read and written by its
   own module alone, a pattern's names each (S7i3a). Another module reads a binding through the
   module's name, `util.count`, and writes a `var` only through a selective import, `import util
   { count }`: a write through the module's name is refused (`LYS-SEM0019`), as Lyric 5 refuses it
   (lyriclang/lyric#705; S7k3). A word before any other statement is refused (`LYS-PAR0053`).
6. **Imports** (Lyric 5 §4 rules 1–2). An import takes one of three forms: **selective**,
   `import a.b { f, T }`, binds the names it lists, an item **renamed** with `as` under its new
   name alone; **qualified**, `import a.b`, binds the module under its last segment, `b.f()`;
   **aliased**, `import a.b as m`, under another name. There is no import of everything. A name
   the module neither declares nor passes on is refused (`LYS-RES0004`). **`pub import`**
   passes on what it binds: imported from the module that passes it on, or named through it. A
   module sees what it declares, what it imports and the prelude — the entry's names no more
   than another module's (`LYS-SEM0002`).
7. **A name is bound once in a module** (Lyric 5 `LYR-RES0001`). An import of a name the module
   declares itself, or a second import of one name, is refused (`LYS-RES0001`); the
   declaration keeps its name.
8. **An unused import** (Lyric 5 §4 rule 3) is warned, in every form (`LYS-SEM0072`), in the
   order the imports stand; a `pub import` is used by passing its names on. An import refused
   already (rules 5–7) is not also warned.
9. **A diagnostic names its file**: what is wrong in an imported module is reported at that
   module's file, line and column.

## Written (S5a2, types through modules, the prelude, the entry)

10. **A type through its module** (Lyric 5 §3 rule 3). A module's type is named through the
    module's name wherever a type stands — `let p: util.Point`, generic with its arguments
    `util.Box<int>` —, built with its initializer `util.Point { x = 1, y = 2 }`, its variants
    `util.Shape.Rect { … }` and `util.Shape.Dot`, its constants and static functions
    `util.Counter.start()`. A `private` type is refused there as a `private` function is
    (`LYS-RES0009`).
11. **Private members** (Lyric 5 §3 rules 6–7). A field or method without a word is seen where its
    type is — Script's default (rule 5) —; a `private` one is named — read, written, called,
    matched in a pattern — in its type's file alone (`LYS-RES0009`). A type with a field a module
    may not name is built in no such module: its initializer and a copy with `with` are refused
    there (`LYS-RES0009`); a function of its own module builds it.
12. **A name hides the prelude's** (Lyric 5 §4 rule 5). A name a module declares or imports that
    the prelude also gives — `Exception`, `println`, `assert` — is the module's own there, and
    warned (`LYS-SEM0153`); the prelude's own code keeps its own, and an error is still an
    `Error` of the prelude.
13. **A builtin type's name** — `int`, `string`, `bool` … — is no top-level declaration's: a type,
    a function or a module's binding (Lyric 5 §4 rule 6, `LYS-RES0011`).
14. **A name is not also a submodule** (Lyric 5 §4 rule 7). The module `a.b` does not declare or
    import a name `x` beside the file `a/b/x.lyrs`, whether or not anything imports that module
    (`LYS-RES0012`). The entry is the root: the modules beside it are no submodules of it.
15. **`fn main`** ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md), V1 M7; Lyric 5 §2 rules 7–8). An entry
    without statements — its `let`s and `var`s are bindings, not statements — and with `fn main`
    runs `main` after its bindings; `fn main(): int` gives the exit code. Statements and
    `fn main` both are two entries (`LYS-SEM0906`, Script's own). The entry's `main` takes no
    parameters and returns `void` or `int` (`LYS-SEM0021`). A `main` of an imported module is an
    ordinary function.

## Decided (SC, statements and `main`)

Rules of the milestone SC, written before the toolchain has them (decided 2026-12-10); each gets its cases with the slice that builds it, and its diagnostic codes are named there.

16. **Statements, then `main`** ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md), changed 2026-12-10; [15 C1](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). This
    replaces rule 15's second and third sentence: an entry that holds statements and `fn main`
    runs its bindings and statements first and `main` after them; `LYS-SEM0906` is retired. The
    entry's `main` returns `void` or `int`, and it may take parameters — those of
    [§14](14-cli.md) rule 5, another type refused (`LYS-SEM0021`). Embedded, a `main` is an
    ordinary function. Built (SCh).
17. **Grouped imports, imports in a block, `self.`** (Lyric 5.0 §4 rules 1 and 1b, §2 rule 1;
    SC0d). A list may hold paths, and paths lists of their own, `import std { io { println }, fs
    as f, math.abs, self }`: a leaf is the module its whole path names, else a name of the module
    before its last segment, `self` the module before the list; each is bound, warned and refused
    as an import of its own, at the leaf (`LYS-RES0003`, `LYS-RES0004`). An `import` may stand in
    a block: what it binds holds from there to the block's end, over what the module and the
    blocks around bind, a local of an outer block included; a local and an import of one name in
    one block are refused at the second (`LYS-RES0001`), as is `pub` before it (`LYS-PAR0053`). Its module is loaded,
    initialized and asked a right for as one imported at the top ([§17](17-host.md) rule 1).
    `self.` stands for the name of the file's own package; a file of no package has none
    (`LYS-RES0003`).
18. **The reach of a block** (Lyric 5.0 §3 rule 9a, §4 rules 1b, 3 and 5; SC0g). The functions of
    an `extend` block without a conformance are there in the modules that import the block's
    module — in any form, directly or through a chain of `pub import`s, for a block alone where
    the import stands in one —, in its own, and everywhere where the prelude names the module,
    `std.iter`. Elsewhere the type has no such member (`LYS-SEM0012`, naming the module). A block
    in the type's own module is no exception: what is to travel with a type stands in its body,
    as `Json`'s and `Output`'s members do. A conformance and the members of its block hold in the
    whole program, and so do a block's constants. A generic function finds what its own module
    sees, whoever calls it. Where the blocks of two modules, neither seeing the other, both reach
    a call and add its name at a count the call takes, the call is refused (`LYS-SEM0235`); one
    against the type's own member, and two a module sees where they are written, are refused
    there (`LYS-SEM0121`). A qualified import whose block is called is used; a selective one of
    which no name is used is warned even so, and the message says what keeps the block.

## Deviations

- A module's statements are its `main`; only the entry module runs them ([07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)).
- Without a manifest the entry script's folder is the root, without prefix ([07 Path](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)).
- Public by default, `private` per file; `pub` and `internal` accepted; the prelude adds `print`, `println`, `eprintln`, `readLine`, `args`, `exit`; global initializers may throw ([02 V](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md), [07](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)).

**Conformance.** `conformance/cases/04-modules/` (`since: 1.0.0`), a case of several files a
folder with its entry, `main.lyrs` ([the format](../conformance/README.md)); the forms one by one
in the toolchain's own tests (`tests/modules.lyr`).
