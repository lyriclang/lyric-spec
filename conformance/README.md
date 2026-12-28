# Conformance suite

Every case is ONE `.lyrs` script under `cases/<chapter>/`, named after the sentence it pins, with
its expectations in a `//!` header — or ONE program of modules, a folder so named that holds the
entry, `main.lyrs`, with the header, and the modules it imports below it
([04](../spec/04-modules.md) rule 1). The format is Lyric 5's (`main`, `conformance/README.md`)
with the differences below; the reference runner is `tools/run_conformance.py`. Every deviation
from Lyric 5 gets a failing and a passing case.

## Case format

```
//! run                      check, then run; expect exit 0 unless stated
//! exit: 7                  expected exit code (exit(n), or main's result)
//! panic: LYS-RT0001        expect a panic carrying this code; exit code is 101
//! stdout:                  expected standard output, byte-exact, LF line ends:
//! | first line
//! | second line
//! stderr:                  the error stream begins with these lines (the frames may follow):
//! | error: first
//! |   caused by: second
//! stdin-hex: 61 ff 0a        the run's standard input as bytes, for what no text can say
//! merge-streams              the run's two streams through one pipe, read as `stdout:`
//! stdout-gone                the run's output a pipe nobody reads; how it ends is not asked
//! stdin-refuses              the run's input open for writing only: every read of it fails
//! in-temp-dir                the check and the run in a new folder, gone after: the files a case makes
//! args: a b c                 what the run gets after its file, between spaces
//! in-case-dir                the check and the run start in the folder of the case's file
//! run-option: --reload=v2.lyrs  an option for `run` alone, before the file (repeatable)
//! symlink: link -> target    with in-temp-dir, a link made there first; where the system lets no one
//! symlink-dir: link -> target  the same, a link to a directory the case makes; Windows tells the two apart
//!                            make one the case is not run
//! stdin:                    the run's standard input, each line ended by a line end; empty
//! | a line                  without it
//! check                    check only; expect acceptance in silence
//! error: LYS-SEM0001       check only; expect rejection with this code (repeatable)
//! warning: LYS-LEX0901     the check succeeds and reports this code (repeatable)
//! since: 1.0.0             the Lyric-Script version the case pins; required
//! until: 1.2.0             the version from which the case no longer holds
```

One space after a `|` belongs to the format; more are the line's own, so `|   caused by: x`
expects `  caused by: x`.

Exactly one of `run` / `check` / `test` / `explain` / `fmt` leads the header.
`test` runs `lyric-script test` on the case's file, without a `check` before it, its `option:` lines before the
file and `args:` after it; `explain` runs `lyric-script explain` and `fmt` runs `lyric-script fmt` with its `args:` alone, `fmt` on the case's
`stdin:`. Each expects `exit:`,
`stdout:` and `stderr-has:` as `run` does; `frames-aside` leaves the lines of `stdout:` that begin with eight
spaces — a failure's frames, which are the implementation's — out of the comparison. `error:` implies rejection (exit 1), and a
case's `warning:` lines are then expected beside its errors; `check` without `error:` or
`warning:` expects silence.

The differences from Lyric 5's format:

- A case is a script: its top-level statements run, `main` is not needed, and the prelude's
  `print` and `println` are the output channel — no import.
- Every case carries `since:`, at least `1.0.0`; a case without it is a fault of the suite.
- The header is the leading block of `//!` lines. A case whose first lines are its point — a `#!`
  line, a frontmatter — carries the header as the **trailing** block instead.
- A program of modules is a folder with a `main.lyrs`: the runner checks and runs that file, and
  the folder's other `.lyrs` files, at any depth, are its modules, not cases; they carry no
  header.
- A **package case** is a folder with a `lyric-script.toml`: its header stands in its
  `src/main.lyrs`, and the runner checks and runs it from the folder without naming a file, as a
  user does ([15](../spec/15-project.md) rule 2). It holds its dependencies itself, each in a
  folder of its own below `deps/`, named by a relative path; a package nested in a case is no
  case of its own.
- `exit:` beside `error:` is the exit code of a rejection that is a fault of the environment,
  2 (`LYS-PKG0007`, `LYS-PKG0009`); without it a rejection exits 1.
- A package case's dependency read from git stands as `repos/<name>/<version>/`, a folder per
  version. The runner builds the case from a copy, makes each `repos/<name>` a git repository
  beside it — one commit per version, oldest first, each tagged `v<version>`, on the branch
  `main`, by a fixed author at fixed times — and writes the repositories' place as a `file://`
  URL where a manifest or a lock says `{repos}`: `geo = { git = "{repos}/geo", tag = "v1.0.0" }`.
  Each such case runs with a cache of its own (`LYRIC_SCRIPT_CACHE`). A program case — a folder
  with a `main.lyrs` — that holds `repos/` is built the same way, `{repos}` written in its
  scripts' frontmatter too.
- `env: NAME=value` adds to the environment the case runs in (repeatable); `stderr-has:` a text
  the error stream holds somewhere (repeatable), where the report names paths of the run — of
  the run, or of `check` where the case is rejected or only checked.
- `run-option: --reload=v2.lyrs` passes an option to `run` alone, where `option:` passes it to `check`
  and `run` both (repeatable), and `in-case-dir` starts the check and the run in the folder of the
  case's file, so that the option can name a file beside it by a relative name — which is what the
  report then says. Together they make the case of **a program with several versions** (S9f2,
  [17](../spec/17-host.md) rules 7–14, [14](../spec/14-cli.md) rule 8): a folder with a `main.lyrs`
  and the versions beside it, run with `--reload=v2.lyrs` for each, which carry no header like any
  other module of the folder. The report is on the error stream, the program's output on the
  standard output; `stdout:` and `stderr:` expect each, and `merge-streams` reads both through one
  pipe where their order is the point.
- `option: --offline` passes an option to `check` and `run` (repeatable); `update` runs
  `lyric-script update` in a package case before it is checked. A case's `lyric-script.lock` may
  name the repositories' commits: they are fixed by the fixed author and times.

## What a case may use

The language, `print`/`println`, and what a chapter of the delta names. A case that needs more
of the standard library belongs to the library's own tests.

## Running

```
python3 tools/run_conformance.py --lyric-script <path to lyric-script> [--toolchain-version 1.0.0]
```

The runner checks every case with `lyric-script check` and runs the `run` cases with
`lyric-script run`. The exit codes it relies on: 0 success, 1 rejected or failed, 101 panic.
