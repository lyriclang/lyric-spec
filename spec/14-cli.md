# 14. Command line

**Base.** Lyric 5.0 [§14](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/14-cli.md) applies, with the deviations below.

**Status.** `run`, `check`, `clean` written (S2); `main`'s signature, one-liners and `trust` decided (SC); the rest a skeleton, written with the milestone that builds it — until then the design documents decide.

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

## Deviations (skeleton, written with later milestones)

- `run --watch` ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md), [01 S4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md)); the verbs the later milestones build — `test`, `fmt`, `fix`, `doc`, `api`, `pack`, `repl`, `lsp`, `dap`, `new`, `init`, `explain`, `toolchain`, `completions` — and `--deny-warnings` ([12 CLI](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)).

**Conformance.** `conformance/cases/14-cli/` (`since: 1.0.0`).
