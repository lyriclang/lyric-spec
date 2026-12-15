# 17. Host, sandbox and reload

**Base.** None — this chapter is Lyric-Script's own.

**Status.** Rights from imports written (S5e); the class `clock` and the trust list decided (SC); scopes, fuel and deadline, suspension, the
allocation budget, ownership and reload come with S8 — until then the design documents decide.

## Written (S5e, rights from imports)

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
   `std.net` and `std.http` for `net`; `std.process` for `process`; `std.os` for `os`; `std.time` and
   `std.random.system` for `clock` (rule 2); every other module of it for none, `std.random` among them; a module of it
   that imports another asks for nothing by that import (S7h3: `std.process` imports `std.os`)
   ([§12 rule 18](12-stdlib.md)) — a module below a row counts as the row (`std.fs.glob` asks for
   `file`).

## Decided (SC, rights at a terminal)

Rules of the milestone SC, written before the toolchain has them (decided 2026-12-10); each gets its cases with the slice that builds it, and its diagnostic codes are named there.

2. **The class `clock` and the trust list** ([01 S1, S4](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md), changed 2026-12-10;
   [15 C8](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/15-script-charakter.md)). This changes rule 1 where the two differ.
   1. **`clock`** is a class of its own: the clock and unseeded randomness. `std.time` and
      `std.random.system` ask for it, no longer for `os`, which keeps the environment, signals,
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
      Items 1–3 and 6 are built (SCg); item 4 comes with one-liners, item 5 with the literal.

## Scope

- Rights and scopes, the prompt, fuel and deadline, suspension and abort, the allocation budget, determinism from the rights, ownership per instance, hot reload by name and type, the outcomes of a host call ([01](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/01-host-sicherheit.md), [07 Wait](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/07-nebenlaeufigkeit-und-programmstruktur.md), [11](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/11-laufzeit-und-vm.md)).

**Conformance.** `conformance/cases/17-host/` (`since: 1.0.0`).
