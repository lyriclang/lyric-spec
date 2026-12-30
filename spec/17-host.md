# 17. Host, sandbox and reload

**Base.** None — this chapter is Lyric-Script's own.

## Rights from imports

1. **Rights** ([01 S1, S4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [12 Rechte](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)). A module of the standard
   library that reaches outside the script belongs to a **class of rights** — `file`, `net`,
   `process`, `os` (the environment, signals), `clock` (rule 2), `native`; a
   program asks for the classes its imports reach, each with its import, and the module's
   bytecode carries them, so a cached module asks as the compiled one does. They are checked
   when the module is loaded, before anything runs: nothing is given unless the run gives it —
   `--allow file,net` names classes, `-A` gives every one (`LYS-CLI0007` for a word that is no
   class). Where stdin and stderr are a terminal, the run lists what it was not given, each with
   its import, and asks once; else every missing right is reported at once, with its import
   (`LYS-CAP0001`), exit 2. `check` asks for none. A script holds no rights of its own: not in
   its frontmatter, not in a manifest. The standard library's table: `std.fs` asks for `file`;
   `std.net` for `net`; `std.process` for `process`; `std.os` for `os`; `std.time` and
   `std.random.system` and `std.crypto.system` for `clock` (rule 2; [§12 rule 48](12-stdlib.md)); every other module of it for none, `std.random` among them; a module of it
   that imports another asks for nothing by that import (`std.process` imports `std.os`)
   ([§12 rule 18](12-stdlib.md)) — a module below a row counts as the row (`std.fs.glob` asks for
   `file`).

## Rights at a terminal

2. **The class `clock` and the trust list** ([01 S1, S4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md);
   [15 C8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)).
   1. **`clock`** is a class of its own: the clock and unseeded randomness. `std.time`,
      `std.random.system` and `std.crypto.system` ask for it; `os` keeps the environment, signals,
      the working directory and what names the machine. A run from the command line holds
      `clock` without being given it and never asks for it; an embedded instance holds it only
      where its host gives it. Determinism from the rights is unchanged.
   2. **Three answers.** The question at a terminal takes `j` (this run), `i` (always) and `N`.
      *Always* writes the script's canonical path with the classes asked for into the user's
      trust list — `trust.toml` in the user's configuration directory, `LYRIC_SCRIPT_CONFIG`
      where it is set.
   3. **A trusted script** — its own path in the list, or a folder above it — holds the
      classes of its entry and is not asked for them, with or without a terminal. For a class
      the entry does not have it is asked as any script is, for that class alone; without a
      terminal that is `LYS-CAP0001`. The entry is the path's, not the content's: a changed
      script stays trusted.
   4. **Own text.** The texts of `-e`, `--begin` and `--end` hold the classes they ask for
      ([§14](14-cli.md) rule 6). A script read from standard input holds what the run gives.
   5. **A command literal** asks for `process` ([§8](08-expressions.md) rule 7).
   6. **The list's shape.** A table per path, `[trust."C:/dir/tool.lyrs"]` with `classes =
      ["file", "os"]`; paths canonical with `/`, classes sorted. The directory is
      `LYRIC_SCRIPT_CONFIG`, else `%APPDATA%\lyric-script` on Windows and
      `$XDG_CONFIG_HOME/lyric-script` or `~/.config/lyric-script` elsewhere. Several entries
      that cover a script give it the classes of all. *Always* adds the classes asked for to
      an entry there is; classes the run was given by `--allow` are not written. The list is
      read only where a run lacks a right; a list that cannot be read ends that run
      (`LYS-CLI0010`, exit 2). `clock` is never written. An empty answer is `N`; `y` is `j`.

## The budget

3. **Fuel and deadline** ([01 S5a, S5b](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [07 N8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). A host gives each call of an
   instance ([§13 rule 1](13-embedding.md)) a budget: **fuel**, units a backward jump or a call
   spends one of and a heavy native its work ([§12 rules 17, 42](12-stdlib.md)), the same every
   time; a **deadline**, how long the call may take, which is not; either, both, or neither. The
   first to end halts the whole instance — every task of it, wherever it stands: at a backward jump,
   at a call, before a native, or in a wait, which does not outlast the deadline. A halted instance
   takes only a `resume` with a new budget, which goes on where it halted, as if it had not — the
   instruction it stood at runs then —, or an abort. What the fuel had left when it halted comes to
   what the `resume` gives: a native dearer than one grant gets through after some. A deadline does
   not change where the fuel halts.
4. **Abort** ([01 S5b](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). An abort ends an instance at once, halted or not: its tasks go,
   parked ones too, and no `defer` runs; the files and directories its script left open are closed,
   the child processes it started are killed, its subscriptions to signals end. The instance takes
   nothing after it.
5. **Memory** ([01 S6](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A call's budget may hold the **bytes it may allocate**, as the
   runtime counts them on the thread the instance runs on. Its end halts the call as fuel and the
   deadline do (rule 3), checked as often as the deadline is — at most a slice of fuel or one native
   beyond it; while the call waits for input or output, what the runtime allocates for that wait may
   count too. The host learns which of the three halted the call — **fuel**, **deadline** or
   **memory** —, and a `resume` gives a new budget. Apart from it, the host may set a **limit for the
   whole process**, the bytes the collector may hold for every instance together; beyond it an
   allocation fails the process.

## Scopes

6. **Scopes** ([01 S1, S3](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A grant of `file` or `net` may name a **scope** after `=`:
   `--allow file=./data`, `net=example.com:443`, several of them between commas, each kept; a scope
   on another class, or an empty one, is `LYS-CLI0007`. A class given whole beside its scopes is
   given whole; a trust entry (rule 2) does not widen a scope the run was given. Under scopes of
   `file` the script's file calls reach only what lies at or below one of them: the path a call
   names is resolved when the call is made — absolute, links followed, `..` gone; a file to be made
   counts where its directory is — and compared part by part, without case where the platform's file
   systems are (Windows, macOS). Removing and renaming act on the entry itself, so its own place
   counts beside what it leads to, where it is a link; a link that leads nowhere lies outside every
   scope. What lies outside is refused as the system refuses: an `IoError` of kind
   `PermissionDenied`, saying it lies outside the scopes this run was given. A temporary file or
   directory lies outside every scope. Scopes are checked when a call is made; the class is checked
   when the program is loaded (rule 1). Scopes bind the script's own calls, not a program it starts
   (`process`). A scope of `net`
   is `HOST` or `HOST:PORT`, the host a name or an IP address, an IPv6 address in brackets where a port
   follows (`[::1]:80`), the port 1 to 65535; another is `LYS-CLI0007`, and a host that gives it is refused when it
   loads. `TcpStream.connect`, `UdpSocket.sendTo` and both `bind`s are checked at the address they name, `resolve` at
   the name. An address lies in a scope whose host is that address, or whose host is a name that has resolved to it in
   this run — the names of the scopes resolved when an address is first checked, what `resolve` gives for them counting
   too —; a scope without a port counts for every port, one with a port for that port alone, so that `bind` at port 0
   needs a scope without one. `resolve` reaches a name a scope names, compared without case, or the text of an address
   that is a scope's. `accept`, `recvFrom` and the calls on an open stream are not checked; to answer a datagram the
   sender's address must lie in a scope. What lies outside is an `IoError` of kind `PermissionDenied`, worded as that
   of a file.

## Reload

7. **Reload — when** ([01 S7a–d, Reload](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [14 S9](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/14-migration-und-umsetzungsplan.md)). A host replaces the script of an
   instance ([§13 rule 1](13-embedding.md)) with a new **source** of it, the instance keeping its
   bindings, tasks' fate and rights as the rules below say.
   1. **At rest.** The instance is *ready* — its `init` has ended, no call and no started call is in
      flight, it is not suspended, ended or broken — and no native and no subscription to signals
      of its script is waited for. Any other state is the host's mistake ([§13 rule 1](13-embedding.md)),
      not a result: the reload is refused, nothing changes, the tasks are alive. The command line
      says it `LYS-CLI0015` ([§14 rule 8](14-cli.md)).
   2. **A source that does not load.** A source with errors, one that asks for a right the instance
      does not hold (rule 1), one that imports a function of the host that has no implementation
      ([§13 rule 5](13-embedding.md)) is refused as a load refuses it, with its diagnostics, before
      anything is touched: nothing changes, the tasks are alive, the instance goes on as before.
      So is a `@Migrate` hook that cannot serve (rule 11 item 3).
8. **Reload — the order.** A reload that is allowed does, in this order:
   1. It compares the two versions and makes the **plan**: what each top-level binding and each
      type of the script's own modules becomes (rules 9, 10, 11).
   2. It **cancels the tasks.** Every task of the script that has not ended, parked ones too, ends
      with `Cancelled` where it stands, and its `defer`s run — on the old code and the old
      bindings; a task a `defer` starts is cancelled as well; what a task throws then is told to no
      one. Its timers go. An `exit` of a `defer` ends the instance: nothing is swapped, `applied`
      (rule 14) is false and the result is the exit.
   3. It **decides what is carried**, now and not before the `defer`s, which may have changed the
      data or stored a function value in it (rule 9 item 8, rule 10).
   4. It **stages** the objects of the types it rebuilds: for each, the new fields, the defaults
      run once for each object on the new version, nothing yet touched (rule 10 item 2).
   5. The objects take their new fields and types, and the **hooks** run, each once, on what the
      carried bindings hold (rule 11 item 2).
   6. **The swap**, with no script code between its parts: the new code, the new bindings — carried
      values, hooks' results, empty places for the rest —, the host's functions of the new version.
      The callbacks the host kept are dropped (rule 13).
   7. **The new top level** runs as `init` runs it ([§13 rule 1](13-embedding.md)), but for the
      initializers of the carried and the migrated bindings, which are skipped. The instance
      stays on the new version whatever the end of the top level is: its value, an error, a
      panic, the budget's halt (rule 12), or an `exit`, which ends the instance. The reload's
      result is that end, told as `init`'s is.
   Where a default or a hook of steps 4 and 5 ends in anything but a value — an error, a panic, an
   `exit`, the budget's end — nothing is swapped: the objects have their fields and types back, the
   old version stands **without its tasks**, `applied` is false, and the result is what ended it. An
   `exit` there ends the instance, as anywhere.
9. **Bindings** ([01 S7d](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A top-level binding of one version is the same as one of the
   other where their names are the same, with the module's name in front for a module other than
   the entry's (`helper.total`).
   1. **Carried.** A `var` that is a `var` in both versions with the same type — the type's text, as
      the checker prints it — keeps its value, and its initializer does not run in the new top
      level.
   2. **Recomputed.** A `let`, a `var` the old version did not have, and a binding that was a `let`
      and is a `var` or the other way round: its initializer runs again. A `let` is deeply
      immutable, so what it holds is derived from the source.
   3. **Statements.** The top-level statements of the new version run again, in order, and see the
      carried values: a registration of the script with its host renews itself.
   4. **Converted, or reset.** A `var` that was an `int` and is a `float` keeps its value as the
      `float` of that number, and its initializer does not run: it is **converted**. No other change
      of type keeps a value: a `var` whose type changed in any other way starts over, its initializer
      running as for a new `var`. A hook that takes the old type comes before both (rule 11).
   5. **One declaration.** The names a declaration binds together, `var (a, b) = …`, are carried
      together or not at all: where one is not carried, the others are recomputed — the
      declaration's initializer runs again for all.
   6. **Dropped.** A binding the new version does not have is gone with its value.
   7. **A `var` of another module** is carried by the same rules, under its module's name.
   8. **What cannot be carried.** A binding that would be carried is reset where its value — or what it
      holds, however deep — is a function value, which is code of the old version, a coroutine, a
      task that has not ended — one the budget left standing (rule 12) —, or an object of a type
      the new version cannot give (rule 10). The others of its declaration are recomputed (item 5).
10. **Types** ([01 S7a](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). The classes, structs and enums of the script's own modules are
    compared by name and kind; each variant of an enum with payloads is a type of its own, named
    `Shape.Square`, and each instance of a generic one, under its type text. The objects are found by
    walking what the carried bindings hold, whatever their declared types are — through a field, a list, an
    interface.
    1. **Unchanged.** A type with the same fields — names, types, mutability and order — and, for an enum, the
       same variants in the same order, is as it was. Its objects are carried as they are.
    2. **Rebuilt in place.** A class, struct or variant whose fields changed is **rebuilt**: each of
       its objects is the same object — every reference to it still reaches it — with the new
       version's fields. A field of the same name and type keeps its value, wherever it moved, and a
       field that was an `int` and is a `float` keeps it as the `float` of that number, **converted**,
       with or without a default. A field the new version adds, or whose type it changes otherwise,
       gets its **default**, the expression the
       new declaration gives it, run once for each object, so that a default that makes a list gives
       each its own; a field it no longer has is dropped. A struct is always an object of its own.
    3. **A default that is no default.** A default is usable where running it — and every function it
       calls, followed through the module — reads and writes no top-level binding (a `static let` of
       the type is one) and ends in nothing it cannot see the end of: a call through a function value,
       an interface or a generic's descriptor, a function of the host, a native that waits, a task, a
       coroutine, a channel, a `sleep`. Such a default would run against bindings that have no value
       yet. A field the new version adds or changes with **no usable default** — none written, or one
       that is not usable — makes the type one that cannot be carried; so does a kept field whose
       type is one that cannot; the objects of it are not rebuilt, and every binding that can hold
       one is reset (rule 9 item 8).
    4. **Enums with payloads** are carried by variant: an object keeps its variant by the variant's
       name, whatever place the variants have, and the variant's fields are carried as item 2 says. A
       value of a variant the new enum does not have cannot be carried: its binding is reset, those
       of the enum's other values are not.
    5. **Enums without payloads.** A value is only its variant's number, which no object carries; it
       is carried where the old variants are the first variants of the new ones, in the same order — a
       variant appended — or where the enum is unchanged. Variants reordered or removed make the
       enum a type that cannot be carried: each binding whose type reaches it is reset.
    6. **A type that is gone** — the name is no more, or the kind changed: a `class` that is a `struct`
       now — cannot be carried either, nor can a type that holds one in a kept field.
    7. **Not built.** An object is never found by its slots alone: a type-directed walk of them, which
       would carry a reordered enum without payloads, is not built; nor is a swap of running code in
       place.
11. **`@Migrate`** ([01 S7a](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [§11 rule 1](11-metaprogramming.md)). `@Migrate fn score(old: int): float` is the
    hook of a `var` whose type changes.
    1. **Form.** `@Migrate` stands on a top-level function of one of the script's own
       modules (`LYS-SEM0933`) that takes exactly one parameter, has no type parameters and is
       not `void`, the attribute having no arguments (`LYS-SEM0934`). Its name is the name of a top-level `var` of
       its own module, declared alone — not a `let`, not one of the names of `var (a, b) = …`
       (`LYS-SEM0935`) — and its result is that `var`'s type (`LYS-SEM0936`); a `var` has one hook
       (`LYS-SEM0937`). The hook is no name of the script: nothing in scope is called by it, it
       clashes with no other name, a host cannot call it.
    2. **When it runs.** For a `var` that is a `var` in both versions with another type, where the
       hook's parameter is the old type: the binding is **migrated**. Once each, in the order of
       the new version's bindings, after the objects of rebuilt types have their new fields — a hook
       sees the defaults — and before the swap, on the new version's code, the hook gets the old
       value itself, not a copy; its result is the new value, and the initializer does not run. A hook
       for a `var` of the same type, a new one, or one that was a `let` does not run; one whose old
       value cannot be carried (rule 9 item 8) does not run, the binding is reset.
    3. **Refused before anything is touched.** A hook whose parameter is not the old type of its
       `var`, and one that reads or writes a top-level binding or calls what could (rule 10 item 3),
       because the new version's bindings have no value while the hooks run. The host gets a
       `MigrateError`; the command line, `LYS-CLI0013`.
    4. **A hook that fails** — an error, a panic, an `exit`, the budget's end — leaves the old
       version without its tasks (rule 8). What it changed in an object it was given stays where the
       object was not rebuilt in the same reload; where it was, the object has its old fields back
       and the change is gone.
12. **The budget** ([§17 rules 3–5](17-host.md)). A reload is given one budget, fuel, deadline and
    bytes, for the whole of it: the cancelling of the tasks, each default, each hook and the new top
    level spend from it in this order, each starting with what the one before left; the deadline is a
    time, counted from the start of the reload.
    1. **Ended while the tasks are cancelled:** the tasks still standing are dropped as `abort` drops
       them, no `defer` running, and counted in `abandoned` (rule 14); the reload goes on, and the new
       top level gets what is left.
    2. **Ended in a default or a hook:** nothing is swapped (rule 8). The instance is at rest on the
       old version, not suspended; the result says the budget halted.
    3. **Ended in the new top level:** the new version stands and the instance is suspended, as after a
       halted `init`; the host goes on with `resume` (rule 3). A budget that the cancelling spent
       leaves the top level halted at once.
13. **What the instance keeps and what it drops.**
    1. **Callbacks.** A callback the host kept ([§13 rule 8](13-embedding.md)) is dropped by the swap:
       a call of it answers *stale*, its release does nothing, and a callback the new version gives
       the host is a new one. The host's functions are those of the new version.
    2. **Resources.** A reload closes nothing that an `abort` closes (rule 4): a file or a directory
       the script left open, a child process stays, in whatever binding carried it. An instance with
       a subscription to signals open takes no reload (rule 7 item 1), so none is cut by one.
    3. **The instance** stays the same: its rights, its seed and its host's VM, and the objects it
       made belong to it ([§13 rule 9](13-embedding.md)).
14. **The report** ([01 S7a](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A reload answers a record: `report`, `abandoned`, `applied` and
    `result`. `applied` says that the new version stands; `result` is how the new top level ended
    (rule 8 item 7), or, where the reload was not applied, what ended it (rule 8); `abandoned`, the number
    of tasks the budget left standing (rule 12). The **report** names, as lists of names, in the order
    of the new version — then, for what is gone, of the old one:
    - `carried`, `migrated`, `recomputed`, `reset`, `dropped`: bindings (rules 9, 11);
    - `converted`: the bindings (rule 9 item 4), then the fields, as `Type.field`, of the types whose
      declaration changed (rule 10 item 2), whose `int` value is a `float` now;
    - `rebuilt`: the types whose declaration changed — fields or variants, in kind, name or order —,
      whether their objects could be rebuilt or not; `gone`: the types of the old version the new one
      has no type of that name and kind for. A type that is new is not named.
    It also names what was **lost**, each a name and a reason: the bindings first, then the fields,
    as `Type.field`, of the types whose declaration changed, whether their objects could be rebuilt
    or not. A binding is lost where the new version has no binding of its name (`it is gone`); where
    it is a `var` the old version did not have (`it is new`); where it was a `let` and is a `var`
    (`it was a 'let'`) or the other way round (`it is a 'let' now`); where its type changed and
    nothing converts or migrates it (`its type changed from 'int' to 'string'`, with the types' texts);
    where its value cannot be carried (rule 9 item 8, `its value cannot be carried over`); where the
    old version never reached its initializer (`its initializer had not run`); and where another name
    of its declaration was not carried (`its declaration runs again`). A `let` that stays one is
    computed again and is not lost. A field is lost where it is gone, new, or of another type
    (the same three texts).
    Its **text** is one line for each list that is not empty, in the order `carried`, `migrated`,
    `converted`, `recomputed`, `reset`, `dropped`, `rebuilt`, `gone`: the list's name, `: `, the names
    between `, `; then one line `lost: name: reason` for each thing lost; the lines joined by a line
    end, none at the end; the empty report is the empty text. A reload that touched nothing — refused, or one that failed in step 2, 4 or 5 of rule 8
    — has the empty report.

## Scope

- Rights and scopes, the prompt, fuel and deadline, suspension and abort, the allocation budget, determinism from the rights, ownership per instance, hot reload by name and type (rules 7–14), the outcomes of a host call ([01](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md), [07 Wait](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md), [11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)).

## Not in 1.0

- A type-directed walk over the slots of a value, which would carry a reordered enum without payloads
  (rule 10 item 5); the exchange of running code in place, with old code running on until it is done
  (01 S7a, stage 3), so that a reload cannot be wholly atomic: a failing default or hook leaves the
  old version without its tasks (rule 8).

**Conformance.** `conformance/cases/17-host/` (`since: 1.0.0`).
