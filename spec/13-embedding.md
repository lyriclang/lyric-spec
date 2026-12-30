# 13. Embedding

**Base.** None — this chapter replaces Lyric 5's chapter 13.

## The instance

1. **The instance** ([01 S9, S11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [07 Top](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). A host loads a script into an **instance**: its
   top-level bindings, tasks and timers live from its `init` to its `close`. `init` runs the top
   level once; then `call` runs a function of the script, as the first task of that call, against
   the same bindings. A task the call leaves waiting — detached, or on a timer — stays in the
   instance and goes on in its next call. **After a panic of the script the instance takes calls
   as before**: the call's frames are gone, its bindings are as the panic left them. The budget's
   end leaves the instance suspended, and an `exit` of the script ends it: neither takes a call. A
   call before `init`, a second `init`, or a call on an instance that takes none is the host's
   mistake, not a result.
   **A top level whose statements did not all run** — `init` or a reload's ended in an error, a panic or
   a `cancel` (rule 14) — leaves bindings unset: the instance takes no call, no callback's call,
   `create` or `idle`, each the host's mistake, until a reload runs a top level to its end (rule 12).
   Its bindings are set where only the entry's `fn main`, or a task it awaits at its end, failed: then
   the instance takes calls.
   `resume` that finishes a halted top level makes it whole; one that finishes a given-up one does not.
2. **Loading** ([01 S1, S10](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A host's VM loads a script from its **source**, under a name its
   diagnostics carry and its own imports are found by: compiled — or read from the host's cache
   directory, keyed by the source and the toolchain, a script with warnings not kept — and its
   rights checked against those the host gives, as rule 1 of chapter 17 checks them for a run. A
   source with errors, or rights not given, loads no instance; the host gets the diagnostics as
   values, each with its code, message, file, line and column, and the rights with their imports
   — nothing is printed. **A load that gives an instance tells its warnings** too:
   `Instance.warnings()` has those of the version that runs, as the same values, empty for
   bytecode; a reload's report has those of the new version (rule 12), no part of the report's
   text. In C, `lyrs_instance_warnings` and `lyrs_reload_warnings` answer them as text, a line
   each, `path:line:column: warning[CODE]: message`, advice as a line `help: ...` below. A VM keeps
   the modules it compiled or decoded for loads to come, a version with warnings with
   them, and only a bounded number of them, the one used longest ago going first; an instance holds
   its own. Bytecode the host compiled itself loads with **`loadTrusted`**: not
   compiled and not checked, its rights checked as a source's; bytecode of another format or
   toolchain does not load. **The terminal** is the host's: a load has an option **`terminal`**,
   off unless the host sets it, without which `TermSession.enter()` of `std.term` is `IoError`
   `Unsupported` ([12 rule 52](12-stdlib.md)). The command line gives it. A host that does
   closes its instance, which restores the terminal. In C it is one of a load's options (rule 11),
   and letting go of the instance's number closes it.
3. **Values at the boundary** ([01 S11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [11 Emb](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A host calls the **public functions of the
   script's top level** that are not generic, by name — not a `private` or `internal` one, not a
   method, not the top level itself. What crosses is `int`, `float`, `bool`, `char`, `string`,
   lists of them, and maps by `int`, `char`, `bool` or `string` whose values cross, as
   the host's values: a copy, never a reference into the instance. A map crosses with its entries in its
   order; a map the host gives the script holds a key once. A function
   whose parameter or result is of another type, an argument of another type, or another count
   of arguments, is the host's mistake. A call ends as one of: its **value**; an **error** that
   left every frame, with its type's name, message, causes and frames; a **panic**, with its
   code, message and frames — the frames of either as text, in the trace form of
   [06 rule 3](06-errors.md), and as values of the same frames: function, file and line, the
   innermost first, the file of the entry's the name its source was loaded under, that of a module
   its path, which begins with `std/` for the standard library's and for no other; of a long trace
   the values are those the text keeps, and `omitted` says how many it left out —;
   **suspended** by the budget; **aborted**; **stale**; or the script's
   **exit** with its code. Which functions a host may call, with their types, travels with the
   bytecode.
4. **Waiting** ([07 Wait, N6](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md)). A call waits for what its tasks wait for —
   a timer, a native's end, a channel — until it ends: the host's thread is the instance's
   meanwhile. A host that must not stall **starts** a call instead: what is ready runs, then the
   host gets the call's end or *waiting* back, and **steps** it again later, each step running what
   became ready and never waiting. An instance with a started call takes only steps and an abort.
   A started call the budget halts steps on only with a new budget, as a `resume` gives one
   ([§17 rule 3](17-host.md)). Tasks a finished call left, detached ones, go on with the next call,
   or where the host has the instance **idle**: what is ready runs within a budget, and nothing is
   waited for.
5. **Modules of the host** ([01 S2](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [11 Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A host registers a **module of its own**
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
   **A panic in the implementation itself** — a fault of the host's code in Lyric 5, not of the
   VM — is a panic of the task that called the function (`LYS-RT0902`), its message naming the
   function and the panic, its frames the script's from the call; what becomes of the other
   tasks and of the instance is as after any panic in that task.
   A host of Lyric 5's may write such a module as the static methods of a struct marked
   `@ScriptApi("<name>")`: their declarations — with `@Requires` where a method carries it —
   are the module, and each method is its function's implementation; an error it throws is the
   function's failure. Its types are those of rule 3 but structs and handles.
6. **Handles** ([11 Hst, V3](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A module of the host may declare a **class without
   fields**, type parameters, conformances or constants, whose methods — `static` ones too — have no
   body (`LYS-SEM0930` otherwise): a **handle**. Its value is a number the host gave, under the
   class's name; what it stands for the host holds, and the host's implementation of a method takes
   the receiver as its first argument. A handle is a value of the boundary (rule 3) in either
   direction. A script never builds one (`LYS-SEM0932`). Two results of the host for one thing are
   two values, so every class of a module of the host is `Equatable` and `Hashable` of itself: two
   handles are equal where their class and their number are, and hash over both — in `==`, `!=`,
   `in`, as a `Map`'s key and in a `Set`, inside a struct, an enum, a tuple or an optional, and
   through `T :: [Equatable]`. A handle has no identity of its own: `:: Identity` for it, written
   for it or through an interface that extends `Identity`, is refused (`LYS-SEM0942`). Where the
   script writes `equals` or `hash` for such a class (`extend Entity :: Equatable & Hashable`),
   what it writes counts. `@Requires` may stand on a method; an import that names the class asks for the
   rights of its methods.
7. **Structs and errors of the host** ([11 Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A module of the host may declare a
   **struct** whose fields are values of the boundary, without defaults, type parameters or
   constants (`LYS-SEM0930` otherwise); a script builds and reads it as its own, and it crosses the
   boundary as a copy, its fields in the order it declares them. Its one conformance may be
   `Error`: then it is an **error of the host**, its methods — `message()` among them — the host's
   to implement like a handle's. A function of the host declares what it throws by naming such
   errors in its `throws` (`LYS-SEM0930` for any other set, the bare form among them): that set is
   all it throws. An error the host gives that its function declares is thrown in the script at the
   call, and is caught and reported as any other; one it does not declare, and any other failure,
   is a panic (`LYS-RT0900`).
8. **Callbacks** ([11 Hst, Co](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A parameter of a function of the host
   may be of a function type whose parameters and result are values of the boundary; nowhere else
   does a function type cross (`LYS-SEM0930`). The host's function gets the script's function value
   as a **callback**, lent for as long as it runs. While it runs, the host calls the callback to its
   end, within the budget of the call it stands in, and nothing else of the instance runs: a
   callback that would wait, in which that budget ends, or that calls `exit`, ends in a panic
   (`LYS-RT0901`) the host gets as its result; the instance goes on, and the call halts for its
   budget after the host's function, which does not run again. A callback the host keeps it calls
   later through the instance as a call of its own, which may wait and which its own budget halts,
   until the host lets it go. While a call of an instance runs, the instance takes no other call.
9. **Isolation and determinism** ([01 S8, S9](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). Every object belongs to the one
   instance that made it. What goes between instances, and between an instance and its host, is a
   value of the boundary — a copy —, a handle — the host's number —, or a callback, which only its
   own instance calls; a change in one instance is never seen in another. A host may give an
   instance a **seed** when it loads it: its hashes are then the same in every run on the same
   platform; without one they are the process's own. An instance without rights is deterministic
   in its values and, with a seed, its hashes; how its tasks interleave around a `sleep`, and a
   deadline, follow the wall clock. The instances of one VM share the code it compiled or
   decoded, never their state.
10. **Threads** ([11 Thr](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). Instances of one VM run on threads of their own at
    the same time. An instance takes **one entry of the host's at a time** — `init`, a call, a
    started call's step, `resume`, a callback's call, its release, `abort` —, from whatever
    thread: a second while one runs, from another thread or from a function of the host the
    call runs, is the host's mistake. An instance goes to another thread only while it
    **rests**: no entry runs, and no native and no subscription to signals of its script waits.
    A VM's first load or compile seals it: it takes no module and no implementation after, and
    threads load from it at the same time.
11. **The C ABI** ([11 Emb](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). `liblyric_script` and its header `lyric_script.h` give a
    host of C's what rules 1–4 and 13–16 give one of Lyric 5's: a VM, loading with its options, an
    instance's `init`, calls, started calls and their steps, `resume`, `abort`, whether it rests,
    and values to call with and read. What C holds is a **number**, never an address: a VM, an
    instance, a value, a call's result, a load's options or a wait, until `lyrs_release` lets it
    go; 0 is never one. Every export answers a status: `LYR_OK`, or `LYR_ERROR` — a mistake of the
    host's, a load that gave no instance — with the error's type and message for `lyr_take_error`,
    the message the one a host of Lyric 5's reads; a number of another kind, one released or one
    never given is such a mistake, never a crash. Text goes in as UTF-8 bytes with their count — a
    NUL among them is a character — and comes out copied into the host's buffer, the whole length
    answered; names, sources, rights and reasons go in NUL-terminated. The runtime starts with `lyr_init`
    first. An instance's number let go closes the instance; one that runs a call takes no release.
    - **Options.** `lyrs_options_new` answers options with nothing set; `lyrs_options_allow` gives
      one right, as `--allow` spells it, `lyrs_options_allow_all` every right, `lyrs_options_seed`
      the seed (rule 9) and `lyrs_options_terminal` the terminal (rule 2). `lyrs_options_output(options,
      write, userdata)` gives the script's output to a function of C's (rule 18): the stream, 1 the
      output and 2 the errors, and the bytes as a pointer and their count, valid for the call only. `lyrs_vm_load` and
      `lyrs_vm_load_trusted` — bytecode the host compiled, from its bytes — take such a number, or
      0 for none. A load reads the options and does not keep them.
    - A **function of the host's in C** (rule 5) is a function pointer with the host's
      `userdata`: it is given the number of its call and the numbers of its arguments, which go
      with the call, and answers the number of its value, which the VM takes, or 0 where it failed
      — a panic of the script's with the reason the host gave, or, where it threw an error its
      declaration names, that error. Through its call it calls the callbacks it was given and keeps
      them, a kept one under a number of the host's own.
    - **What a call used** (rule 13): `lyrs_instance_spent_fuel`, `lyrs_instance_spent_bytes`,
      `lyrs_instance_halted_by` — 0 nothing, 1 the fuel, 2 the deadline, 3 the memory, 4 a
      debugger's stop (rule 17), a number reserved, as the C API does not debug yet — and
      `lyrs_instance_halted_at`, the number of a list of texts.
    - **Idle** (rule 4): `lyrs_instance_idle`.
    - **Giving up** (rule 14): `lyrs_instance_cancel`.
    - **Answering later** (rule 15): `lyrs_call_park` answers the number of a wait, which outlives
      the call; what the function returns after it is not read and not taken. A call that failed or
      threw is not parked, and a parked one neither fails nor throws. `lyrs_instance_answer`,
      `lyrs_instance_fail` and `lyrs_instance_throw` answer the wait, each saying whether anybody
      still waited; the value's number stays the host's. `lyrs_instance_start_invoke` starts a kept
      callback as `lyrs_instance_start` starts a function.
    - **Objects** (rule 16): `lyrs_instance_create` takes the fields' names and, in their order,
      their values; a name given twice is the host's mistake. `lyrs_instance_get_field` answers 0
      and `lyrs_instance_set_field` false where the object is stale;
      `lyrs_instance_release_object` lets the object go. A held object is a value of its own kind,
      and `lyrs_value_object` answers its number within its instance, by which two values are the
      same object. `lyrs_release` of such a value lets go of C's number, not of the object. A
      script's struct is made with `lyrs_struct` and read as a struct of the host's is.
12. **Reload** ([01 S7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). A host replaces the script of an instance with a new source of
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
    Where the version that runs had not run its top level to its end (rule 1), only the `var`s whose
    initializer had ended are carried; any other is taken for a new binding, so its initializer
    runs. A reload that is not applied changes nothing of this.

13. **What a call used, and where it halted**. After any end or halt of a call, the host
    reads the **fuel** and the **bytes allocated** by the last call, its resumes and steps included
    — `Instance.spent()`; fuel is counted with a budget and without one, and the bytes are those the
    instance's thread allocated while the call ran or waited. `Instance.haltedBy()` says what
    halted it: the fuel, the deadline, the memory, or a debugger's stop (rule 17). `Instance.haltedAt()` is the halted
    call's trace in the form of a panic's, empty where no call is halted, and
    `Instance.haltedFrames()` the same frames as values (rule 3). In C, `lyrs_result_frames`
    gives those of a result and `lyrs_instance_halted_frames` those of a halted call, the number
    of a list whose frames are lists of function, file and line, after which a later version may
    add parts; `lyrs_result_omitted` says how
    many frames a result's trace left out.
14. **Giving up a call**. `Instance.cancel(budget)` gives up a call the budget halted, or a
    started call that waits, and keeps the instance; any other phase is the host's mistake. The call
    **unwinds from where it stands**: its `defer`s and `using`s run, the innermost first, and **no
    `catch` takes it**, `try?` and `try!` included. A cleanup under way — a defer's body, a
    coroutine's or a task scope's close — is finished first, and the call ends behind it; what such a
    cleanup throws then is dropped. A wait in a defer that runs meanwhile throws `Cancelled`, as in
    a cancelled task ([10 rule 3](10-concurrency.md)), and a task scope that closes cancels its
    tasks. Other tasks and timers stay. The result is *value* with no value and the instance takes
    calls; a panic or an `exit` in a defer is the result instead. Where the budget ends first the
    call is **suspended** again: a further `cancel`, or a `resume`, goes on with the unwinding, and
    `abort` ends the instance.
15. **Waiting for the host**. A function of the host may ask its caller to **answer later**
    (`Caller.park`), and then gives no value: the script's task waits, and others run. While the
    instance is at rest the host answers with a value of the declared result, or with what a function
    throwing it would have given (rule 7); the task goes on at the next step, `idle` or call. An
    answer of another type than the function declares, and an error it does not declare, is the
    host's mistake, told where it is given: nothing of the wait changes, and the host may answer it
    again. A function that returns such a value without answering later is a panic of the script
    (rule 7). An answer says whether anybody still waited: not a task that was cancelled or given up, nor one of
    an instance that ended or was reloaded — one nobody waits for is not refused for its type.
    Answering twice, or another instance's wait, is the
    host's mistake. A started call whose tasks all wait is *waiting*; a call that waits, where
    nothing but the host could go on, ends in the deadlock panic, which names the function. A
    callback the host kept may be **started** as a function is (rule 4).
16. **Objects the host makes and holds**. `Instance.create(type, fields, budget)` makes an
    object of a class or struct at the top level of the entry module that is public — not
    `private` or `internal` — and not generic. A
    field not named takes its declared default, evaluated within the budget in the order of
    declaration; where the budget ends first nothing was made (*aborted*), and a default that would
    wait is a panic (`LYS-RT0901`). An unknown or `private` field, a value of another type and a
    missing field without a default are the host's mistake, naming the field.
    - A **class's** object is held by the host: a **reference**, the one exception to rule 3's copy.
      It crosses where a function or callback takes that class, an interface it conforms to, or a
      list of either, and comes back as a result, the same object under the same reference however
      often. `getField` and `setField` read and write its `pub` fields of types that cross — the
      object's own class decides, not the declared one — and `setField` writes a `var` alone. They
      run no code of the script. `releaseObject` lets it go; the instance keeps it, and what it
      reaches, until then. An instance that ends holds nothing. Another instance's object, or a
      released one, is the host's mistake.
      An object **a result gives as an interface** — of a private or generic class, a struct, an
      enum or an `int` extended with it — is held and passed like any other, wherever the interface
      is taken; only `getField` and `setField` need the public class. Lists, not maps: a map that
      holds objects does not cross.
    - A **struct** crosses as a copy, as a struct of the host does (rule 7): one whose fields are all
      `pub`, of types that cross, and hold no object; any other does not cross.
    - After a reload that keeps state a held object is the converted one ([§17](17-host.md)); where
      it cannot be carried over, a call with it is *stale*, and `getField` and `setField` say so.

17. **Debugging** ([11 Debugger](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)). A host loads a script **for debugging** — `Vm.load(…,
    debug = true)`, `Vm.compile` likewise — and then has its `Instance.debugger()`; a script not
    loaded so has none, the host's mistake. The option changes nothing a script does; without it the
    compiled code is as if there were no debugger. A reload of such an instance compiles the new
    version so too.
    - **Where a run stops.** Before each statement of the script's own modules and packages — not
      the standard library's —, before the test of each turn of a loop, on the loop's line, and
      before the body of a function or lambda that is an expression and before a `match` arm's
      expression. A line stops once a pass: not again until the run left it, came back to it by a
      jump or entered another frame.
    - **Breakpoints.** `breakAt(file, lines)` replaces the file's breakpoints; `file` is the name the
      script was loaded under, an imported module's the path its frames name. It answers for each
      line the line the breakpoint took — the first at or after it with a statement — or -1. After
      a reload the lines are those set before it; the host sets them again.
    - **A stop** halts the call as a budget does (rule 14 applies): `CallResult.Suspended`, the
      instance suspended, `haltedBy()` the stop, `stopped()` its reason — breakpoint, step, pause —,
      file and line. `resume`, `cancel` and `abort` go on as for any halted call. A started call's
      step answers a stop as a halt. Other tasks and timers stand still while the call is stopped.
      An `idle` that stops is suspended and, resumed, ends as an `idle` ends.
    - **Going on.** `Debugger.resume(budget, how)`: `On` to the next breakpoint; `Into` to the next
      statement of the stopped task, into calls, over a `spawn`; `Over` to the next statement of the
      same frame or a calling one; `Out` to the next statement of a caller; of a coroutine, the
      puller's. Where the frame ends first, the next statement of what goes on in that task; where
      the task ends first, the run goes on. A breakpoint or a pause on the way stops first.
      A step under way at a budget's halt stays: `Instance.resume` and `Instance.step` go on with
      it, measured from where it began, and behind a stop they go on as `On`. `Debugger.resume`
      waits as `resume` does, and a started call it halts stays a started one.
    - **Pause.** `pause()` stops the next statement; it alone may be called from another thread while
      the instance runs, and pending while nothing runs it stops the next run.
    - **Where no statement stops:** in a callback under a function of the host (rule 8), in the
      defaults `create` evaluates (rule 16), in what a reload runs before the new top level — the
      cancelled tasks, the defaults and `@Migrate` hooks (rule 12) —, in the `message()` asked for a
      report, and in the standard library and the host's functions.
    - **Reading.** While the instance rests or is halted, `frames()` gives the halted call's frames,
      the innermost first, the standard library's too, a coroutine's before its puller's;
      `variables(frame)` the frame's bound names, the one that shadows, captured ones among them;
      `globals()` the top level's bindings; `children(ref, from, count)` a value's parts — fields,
      elements, map entries, tuple elements. A value is told as its name, its type's text, a short
      form — a string quoted and cut after 200 characters, a list with its first elements and its
      length, an object by its type's name — and a `ref`, 0 where it has no parts. A value of a
      type parameter of code shared between types is told by the value itself, or by the
      parameter's name alone. Reading runs no code of the script and changes nothing; a `ref` lasts
      until the instance runs again. A value that holds itself is told: parts come one level at a
      time.
18. **The script's output**. A load takes `output` — `Vm.load(…, output = f)`,
    `loadTrusted` too — a function `fn(OutputStream, uint8[]) -> void throws HostFailure`,
    `OutputStream { Out, Err }`, `null` by default. With it, what the script writes by `print`,
    `println`, `eprint`, `eprintln` and the streams of `std.io` goes to it instead of the process's
    streams: each write as written, a line with its end as one write, in the script's own order, with
    no copy kept; a write of nothing is none, and a `flush` reaches it as nothing. It runs on the
    thread that runs the call, during `init`, a call or a reload's top level, and must not call the
    instance (`InstanceMisuse`, as a function of the host's within a call). What it throws is the
    script's panic (`LYS-RT0900`), the instance taking calls after it as after any panic, and a
    panic of the function itself is one as of a function of the host's (rule 5, `LYS-RT0902`); it
    stays over a reload. A program the script starts with its output inherited writes to the **process's**
    streams all the same. With it, and no `terminal` given, the standard output and error are no
    terminal to the script: `isTerminal` is false for both, `size()` is `null` and
    `colorsEnabled()` is false, the standard input answering as before; with `terminal` all answer
    as the process's streams do. An instance without it writes as before.
19. **Enums of the API that may grow** ([§18](18-stability.md)). The API in Lyric 5 marks
    `Halt`, `InstancePhase`, `StopReason`, `Value`, `Boundary`, `TypeFate`, `FieldFate` and
    `BindingFate` `@NonExhaustive`: a host's `match` over one writes a `_`. `CallResult`, `Step`
    and `OutputStream` are closed: a host answers each end of a call, and a script has two
    streams.

## Scope

- Replaces Lyric 5's chapter 13: the C ABI is not a language boundary of Lyric-Script. The Lyric 5 API and the C ABI of the VM, the host API as `.lyrs` declarations, native modules ([00 Z5](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/00-positionierung.md), [11 Emb, Hst](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)).

**Conformance.** `conformance/cases/13-embedding/` (`since: 1.0.0`).
