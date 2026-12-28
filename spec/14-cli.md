# 14. Command line

**Base.** Lyric 5.0 [§14](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/14-cli.md) applies, with the deviations below.

**Status.** `run`, `check`, `clean` written (S2); `main`'s signature, one-liners and `trust` decided (SC), `run --reload` and `run --watch` written (S9f2); `test`, `fmt` and `explain` written (S11), `dap` (S12); the rest a skeleton, written with the milestone that builds it — until then the design documents decide.

## Written (S2)

1. **`lyric-script run FILE`** compiles and runs a script; `lyric-script FILE.lyrs` is the same
   ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)). **`lyric-script check FILE`** compiles it and runs nothing. Both take
   `--json` ([§16](16-diagnostics.md) rule 3); an option a command does not know is refused
   (`LYS-CLI0004`), and `check` refuses a second file (`LYS-CLI0002`).
2. **Exit codes**: 0 when the script ran to its end or checked cleanly; 1 when it does not
   compile; 2 for a fault of the command line — an unknown command, option or file; 101 when
   the script panicked, its panic reported with the script's frames; `exit(n)`'s `n`.
3. **The bytecode cache** ([11 Fmt](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md), [12 Cache](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)): `run` keeps a
   script's bytecode under the key `sha256(source, toolchain version, bytecode format)` — with the
   size and the time of the toolchain's own file where its first argument names it, so that two
   builds of one version keep apart — and runs a later run of the same source from it; a program of modules is keyed by every file it reads,
   each module's path and text ([04](04-modules.md) rule 1), so a changed module is compiled anew. It lies in the user's cache directory —
   `LYRIC_SCRIPT_CACHE` where it is set, else `$XDG_CACHE_HOME/lyric-script` or
   `~/.cache/lyric-script`, on Windows `%LOCALAPPDATA%\lyric-script\cache` —, under `bytecode/`.
   A file of another toolchain, another source, or one that does not read back is no cache, and
   the script is compiled anew; a script whose compilation warns is not kept, so its warnings
   are said at every run. **`lyric-script clean`** empties it.
4. **A script's arguments** (S7h1): `run`'s options come before the file, and all that follows the file is
   the script's, what looks like an option too: `lyric-script run -A tool.lyrs --json a` gives the script
   `--json` and `a`. `lyric-script FILE.lyrs …` is the same, so no option stands after it. `--` before the
   file ends the options where no file follows, for a package's program: `lyric-script run -- a b`.
   `-h` or `--help` among a command's own options writes the toolchain's help and ends with 0 (SC0h).

## Decided (SC, the script character)

Rules of the milestone SC, written before the toolchain has them (decided 2026-12-10); each gets its cases with the slice that builds it, and its diagnostic codes are named there.

5. **`main`'s signature is the command line** ([15 C1](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). Where the entry's `fn main`
   takes parameters, the run reads the script's arguments (rule 4) by them:
   1. a parameter without a default is an **argument**, in order; one of type `bool` is a
      **flag** `--name`, `false` unless given, and with the default `true` the flag is
      `--no-name`; one with a default is an **option** `--name value` or `--name=value`; one of
      type `?T` is an option that is `null` unless given; a last parameter of type `string[]`
      without a default takes the **rest**; any other list, one that is not last or has a
      default, is an option that may be **given several times**, `--tag a --tag b` being
      `["a", "b"]` in order, and where it is not given its default, else the empty list (SCk2b). `--` ends the options.
   2. A name is written in kebab case: `dryRun` is `--dry-run`. The types are `string`, `int`,
      `float`, `bool`, `char` and an enum without payloads — its variants in kebab case —,
      `?T` of these, a list of these but `bool` for an option given several times, and
      `string[]` for the rest; a value is read by its type's `parse`.
   3. The documentation comment above `main` is the help: its first line the description, a
      line `/// name: text` a parameter's, and `/// name (-x): text` gives it the short form
      `-x`. A short form twice is refused; a line for a name `main` does not have is warned.
   4. `--help` and `-h` write the help and end with 0; an argument that does not fit is said
      with the usage line and ends with 2, as `std.cli` says it ([§12](12-stdlib.md) rule 36).
   6. **What else holds.** A `char` is one character. A `bool`'s default is `true` or
      `false` as written; the rest takes none; `?T` with a default is an option with it; a
      `?bool` is an option with a value. A default is computed where `main` is called, after
      the statements, and the help shows it where it is a literal. The help marks an option
      that may be given several times `(can be repeated)`. A last list of another type than
      `string` without a default is refused (`LYS-SEM0021`), `LYS-SEM0912` is retired; two parameters of one name on the command line `LYS-SEM0913`; a
      parameter `help` or `version`, or the short form `-h`, `LYS-SEM0914`; a short form twice
      `LYS-SEM0910`; a line for no parameter, and a short form of an argument, are warned
      (`LYS-SEM0911`). The usage line names the script by its file's name without the
      ending. Built (SCh).
   5. **Order.** The script is compiled; the command line is read — for the help and for a
      misfit nothing runs and no right is asked for; the rights ([§17](17-host.md)); the
      entry's bindings and statements; `main` with the values.
6. **One-liners** ([15 C3](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). `lyric-script -e TEXT` runs the text as an entry; several
   `-e` are its lines in order. `-n` puts the text into a loop over the lines of standard
   input; `-p` does the same and prints `line` after each turn. `--begin TEXT` (`-B`) runs
   before the loop and `--end TEXT` (`-E`) after it, and what `--begin` declares the loop and
   the end see. In the loop `line` is the line without its end — a `var` under `-p` —,
   `fields` is `line.words()`, or `line.split(SEP)` with `-F SEP`, as a `string[]`, and
   `lineNo` counts from 1. What follows the options is the script's arguments.
   1. **The value of the last expression** of an `-e` text that is not `void` is printed: a
      `string` and every `Display` value by its text, another value in its Debug form. Under
      `-n` and `-p` this holds for `--end` alone.
   2. **The standard library without imports.** In these texts a name nothing else binds that
      is the last segment of a module of the standard library — `fs`, `path`, `os`, `json` … —
      is that module, as `import std.…` binds it; a name the text declares wins. The rights
      follow as from the import.
   3. **Rights.** The texts are the user's own: they run with the rights they ask for, without
      a question ([§17](17-host.md) rule 2).
   4. **`lyric-script -`** reads the entry from standard input. It is a script from elsewhere:
      it has the rights `--allow` and `-A` give it — no question, no trust list, a missing
      right is `LYS-CAP0001` — and the standard library's names of item 2 are not its.
   5. **What else holds.** `--begin` and `--end` stand with `-e` alone too, in the order
      begin, text, end. `-n` with `-p`, and `-` with another of these options, are refused
      (`LYS-CLI0012`); an option of the loop without `-e`, `-F` without `-n` or `-p`, and an
      option without its text are `LYS-CLI0011`; both write the usage and end with 2. Short
      options join (`-ne`, `-pe`). The first word that is no option starts the script's
      arguments. A finding names the option whose text holds it (`<-e>`, `<--begin>`,
      `<--end>`) with line and column in that text; one at a line the toolchain wrote is
      shown against the whole (`<-n>`, `<-p>`). The cache takes the texts as it takes a
      source. Built (SCi).
7. **`lyric-script trust`** ([01 S4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)): `trust PATH [--allow CLASSES]` writes an entry
   for a script or a folder, with the classes named or those the script asks for; `trust
   --list` prints the entries, a line `classes  path` each, `-` for none; `trust --revoke
   PATH` removes one, and a path that is no entry is refused (`LYS-CLI0009`), a script below
   a trusted folder among them ([§17](17-host.md) rule 2). `trust PATH` replaces the classes
   of an entry there is. A folder needs `--allow` (`LYS-CLI0008`). Built (SCg).

## Written (S9, reload)

8. **`run --reload`** ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md); [01 S7](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md); [§17 rules 7–14](17-host.md)). The form of a program
   of several versions, and the case a conformance suite gives it.
   1. **The form.** `--reload FILE` or `--reload=FILE` stands among `run`'s options, before the
      script's file (rule 4), as often as there are versions. It belongs to `run` of a script's file:
      not to `check` or `asm`, not to a one-liner or a script from standard input; it takes a file; and
      it excludes `--watch`. Each of these is `LYS-CLI0014`: the usage is said, the exit code is 2,
      nothing runs.
   2. **What a run does.** The script runs as `run` runs it, to the end of its top level, and the
      tasks it left stand where they are — the program does not run on between; it does not run from
      the bytecode cache. Then each `FILE`, in the order given, is read as the new source of the
      script and loaded as a reload ([§17 rules 7–14](17-host.md)): compiled as a program whose entry
      is the script's file — its imports are found from the script's place, its own modules read anew —,
      its findings naming `FILE`, and its rights checked as the start's are ([§17 rules 1, 2](17-host.md)).
      Its top level runs, as `init`'s does, to its end; its output follows the output before it.
   3. **The report.** Each file is told after the program's output so far — the standard output is
      flushed before any line of the command line's goes to the error stream —: on the error stream, the line
      `reload FILE: applied`, or `reload FILE: not applied`, then the lines of the report's text
      ([§17 rule 14](17-host.md)); with `--json`, one object on the standard output instead —
      `{"type":"reload","version":1,"file":…,"applied":…,` then `"carried"`, `"recomputed"`,
      `"reset"`, `"dropped"`, `"rebuilt"`, `"gone"` and `"migrated"` as lists of strings, `"abandoned":n}`.
      With `--json` too, each version's diagnostics and its `summary` stand on the standard output
      as a run says them ([§16 rule 3](16-diagnostics.md)).
   4. **Not applied.** A file that cannot be read (`LYS-CLI0003`), one that does not compile — its
      diagnostics said as a run says them, `LYS-CAP0001` for a right the run lacks among them — and one
      that a reload refuses or fails in ([§17 rules 7, 8, 11](17-host.md)) is told `not applied` with
      an empty report. The old version stands, and the next file goes on from it. A `@Migrate`
      hook that does not fit is `LYS-CLI0013`, and an instance that takes no reload now — one whose
      script waits for a native or a signal — `LYS-CLI0015`; each is said with the message before
      the report. With `--json` the object of such a file is
      `{"type":"reload","version":1,"file":…,"applied":false,"reason":…}`, with no lists, and no
      line of text is said: the reason is `the new version does not compile` — its diagnostics
      stand before it —, or the code and the message of `LYS-CAP0001`, `LYS-CLI0003`,
      `LYS-CLI0013` or `LYS-CLI0015`. With `--json` a right is never asked for at the terminal.
   5. **Not loaded.** Once the program has ended — the script's top level, or a later version's, ended in
      an `exit`, a panic or an error, or the instance ended — no file is loaded: each that follows is
      told `reload FILE: not loaded: the program has ended` on the error stream; with `--json`,
      `{"type":"reload","version":1,"file":…,"applied":false,"loaded":false,"reason":"the program has ended"}`
      on the standard output.
   6. **The exit code** is the code the program ended with, where that is not 0 — `exit(n)`, `main`'s
      result, 101 for a panic —; else 1 where some file was not applied; else 0. A file that was not
      loaded is no failure. A script that does not compile or whose rights are refused ends as `run`
      ends, with 1 or 2, and no file is read.
   Built (S9f1).
9. **`run --watch`** ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md); [01 S7a](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)). The run stays open, and loads a
   file of the program when it changes.
   1. **The form** is rule 8 item 1's: before the script's file, to `run` alone, `LYS-CLI0014` otherwise.
      The watch ends only when it is interrupted; its exit code is the system's.
   2. **How it runs.** The top level runs in slices of 50 ms and goes on until it ends; what it left —
      tasks and timers — goes on between the looks at the files, with no wait that holds the watch.
      The end of a version — an `exit`, a panic, an error — is shown as a run shows it, and ends that
      version, not the watch.
   3. **What is watched.** The script's file and every file of its own modules that the running version
      read — not the standard library's, not the host's. The files are looked at every 200 ms, by their
      size and time and, where these changed, by their text, which is what is compared with the text the
      version was read from. A change is **settled** once it is the same at two looks one after the other,
      so that an editor that writes in steps, or a tool that rewrites several files, is waited for. The
      files a version that did not compile read stay watched beside those before.
   4. **What a settled change does**, the script's file read and compiled again, its rights held as
      at the start's:
      - a source that does not compile, or whose rights are not held: its diagnostics are said and
        `reload FILE: not applied`; the running version goes on as it was;
      - an instance at rest — its top level ended, nothing waited for: it is reloaded as rule 8 item 2
        says, the new top level running in a slice, and the report said as rule 8 item 3 says;
      - an instance whose top level still runs, or is halted at the end of a slice, or which is not at
        rest — it waits for a native or a signal —: it is ended with an abort, and a fresh instance of
        the new source starts, its state not kept: `restart FILE` on the error stream, or
        `{"type":"restart","version":1,"file":…}` on the standard output with `--json`. An abort leaves
        the instance ended ([§17 rule 4](17-host.md)), and a reload takes only a ready one: so **a
        change while the top level still runs restarts the program**;
      - a program that ended, or an instance the VM failed in: a fresh instance starts, the same line.
   5. **At the start.** A script that does not compile is said, and the watch waits for a change; one whose
      rights are refused ends with 2, as `run` does.
   Built (S9f1).

## Written (S11, the tools)

10. **`lyric-script test [FILE|FOLDER…] [--filter TEXT] [--json] [--allow R | -A]`** runs the tests
    ([§11](11-metaprogramming.md) rule 24).
    1. **The files.** Those named and the `.lyrs` files at every depth below the folders named; without one, those
       of the `src/` and `tests/` of the package here or above ([§15](15-project.md)), and outside a package the
       command line does not fit (`LYS-CLI0016`). A path that is not there is `LYS-CLI0003`. A file below a
       package's `tests/` is a module of that package ([§15](15-project.md) rule 2), for `test` and `check`.
    2. **A program a file.** Each file with a test is a program of its own with one instance. All are compiled
       before any runs; one that does not compile ends the run with 2. The rights of all are decided on at once,
       as `run` decides on a script's ([§17 rules 1, 2](17-host.md)). The statements of the top level run first,
       and `fn main` is not called, whether it takes parameters or not; then each test in the order of the text as a call of the instance, under its own time. A panic, an error that
       leaves the test, a deadlock, an `exit` and the end of its time fail that test, and the run goes on; after an
       `exit` or the end of its time the instance is made anew for the tests left, its top level run again. A top
       level that fails fails each test of the file. A terminal the script takes is given back after each test.
    3. **The name** of a test is the file's path below the package, else below the current folder, with dots and
       without its ending, a dot, and the function's: `tests.math.adds`. `--filter TEXT` takes the tests whose
       name holds `TEXT`.
    4. **The lines.** What a test prints comes before its line: `ok    name`, `FAIL  name` with the cause below it,
       indented by six, and its frames by eight, or `skip  name: why`; a subtest's line is `name/part`. The last is
       `N tests: P passed, F failed, S skipped`, the subtests not counted, or `no test found`.
    5. **`--json`**: an object a line, as Lyric 5's `lyric test` writes them: `{"type":"test","version":1,
       "name":…,"outcome":"passed"|"failed"|"skipped","message":…,"panic":…}` and last
       `{"type":"tests","version":1,"passed":n,"failed":n,"skipped":n}`; diagnostics as [§16](16-diagnostics.md)
       rule 3.
    6. **The exit code** is 1 where a test failed, 2 for a program that does not compile, rights not given or a
       command line that does not fit, else 0.
11. **`lyric-script explain [CODE] [--json]`** says what a code of the diagnostic catalog means: the code and its
    title, its chapter, and its summary wrapped at 100 columns. `CODE` is written in full, without `LYS-`, or as its
    number alone where one area has it, in either case of letters. A code that is none, and a number of several
    areas, are `LYS-CLI0016`, which names the nearest, or those of the number; the exit code is 2. Without a code
    the codes are listed with their titles, by code. `--json` writes an object
    `{"type":"code","version":1,"code":…,"title":…,"area":…,"summary":…}`, and in the list one a line without the
    summary.
12. **`lyric-script fmt [FILE|FOLDER…] [--check] [--diff]`** puts sources in the one form ([09 Y10](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/09-syntax-und-reflexion.md)); there are no
    options of style.
    1. **The files.** A folder's `.lyrs` files at every depth, those whose name begins with `.` left out; without a
       path those of the package's `src/` and `tests/`, and without a package `LYS-CLI0016`. `-` is standard input,
       whose form is written to standard output. A file that does not parse is reported and left as it is, the
       others are formatted; the exit code is then 2.
    2. **What is written.** Without `--check` and `--diff` each file that differs is written in place, so that it
       keeps its rights, and its path is printed. Its old text is written beside it first, to a file whose name
       ends in `.orig`, and that file is removed once the new text is there; where writing fails it stays, and
       the message names it. `--check` writes the paths of the files that differ and no file, and exits 1 where
       there are any; `--diff` writes the changes as a unified diff and no file.
    3. **The form** is one, whoever wrote the source. The line breaks are the author's but for two things: `else`
       and `catch` behind a `}`, and a `{` alone on its line, go up to the line before where no comment stands
       between; and a line of more than 120 columns that holds a list in `( )` or `[ ]` with a comma is broken at
       its first such list, one element a line, each with a comma after it. A list inside `{ }`, one in a branch
       of an `if` where a value stands and a type after `extend<…>` are not broken. A line is set in four spaces
       for each line that opened a bracket around it; every line that goes on a statement
       ([01](01-lexical.md)) stands four spaces beyond the statement's first line. An operator between two
       operands stands between spaces, `..` and `..=` between none; a sign, the `<` and `>` of types and a `?`
       hold to what they belong to — a sign written apart from a number stays apart. One space stands after `,` and `:` and inside `{ }`, none before `,` and `:`
       or inside `( )` and `[ ]`. A `;` at the end of a line goes. At most one blank line stands in a row, none
       at the start, behind an opening bracket or before a closing one, and the file ends with one line end.
       Comments stay with their code and nothing inside a token changes; a CRLF file stays CRLF.
    4. **Nothing changes what the source says.** The formatted text has the source's tokens — line ends, the `;`
       and the commas that closed a list aside —, syntax tree and comments, and formatting it again changes
       nothing. Where that would not hold, the file is left as it is (`LYS-CLI0017`, exit 2).

## Written (S12, the debug adapter)

13. **`lyric-script dap`** speaks the Debug Adapter Protocol, version 1, on standard input and standard output, for
    an editor that starts an adapter as a program; it takes no argument. Only fields of the protocol are read and written.
    1. **Two processes.** The adapter starts the same binary again as the debuggee, its input empty, its output and errors
       on two pipes, and listens on `127.0.0.1` at a port the system gives until the debuggee connects, at most 10 s,
       taking the connection that shows a secret of 32 random bytes it put in the debuggee's environment. A debuggee that ends before that fails the launch at once, what it wrote as `output`. Port and secret
       are emptied there before the script runs; the verb the adapter starts it with is internal. What the script and
       the programs it starts write becomes `output` events, `stdout` and `stderr`; what was written before a stop or
       the end arrives before its event.
    2. **`launch`** takes `program` (needed), `args`, `cwd`, `env` (texts, set over the adapter's environment), `allow`
       (a list, each entry as `--allow` takes it), `allowAll`, `stopOnEntry` and `noDebug`. The rights are those `run`
       has — `allow`, the trust list, the clock —, but nobody is asked: a right that would be asked for is refused, the
       message saying to write `allow`. A program that does not compile fails the launch with its first diagnostic; all
       diagnostics are `output`. After it the event `initialized` asks for the breakpoints. `attach` and `source` are refused.
    3. **The requests** are `initialize`, `launch`, `setBreakpoints`, `setExceptionBreakpoints` (none is offered),
       `configurationDone`, `threads` (one, `main`), `stackTrace`, `scopes` (`Locals`, `Globals`), `variables` (`start` and
       `count`; `indexedVariables` for a list of more than 100), `evaluate`, `continue`, `next`, `stepIn`, `stepOut`,
       `pause`, `terminate` and `disconnect`; another is answered with `success: false`. Stopping, breakpoints and steps
       are those of [§13](13-embedding.md) rule 17. `evaluate` reads a name in sight or a path from one (`a.b[2]`) and
       runs no code of the script. A frame of the standard library has no source and `presentationHint: "subtle"`. Frame
       ids and variables references live until the program goes on; an old one is refused.
    4. **While the script runs** or waits, requests are answered at once; `pause` takes effect at the next statement.
       `stopped` has the reason `entry`, `breakpoint`, `step` or `pause`. A panic is no stop — its frames are gone when
       it is reported —, its report and that of an uncaught error are `output`.
    5. **The ends.** `exited` carries the code `run` would have, `terminated` follows once. `terminate` and `disconnect`
       give up what runs, its `defer`s run; the code is 0 unless they end in `exit` or a panic. Where the editor closes
       the adapter's input, the debuggee is ended; where the debuggee dies, `exited` and `terminated` are sent and the
       adapter ends with 0. A message that is no JSON object, has no length or one above 64 MiB ends the adapter with
       `LYS-CLI0018` and exit code 2.

## Deviations (skeleton, written with later milestones)

- The verbs the later milestones build — `fix`, `doc`, `api`, `pack`, `repl`, `lsp`, `new`, `init`, `toolchain`, `completions` — and `--deny-warnings` ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)).

**Conformance.** `conformance/cases/14-cli/` (`since: 1.0.0`).
