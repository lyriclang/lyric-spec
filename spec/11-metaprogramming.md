# 11. Metaprogramming and reflection

**Base.** Lyric 5.0 [§11](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/11-metaprogramming.md) applies, with the deviations below.

**Status.** The attributes' syntax and the compiler's closed list written (S8f1), `@Migrate` (S9f2), data attributes
(S10d), reflection over a program's own types and the functions of its modules, and the names of an enum's variants
(S10d). The list's other members come with S11 — until then the design documents decide.

## Written (S8f1, attributes)

1. **Attributes** ([09 At](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)). `@Name` or `@Name(args)` stands before a function, a
   type, an enum or an interface, in a body before a method (S8f3a) or a field, before a variant of
   an enum and before a named field of a variant (S10d), on its own line or before the declaration
   on the same, as many as it has; before anything else — a statement, an `import`, an `extend`, an
   alias, a constant of a type, the answer to an associated type — or at the end of a file it is
   `LYS-PAR0042`. An attribute is data (rule 2) or one of the compiler's closed list; a name that is
   neither is `LYS-SEM0011`. An argument of `@Requires` is a literal, a string without holes or a
   variant without a payload, or `LYS-SEM0066`; the same attribute twice on one declaration is
   `LYS-SEM0068`. The
   list's first member is `@Requires`, which belongs to a module of the host (chapter 13) and
   elsewhere is `LYS-SEM0065`. The second is `@Migrate` (S9e): the hook of a top-level `var` whose type a
   reload changes. It takes no argument and stands on a top-level function of one of the script's own modules,
   and anywhere else is `LYS-SEM0933`; its form, and what it does, are [§17 rule 11](17-host.md)'s
   (`LYS-SEM0934`–`0937`). The third is **`@NonExhaustive`** (Lyric 5 §11 rule 17; S14a): an enum
   that a later release may add variants to ([§9 rule 3](09-patterns.md)). It takes no argument
   (`LYS-SEM0094`) and stands on an `enum` alone, anywhere else `LYS-SEM0065`: Lyric 5 takes it on a
   sealed interface too.

## Written (S10d, data attributes)

2. **A data attribute** ([09 At](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)) is a struct that conforms to a
   target marker of `std.reflect`, an interface without members: `OnFunction` (a function at the
   top level), `OnType` (a struct, a class, an enum), `OnInterface`, `OnField` (a field of a struct
   or a class, a named field of a variant), `OnVariant`, and `OnAny` (each of these). The markers
   inherit nothing from each other; a struct may carry several. No marker is for a method or a
   parameter. `std.reflect` needs no right and is in a program only where it is imported.
3. **Its name** is a type's name where the attribute stands: with imports and their aliases, a
   `type` alias, `@web.Route` through a module, and visibility as for any type (`LYS-RES0009`).
   A struct in scope that is named `Requires` or `Migrate` is that struct, not the compiler's
   instruction; in a module of the host the two names are the compiler's.
4. **The forms.** `@Route { path = "/x", method = "GET" }` writes the struct's fields as an
   initializer does; `@Route("/x")` gives a value to the one field that has no default, and is
   `LYS-SEM0094` where the struct has none or several such fields, or the parentheses hold another
   number of values; a bare `@Route` leaves every field to its default. A `?T` field without a
   default has `null` as one. The fields are checked as a struct literal's are: `LYS-SEM0001`,
   `LYS-SEM0015`, `LYS-SEM0070`, `LYS-SEM0106`, and `LYS-RES0009` for a struct with a private field
   in another module.
5. **Refusals.** No marker admits the declaration, the struct has none, or the name is a type that
   is no struct or has type parameters: `LYS-SEM0065`, naming the markers the struct has and the one
   it would need. A data attribute on a generic declaration, or on a field or a variant of one, is as on any other:
   an argument is a constant and depends on no type parameter, and reflection shows it on every instance (Script's
   deviation from Lyric 5, which refuses it with `LYR-SEM0067`). One attribute type twice on a declaration, under one name or
   two: `LYS-SEM0068`.
6. **An argument is a constant**: a literal (a string without holes, `null`, `b"…"`, `re"…"`), a
   negated number, a list or a tuple of constants, a variant without a payload, or a top-level
   `let` whose value is a constant — of this module or an imported one, by any name a use of it
   could have. A `var`, a call, an operator, an initializer, a map literal, a `let` of a pattern, a
   `let` built from itself and anything else is `LYS-SEM0066`. Nothing runs to make one, so a
   literal that a literal protocol would build — a `Json` or a `Set` from a literal, a type of the
   program from a string — is `LYS-SEM0066` too. The value of a `let` is what its declaration
   writes: what a list it holds has taken since is not part of the attribute.
   Since each `let` stands for its value, one attribute's constants have at most 10000 parts — literals, lists,
   tuples, names — and go through at most 100 `let`s; more is `LYS-SEM0066`.
7. An attribute runs nothing and reaches nothing: a program with data attributes does what it does
   without them. Reflection reads them (rule 14).

## Written (S10d, reflection)

8. **A type at run time** ([09 Rf](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)) is a `TypeInfo` of `std.reflect`, which needs no right.
   `typeOf(x)` is the type the value has when it is asked: behind an interface or `Any` the value's own, and in a
   generic function the one the type parameter stands for there. `TypeInfo.of<T>()` is the type `T`, and without a
   type argument `LYS-SEM0014`. Two are equal where they are the same type with the same arguments, however each
   was reached; `show()` and `debug()` give the name.
9. **What it says.** `name` is the type as a script writes it, without a module: `int`, `int[]`, `?string`,
   `(int, string)`, `Map<string, int>`, `User`, `fn(int) -> string`. `module` is the path of the module that declares
   it, empty for the entry's own and for built-ins. `kind` is a `TypeKind`: `Struct`, `Class`, `Enum`, `Interface`,
   `List`, `Tuple`, `Optional`, `Function` or `Builtin`. `args()` are its type arguments — a list's element, an
   optional's value, a tuple's parts, a function type's parameters and, last, its result. What leads on to another
   type is read when it is asked for, so a recursive type ends.
10. **Fields.** `fields()`, and `reflect.fields(x)` for `typeOf(x).fields()`, are the fields of a struct or a class in
    the order declared; every other type has none. A field is there only where the place that called `typeOf`,
    `TypeInfo.of` or `reflect.fields` may name it — a `private` one in its own module, an `internal` one in its
    package —, and what is reached from that `TypeInfo` is seen from the same place. The containers of the library
    show none. A `Field` has `name`, `isVar`, `type()`, `get` and its attributes.
11. **`get(x)`** is what the field holds in `x`, as a `?Any`, `null` where it holds `null`; a tuple comes as one
    value, whose type is the tuple's. A value of another type, or of another variant, is a panic `LYS-RT0008` that
    names both. Reflection reads; nothing writes, builds or calls through it.
12. **Variants.** `variants()` are an enum's, in the order declared, and `variantOf(x)` the one `x` is, `null` where
    `x` is no value of the enum. A `Variant` has `name`, `fields()` — the payload, a field without a name called by
    its place, `"0"`, `"1"`, … — and its attributes.
13. **`conformances()`** are the interfaces the type conforms to, those declared and those the compiler gives, each
    once.
14. **Attributes.** `attributes()` of a type, a field or a variant are its data attributes in the order written, each
    a value of its struct, a field left out holding its default; `attribute<A>()` is the one of type `A`, `null`
    where there is none.
15. **A reload** ([§17 rule 11](17-host.md)) leaves a `TypeInfo`, a `Field` and a `Variant` as they were: they say
    what the type was. `get` reads a value of the new version's type of the same name where it has the field with the
    same name and type, and panics otherwise. `attributes()` answers from the running version — the type of the same
    module and name, the field or variant of the same name in it — and panics (`LYS-RT0007`) where that is gone, or
    where nothing in the new version asks for that type or module any more.
    A `TypeInfo` is `Equatable` and `Hashable`: equal ones hash alike.

## Written (S10d, names of enums and functions of a module)

16. **`e.name()`** of a value of any enum, the prelude's too, is the name of its variant, a `string`; no import is
    needed. It is a call on a value whose type is known to be an enum where it stands: a value of a type parameter
    has it only through an interface that gives `name`.
17. **`E.variants()` and `E.fromName(s)`** are members of an enum without type parameters none of whose variants
    holds a value: the variants as a new `E[]` in the order declared, and as a `?E` the variant whose name is exactly
    `s`, case included, `null` where there is none. On another enum both are `LYS-SEM0012`.
18. **The program's own member wins.** Where the enum has a member of the name — a method, a static function, a
    variant, one of an `extend` or a conformance block, or a default of an interface it conforms to — the name means
    that member, and rules 16 and 17 add nothing.
19. **A module at run time.** `reflect.module()` is the `ModuleInfo` of the module the call stands in, and
    `reflect.module("a.b")` that of a module the program loads, its path written there as an `import` writes it: a
    path of no such module, a text made while the program runs, and `reflect.module` with a path taken as a value are
    `LYS-SEM0940`. `path` is the module's path, empty for the entry. `functions()` are its top-level functions in the
    order declared, overloads each once; a `private` one is listed in its own module alone, an `internal` one in its
    package (rule 10). A module of the host lists the functions it declares. The types a module declares are not
    listed.
20. **A function.** A `Function` has `name`, `params()` (the parameters' names), its attributes (rule 14) and
    `type()`, its function type as a `?TypeInfo`. `value<F>()` is the function as a value where its type is exactly
    `F`, and `null` otherwise; `F` is a function type written there — or given by the position's type —, and any
    other type, a type parameter too, is `LYS-SEM0001`. A generic function is listed with its name and attributes;
    its `type()` and `value` are `null`.
21. **A reload** leaves a `ModuleInfo` and a `Function` as they were taken. `attributes()` answers as rule 15 says,
    and `value<F>()` gives the running version's function of the same name, parameters and type, `null` where there
    is none.

## Written (S11, tests)

24. **A test** is a function of the top level without type parameters, parameters and result that carries `@Test`,
    a data attribute of `std.test` (`import std.test { Test }`), with `skip: string = ""`, why it is not run, and
    `timeout: int = 60`, its seconds, 0 for none. On a generic function, one with parameters or with a result it is
    `LYS-SEM0941`; before a method it is `LYS-SEM0065` (rule 5). `lyric-script test` runs the tests of a file
    ([§14](14-cli.md) rule 10); a program that `run` starts is not changed by them.

## Deviations

- No `comptime`, no macros, no `inline fn` ([02 W](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)).
- A data attribute's argument is a constant as rule 6 names them, not a value computed while the program compiles
  (Lyric 5 [§11 rule 5](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/11-metaprogramming.md)): Script has no `comptime` ([02 W](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/02-leitbild.md)).
- A data attribute stands on a generic declaration too (rule 5); Lyric 5 refuses it.
- Fewer markers than Lyric 5's rule 4: none for a module, a method, a parameter, an alias or an `extend` block, no
  sets but `OnAny`, and no attributes before those declarations; the markers are in `std.reflect`, not in the prelude.
- Read-only reflection at run time; a module's function as a value of its written function type (`value<F>()`, rule
  20), since no `Any` holds a function value; data attributes readable at run time; the closed compiler-attribute list without `@When`, `@Export` and the inline hints ([09 Rf, At](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)).

**Conformance.** `conformance/cases/11-metaprogramming/` (`since: 1.0.0`).
