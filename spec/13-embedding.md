# 13. Embedding

**Base.** None — this chapter replaces Lyric 5's chapter 13.

**Status.** The instance, loading and the values at the boundary written (S8a), waiting (S8d), the
host's modules (S8f2), their handles (S8f3a), structs and errors (S8f3b), callbacks (S8f3c) and
isolation (S8g1), maps at the boundary (S8g2), threads (S8g3), the C ABI (S8h) and reload (S9f2) — until then the design documents decide.

## Written (S8a, the instance)

1. **The instance** ([01 S9, S11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). A host loads a script into an **instance**: its
   top-level bindings, tasks and timers live from its `init` to its `close`. `init` runs the top
   level once; then `call` runs a function of the script, as the first task of that call, against
   the same bindings. A task the call leaves waiting — detached, or on a timer — stays in the
   instance and goes on in its next call. **After a panic of the script the instance takes calls
   as before**: the call's frames are gone, its bindings are as the panic left them. The budget's
   end leaves the instance suspended, and an `exit` of the script ends it: neither takes a call. A
   call before `init`, a second `init`, or a call on an instance that takes none is the host's
   mistake, not a result.
2. **Loading** ([01 S1, S10](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A host's VM loads a script from its **source**, under a name its
   diagnostics carry and its own imports are found by: compiled — or read from the host's cache
   directory, keyed by the source and the toolchain, a script with warnings not kept — and its
   rights checked against those the host gives, as rule 1 of chapter 17 checks them for a run. A
   source with errors, or rights not given, loads no instance; the host gets the diagnostics as
   values, each with its code, message, file, line and column, and the rights with their imports
   — nothing is printed. Bytecode the host compiled itself loads with **`loadTrusted`**: not
   compiled and not checked, its rights checked as a source's; bytecode of another format or
   toolchain does not load. **The terminal** is the host's: a load has an option **`terminal`**,
   off unless the host sets it, without which `TermSession.enter()` of `std.term` is `IoError`
   `Unsupported` ([12 rule 52](12-stdlib.md); S10h). The command line gives it. A host that does
   closes its instance, which restores the terminal. The C ABI has no such option yet: a host of
   C's gives no terminal.
3. **Values at the boundary** ([01 S11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [11 Emb](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A host calls the **public functions of the
   script's top level** that are not generic, by name — not a `private` or `internal` one, not a
   method, not the top level itself. What crosses is `int`, `float`, `bool`, `char`, `string`,
   lists of them, and maps by `int`, `char`, `bool` or `string` whose values cross (S8g2), as
   the host's values: a copy, never a reference into the instance. A map crosses with its entries in its
   order; a map the host gives the script holds a key once. A function
   whose parameter or result is of another type, an argument of another type, or another count
   of arguments, is the host's mistake. A call ends as one of: its **value**; an **error** that
   left every frame, with its type's name, message, causes and frames; a **panic**, with its
   code, message and frames; **suspended** by the budget; **aborted**; **stale**; or the script's
   **exit** with its code. Which functions a host may call, with their types, travels with the
   bytecode.
4. **Waiting** ([07 Wait, N6](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md); S8d). A call waits for what its tasks wait for —
   a timer, a native's end, a channel — until it ends: the host's thread is the instance's
   meanwhile. A host that must not stall **starts** a call instead: what is ready runs, then the
   host gets the call's end or *waiting* back, and **steps** it again later, each step running what
   became ready and never waiting. An instance with a started call takes only steps and an abort.
   A started call the budget halts steps on only with a new budget, as a `resume` gives one
   ([§17 rule 3](17-host.md)).
5. **Modules of the host** ([01 S2](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [11 Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md); S8f2). A host registers a **module of its own**
   under a name: Lyric-Script source that declares functions **without a body** — no type
   parameters, no `throws`, their parameters and result values of the boundary (rule 3) — and
   nothing else (`LYS-SEM0930`); it is checked when it is registered, its errors the host's. A
   script imports it as **`import host.<name>`**, and calls its functions as its own; a module the
   host did not register is no module (`LYS-RES0003`) — the command line registers none. A function
   asks for a **right** with `@Requires("name")` (`LYS-SEM0931` for a name that is none: lowercase
   letters, digits and `-`, a letter first); an import asks for the rights of what it names, a whole
   module's import for all of its functions', checked as rule 1 of chapter 17 checks a module of the
   standard library's — a right named as a class of it is that class. The host gives each function
   its **implementation** by name; a script that imports a module whose functions lack one does not
   load. What an implementation cannot do, or a value of another type than its function declares,
   is a panic of the script (`LYS-RT0900`); the instance takes calls after it as after any panic.
   A host of Lyric 5's may write such a module as the static methods of a struct marked
   `@ScriptApi("<name>")` (S8i): their declarations — with `@Requires` where a method carries it —
   are the module, and each method is its function's implementation; an error it throws is the
   function's failure. Its types are those of rule 3 but structs and handles.
6. **Handles** (S8f3a; [11 Hst, V3](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A module of the host may declare a **class without
   fields**, type parameters, conformances or constants, whose methods — `static` ones too — have no
   body (`LYS-SEM0930` otherwise): a **handle**. Its value is a number the host gave, under the
   class's name; what it stands for the host holds, and the host's implementation of a method takes
   the receiver as its first argument. A handle is a value of the boundary (rule 3) in either
   direction. A script never builds one (`LYS-SEM0932`), and `==` on handles is refused as on any
   class that is neither `Identity` nor `Equatable` (`LYS-SEM0059`): what makes two the same is the
   host's to say. `@Requires` may stand on a method; an import that names the class asks for the
   rights of its methods.
7. **Structs and errors of the host** (S8f3b; [11 Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A module of the host may declare a
   **struct** whose fields are values of the boundary, without defaults, type parameters or
   constants (`LYS-SEM0930` otherwise); a script builds and reads it as its own, and it crosses the
   boundary as a copy, its fields in the order it declares them. Its one conformance may be
   `Error`: then it is an **error of the host**, its methods — `message()` among them — the host's
   to implement like a handle's. A function of the host declares what it throws by naming such
   errors in its `throws` (`LYS-SEM0930` for any other set, the bare form among them): that set is
   all it throws. An error the host gives that its function declares is thrown in the script at the
   call, and is caught and reported as any other; one it does not declare, and any other failure,
   is a panic (`LYS-RT0900`).
8. **Callbacks** (S8f3c; [11 Hst, Co](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A parameter of a function of the host
   may be of a function type whose parameters and result are values of the boundary; nowhere else
   does a function type cross (`LYS-SEM0930`). The host's function gets the script's function value
   as a **callback**, lent for as long as it runs. While it runs, the host calls the callback to its
   end, within the budget of the call it stands in, and nothing else of the instance runs: a
   callback that would wait, in which that budget ends, or that calls `exit`, ends in a panic
   (`LYS-RT0901`) the host gets as its result; the instance goes on, and the call halts for its
   budget after the host's function, which does not run again. A callback the host keeps it calls
   later through the instance as a call of its own, which may wait and which its own budget halts,
   until the host lets it go. While a call of an instance runs, the instance takes no other call.
9. **Isolation and determinism** (S8g1; [01 S8, S9](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). Every object belongs to the one
   instance that made it. What goes between instances, and between an instance and its host, is a
   value of the boundary — a copy —, a handle — the host's number —, or a callback, which only its
   own instance calls; a change in one instance is never seen in another. A host may give an
   instance a **seed** when it loads it: its hashes are then the same in every run on the same
   platform; without one they are the process's own. An instance without rights is deterministic
   in its values and, with a seed, its hashes; how its tasks interleave around a `sleep`, and a
   deadline, follow the wall clock. The instances of one VM share the code it compiled or
   decoded, never their state.
10. **Threads** (S8g3; [11 Thr](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). Instances of one VM run on threads of their own at
    the same time. An instance takes **one entry of the host's at a time** — `init`, a call, a
    started call's step, `resume`, a callback's call, its release, `abort` —, from whatever
    thread: a second while one runs, from another thread or from a function of the host the
    call runs, is the host's mistake. An instance goes to another thread only while it
    **rests**: no entry runs, and no native and no subscription to signals of its script waits.
    A VM's first load or compile seals it: it takes no module and no implementation after, and
    threads load from it at the same time.
11. **The C ABI** (S8h1; [11 Emb](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). `liblyric_script` and its header `lyric_script.h` give a
    host of C's what rules 1–4 give one of Lyric 5's: a VM, loading with rights and a seed, an
    instance's `init`, calls, started calls and their steps, `resume`, `abort`, whether it rests,
    and values to call with and read. What C holds is a **number**, never an address: a VM, an
    instance, a value or a call's result, until `lyrs_release` lets it go; 0 is never one. Every
    export answers a status: `LYR_OK`, or `LYR_ERROR` — a mistake of the host's, a load that gave
    no instance — with the error's type and message for `lyr_take_error`; a number of another
    kind, one released or one never given is such a mistake, never a crash. Text goes in as
    UTF-8 bytes with their count — a NUL among them is a character — and comes out copied into
    the host's buffer, the whole length answered. The runtime starts with `lyr_init` first.
    A **function of the host's in C** (S8h2; rule 5) is a function pointer with the host's
    `userdata`: it is given the number of its call and the numbers of its arguments, which go
    with the call, and answers the number of its value, which the VM takes, or 0 where it failed
    — a panic of the script's with the reason the host gave, or, where it threw an error its
    declaration names, that error. Through its call it calls the callbacks it was given and keeps
    them, a kept one under a number of the host's own. Bytecode the host compiled loads as rule 2
    says, from its bytes.
12. **Reload** (S9c, S9f1; [01 S7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A host replaces the script of an instance with a new source of
    it — `Vm.reload(inst, name, source, budget)` — as [§17 rules 7–14](17-host.md) say: the instance
    at rest, its tasks cancelled, the bindings and objects carried over by name and type. The source is
    compiled as a load compiles it (rule 2) and checked against the rights and the host's functions the
    instance was given. What a load would refuse is a `LoadError`, a `@Migrate` hook that cannot serve a
    `MigrateError`, and an instance that is not at rest an `InstanceMisuse` — each thrown before the
    instance is touched, so that it goes on, its tasks alive. The answer is the **reload**: whether the new
    version stands (`applied`), its report ([§17 rule 14](17-host.md)), the tasks the budget left standing
    (`abandoned`), and the `result` of the new top level, told as an `init`'s is (rule 3); a budget that
    halts the new top level suspends the instance, and `resume` goes on. A callback the host kept before
    the reload answers *stale* (rule 3) after it. In C, `lyrs_instance_reload(inst, name, source, budget,
    &reload)` takes the name and the source as `lyrs_vm_load` does and answers the number of a reload,
    which the readers take (rule 11): `lyrs_reload_applied`; `lyrs_reload_report`, the report's text,
    empty where there is nothing to report, copied as a value's text is; `lyrs_reload_abandoned`; and
    `lyrs_reload_result`, the number of a result, which the readers of results take. The mistakes above
    are `LYR_ERROR` with their message, the instance untouched; a number that is no instance, or no
    reload, is as any number of another kind. The exports are additions to the ABI: its version stays 1.

## Scope

- Replaces Lyric 5's chapter 13: the C ABI is not a language boundary of Lyric-Script. The Lyric 5 API and the C ABI of the VM, the host API as `.lyrs` declarations, native modules ([00 Z5](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/00-positionierung.md), [11 Emb, Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)).

**Conformance.** `conformance/cases/13-embedding/` (`since: 1.0.0`).
