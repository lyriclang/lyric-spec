#!/usr/bin/env python3
"""The reference conformance runner of Lyric-Script. See conformance/README.md for the case format.

Lyric 5's runner (tools/run_conformance.py on main) with a script's differences: one executable,
`lyric-script check` and `lyric-script run`; `since:` required; a header that may trail the case;
a program of modules is a folder with a `main.lyrs`, the case its entry; a package case is a
folder with a `lyric-script.toml`, read from its `src/main.lyrs` and built from its folder.
"""

import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile


def header_lines(lines):
    """The leading block of '//!' lines, or the trailing one where the case does not open with it."""
    if lines and lines[0].startswith("//!"):
        block = []
        for line in lines:
            if not line.startswith("//!"):
                break
            block.append(line)
        return block
    block = []
    for line in reversed(lines):
        if not line.strip():
            if block:
                break
            continue
        if not line.startswith("//!"):
            break
        block.append(line)
    return list(reversed(block))


def parse_header(path):
    spec = {"mode": None, "exit": 0, "panic": None, "stdout": None, "stderr": None,
            "errors": [], "warnings": [], "since": None, "until": None, "options": [],
            "run_options": []}
    out = None
    for line in header_lines(path.read_text(encoding="utf-8").splitlines()):
        body = line[3:].strip()
        if body == "run":
            spec["mode"] = "run"
        elif body in ("test", "explain", "fmt"):
            spec["mode"] = body
        elif body == "frames-aside":
            spec["frames_aside"] = True
        elif body == "check":
            spec["mode"] = "check"
        elif body.startswith("exit:"):
            spec["exit"] = int(body[5:].strip())
        elif body.startswith("stdin-hex:"):
            spec["stdin_hex"] = body[10:].strip()
        elif body == "merge-streams":
            spec["merged"] = True
        elif body == "stdout-gone":
            spec["gone"] = True
        elif body == "stdin-refuses":
            spec["refuses"] = True
        elif body.startswith("args:"):
            spec["args"] = body[5:].split()
        elif body == "in-temp-dir":
            spec["temp"] = True
        elif body == "in-case-dir":
            spec["case_dir"] = True
        elif body.startswith("symlink:") or body.startswith("symlink-dir:"):
            kind, _, rest = body.partition(":")
            name, _, target = rest.strip().partition(" -> ")
            spec.setdefault("links", []).append((name, target, kind == "symlink-dir"))
        elif body.startswith("panic:"):
            spec["panic"] = body[6:].strip()
        elif body in ("stdout:", "stderr:", "stdin:"):
            out = spec[body[:-1]] = []
        elif body.startswith("|"):
            if out is None:
                raise ValueError(f"{path}: a '|' line before 'stdout:', 'stderr:' or 'stdin:'")
            # One space after the bar is the format's, more are the text's: a report's
            # '  caused by:' keeps its indentation.
            out.append(body[2:] if body[1:].startswith(" ") else body[1:])
        elif body.startswith("error:"):
            spec["errors"].append(body[6:].strip())
        elif body.startswith("warning:"):
            spec["warnings"].append(body[8:].strip())
        elif body.startswith("since:"):
            spec["since"] = tuple(int(p) for p in body[6:].strip().split("."))
        elif body.startswith("until:"):
            spec["until"] = tuple(int(p) for p in body[6:].strip().split("."))
        elif body.startswith("option:"):
            spec["options"].append(body[7:].strip())
        elif body.startswith("run-option:"):
            spec["run_options"].append(body[11:].strip())
        elif body == "update":
            spec["update"] = True
        elif body.startswith("env:"):
            name, _, value = body[4:].strip().partition("=")
            spec.setdefault("env", {})[name] = value
        elif body.startswith("stderr-has:"):
            spec.setdefault("stderr_has", []).append(body[11:].strip())
        else:
            raise ValueError(f"{path}: unknown directive '{body}'")
    if spec["mode"] is None:
        raise ValueError(f"{path}: the header must lead with 'run', 'check', 'test', 'explain' or 'fmt'")
    if spec["since"] is None or spec["since"] < (1, 0, 0):
        raise ValueError(f"{path}: every case carries 'since:', at least 1.0.0")
    return spec


def program_of(path, root):
    """The folder of the program a file belongs to: the nearest one above it, below `root`, that
    holds a `main.lyrs`; None for a case of one file."""
    for parent in path.parents:
        if parent == root or root not in parent.parents:
            return None
        if (parent / "main.lyrs").is_file():
            return parent
    return None


def package_of(path, root):
    """The outermost folder above a file, below `root`, that holds a `lyric-script.toml`: the
    package case it belongs to — a package nested in it is its dependency; None for none."""
    found = None
    for parent in path.parents:
        if parent == root or root not in parent.parents:
            break
        if (parent / "lyric-script.toml").is_file():
            found = parent
    return found


def is_case(path, root):
    """A file of one file's case, a program's entry, or a package case's `src/main.lyrs`; the
    other files of a program or a package are its modules."""
    package = package_of(path, root)
    if package is not None:
        return path == package / "src" / "main.lyrs"
    program = program_of(path, root)
    return program is None or path == program / "main.lyrs"


def version_key(name):
    """A version folder's name as a sortable key: its numbers, then the rest."""
    core = name.split("-")[0].split("+")[0]
    return tuple(int(p) if p.isdigit() else 0 for p in core.split(".")) + (name,)


def git(args, cwd):
    # a fixed author at fixed times, so a case's lock can name the commits
    env = dict(os.environ, GIT_AUTHOR_NAME="conformance", GIT_AUTHOR_EMAIL="conformance@lyric",
               GIT_COMMITTER_NAME="conformance", GIT_COMMITTER_EMAIL="conformance@lyric",
               GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    # and modes that do not depend on the file system the case was checked out to
    subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.fileMode=false",
                    "-c", "commit.gpgsign=false", *args],
                   cwd=cwd, env=env, check=True, capture_output=True)


def fill_repos(text, url):
    return text.replace("{repos}", url)


def prepare_package(package, work):
    """A package case's copy in `work`, as a user's folder: its `repos/<name>/<version>/` made git
    repositories beside it — one commit per version, oldest first, each tagged `v<version>`, on
    the branch `main` —, and `{repos}` in its manifests and locks their place as a `file://` URL.
    Returns the copy's folder."""
    copy = work / package.name
    shutil.copytree(package, copy, ignore=shutil.ignore_patterns("repos"))
    repos = work / "repos"
    url = repos.resolve().as_uri()
    source = package / "repos"
    if source.is_dir():
        for repo in sorted(p for p in source.iterdir() if p.is_dir()):
            target = repos / repo.name
            target.mkdir(parents=True)
            git(["init", "-q", "-b", "main"], target)
            for ver in sorted((v for v in repo.iterdir() if v.is_dir()), key=lambda v: version_key(v.name)):
                for old in target.iterdir():
                    if old.name != ".git":
                        shutil.rmtree(old) if old.is_dir() else old.unlink()
                shutil.copytree(ver, target, dirs_exist_ok=True)
                for f in target.rglob("*"):
                    if f.is_file() and f.name in ("lyric-script.toml", "lyric-script.lock"):
                        f.write_text(fill_repos(f.read_text(encoding="utf-8"), url), encoding="utf-8", newline="\n")
                git(["add", "-A"], target)
                git(["commit", "-q", "-m", f"v{ver.name}"], target)
                git(["tag", f"v{ver.name}"], target)
    # a manifest, a lock, and a script, whose frontmatter may name the repositories too
    for f in copy.rglob("*"):
        if f.is_file() and (f.name in ("lyric-script.toml", "lyric-script.lock") or f.suffix == ".lyrs"):
            f.write_text(fill_repos(f.read_text(encoding="utf-8"), url), encoding="utf-8", newline="\n")
    return copy


# A case that does not end — a wait nothing ends, a cancel that never acts — fails after this many
# seconds instead of holding the suite (S6c1).
CASE_TIMEOUT = 60


def run_case(path, spec, exe, package=None, env=None, cwd=None):
    def fail(reason):
        return (False, reason)

    # `in-temp-dir`: the check and the run in a new folder, gone after: the files a case makes (S7g4)
    if spec.get("temp"):
        with tempfile.TemporaryDirectory() as work:
            # `symlink:` lines, in that folder (S7g5); a system that lets no one make one passes the case
            for name, target, is_dir in spec.get("links", []):
                try:
                    os.symlink(target, pathlib.Path(work) / name, target_is_directory=is_dir)
                except OSError as e:
                    print(f"NOTE no link here, {pathlib.Path(path).name} not run: {e}")
                    return (True, "")
            return run_case(pathlib.Path(path).resolve(), dict(spec, temp=False),
                            pathlib.Path(exe).resolve(), package, env, work)
    cwd = package if package is not None else cwd
    # `in-case-dir`: the check and the run start in the folder of the case's file, so that an option
    # can name a file beside it by a relative name (S9f2)
    if spec.get("case_dir") and cwd is None:
        cwd = pathlib.Path(path).resolve().parent
    # the binary under test, for a case that starts a script as its child (S7h3)
    env = dict(env or os.environ, LYRIC_SCRIPT_UNDER_TEST=str(exe))

    # a package case is built from its folder, naming no file, as a user builds a package
    # `env:` lines add to the environment the case runs in
    if spec.get("env"):
        env = dict(env or os.environ, **spec["env"])

    # `stdin:` lines are the run's standard input, each ended by a line end (S6e); without them
    # the input is empty
    given = "".join(line + "\n" for line in spec.get("stdin") or []).encode("utf-8")
    # `stdin-hex:` is an input no text can say, bytes that are no UTF-8 (S7g2)
    if spec.get("stdin_hex"):
        given = bytes.fromhex(spec["stdin_hex"])

    def text_of(raw):
        return (raw or b"").decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")

    def command(verb):
        # `run-option:` belongs to `run` alone (S9f2)
        extra = spec["run_options"] if verb == "run" else []
        args = [str(exe), verb, *spec["options"], *extra]
        if package is None and verb not in ("explain", "fmt"):
            args.append(str(path))
        # `args:` what the run is given after its file, or a check case's; a package's program
        # names none, `--` says so
        if verb == spec["mode"] and spec.get("args"):
            args += (["--"] if package is not None else []) + spec["args"]
        try:
            # UTF-8 both ways: a text mode without it decodes with the locale's code page on
            # Windows, which turned a non-ASCII line of the output into another (S7e1).
            # `merge-streams`: the run's two streams through one pipe, to see their order (S7g2)
            merged = spec.get("merged") and verb == "run"
            # `stdout-gone`: a pipe nobody reads (S7g2)
            sink = subprocess.PIPE
            if spec.get("gone") and verb == "run":
                reader, sink = os.pipe()
                os.close(reader)
            # `stdin-refuses`: an input open for writing only, so that every read of it fails (S7g2)
            if spec.get("refuses") and verb == "run":
                with open(os.devnull, "wb") as refusing:
                    done = subprocess.run(args, stdout=sink, stderr=subprocess.PIPE, cwd=cwd,
                                          env=env, timeout=CASE_TIMEOUT, stdin=refusing)
            else:
                done = subprocess.run(args, stdout=sink,
                                      stderr=subprocess.STDOUT if merged else subprocess.PIPE,
                                      cwd=cwd, env=env, timeout=CASE_TIMEOUT, input=given)
            if sink != subprocess.PIPE:
                os.close(sink)
            return subprocess.CompletedProcess(args, done.returncode, text_of(done.stdout),
                                               text_of(done.stderr))
        except subprocess.TimeoutExpired:
            return None

    # `update`: the package's git dependencies read anew before the build
    if spec.get("update") and package is not None:
        updated = subprocess.run([str(exe), "update"], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", cwd=package, env=env)
        if updated.returncode != 0:
            return fail(f"update exited {updated.returncode}:\n{updated.stderr}")

    if spec["mode"] in ("test", "explain", "fmt"):
        done = command(spec["mode"])
        if done is None:
            return fail(f"{spec['mode']} timed out after {CASE_TIMEOUT} s")
        if done.returncode != spec["exit"]:
            return fail(f"exit {done.returncode}, expected {spec['exit']}; stderr:\n{done.stderr}")
        for text in spec.get("stderr_has", []):
            if text not in done.stderr:
                return fail(f"expected '{text}' on the error stream:\n{done.stderr}")
        if spec["stdout"] is not None:
            lines = done.stdout.split("\n")
            if spec.get("frames_aside"):
                lines = [line for line in lines if not line.startswith("        ")]
            actual = "\n".join(lines).rstrip("\n")
            wanted = "\n".join(spec["stdout"])
            if actual != wanted:
                return fail(f"stdout mismatch\n-- expected --\n{wanted}\n-- actual --\n{actual}")
        return (True, "")

    checked = command("check")
    if checked is None:
        return fail(f"check timed out after {CASE_TIMEOUT} s")
    diagnostics = checked.stderr

    if spec["errors"]:
        # a rejection exits 1; a fault of the environment as the case's `exit:` says
        wanted_exit = spec["exit"] or 1
        if checked.returncode == 0:
            return fail("expected rejection, checked cleanly")
        if checked.returncode != wanted_exit:
            return fail(f"check exited {checked.returncode}, expected {wanted_exit}:\n{diagnostics}")
        # a case may expect warnings beside its errors
        for code in spec["errors"] + spec["warnings"]:
            if code not in diagnostics:
                return fail(f"expected {code}, diagnostics were:\n{diagnostics}")
        # `stderr-has:` of a rejection reads the diagnostics (ignored before S7a)
        for text in spec.get("stderr_has", []):
            if text not in diagnostics:
                return fail(f"expected '{text}' among the diagnostics:\n{diagnostics}")
        return (True, "")

    if checked.returncode != 0:
        return fail(f"did not check:\n{diagnostics}")
    for code in spec["warnings"]:
        if code not in diagnostics:
            return fail(f"expected warning {code}, diagnostics were:\n{diagnostics}")
    if spec["mode"] == "check":
        if not spec["warnings"] and diagnostics.strip():
            return fail(f"expected silence, got:\n{diagnostics}")
        for text in spec.get("stderr_has", []):
            if text not in diagnostics:
                return fail(f"expected '{text}' among the diagnostics:\n{diagnostics}")
        return (True, "")

    executed = command("run")
    if executed is None:
        return fail(f"run timed out after {CASE_TIMEOUT} s")
    expected_exit = 101 if spec["panic"] else spec["exit"]
    # how a program ends whose output nobody reads is the system's (12 rule 20)
    if executed.returncode != expected_exit and not spec.get("gone"):
        return fail(f"exit {executed.returncode}, expected {expected_exit};"
                    f" stderr:\n{executed.stderr}")
    for text in spec.get("stderr_has", []):
        if text not in executed.stderr:
            return fail(f"expected '{text}' on the error stream:\n{executed.stderr}")
    if spec["panic"] and spec["panic"] not in executed.stderr:
        return fail(f"expected panic {spec['panic']}, stderr:\n{executed.stderr}")
    if spec["stdout"] is not None:
        actual = executed.stdout.replace("\r\n", "\n").rstrip("\n")
        wanted = "\n".join(spec["stdout"])
        if actual != wanted:
            return fail(f"stdout mismatch\n-- expected --\n{wanted}\n-- actual --\n{actual}")
    if spec["stderr"] is not None:
        # The error stream BEGINS with these lines: the report's own, then the frames, which are
        # the implementation's.
        actual = executed.stderr.replace("\r\n", "\n").split("\n")
        if actual[:len(spec["stderr"])] != spec["stderr"]:
            wanted = "\n".join(spec["stderr"])
            return fail(f"stderr mismatch\n-- expected to begin with --\n{wanted}"
                        f"\n-- actual --\n{executed.stderr}")
    return (True, "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lyric-script", type=pathlib.Path, required=True,
                    help="the lyric-script executable")
    ap.add_argument("--cases", type=pathlib.Path,
                    default=pathlib.Path(__file__).parent.parent / "conformance" / "cases")
    ap.add_argument("--toolchain-version", default=None,
                    help="the toolchain's version; cases with a newer 'since:' are skipped, "
                         "and cases whose 'until:' it has reached are retired. "
                         "Omitted means: run everything (a working tree is the newest state).")
    args = ap.parse_args()
    version = (tuple(int(p) for p in args.toolchain_version.split("-")[0].split("."))
               if args.toolchain_version else None)

    if not args.lyric_script.is_file():
        print(f"no lyric-script at '{args.lyric_script}'", file=sys.stderr)
        return 2

    cases = sorted(c for c in args.cases.rglob("*.lyrs") if is_case(c, args.cases))
    if not cases:
        print("no cases found", file=sys.stderr)
        return 2

    failed = 0
    skipped = 0
    for case in cases:
        spec = parse_header(case)
        label = case.relative_to(args.cases)
        package = package_of(case, args.cases)
        if package is not None:
            label = f"{package.relative_to(args.cases).as_posix()}/"
        elif case.name == "main.lyrs" and program_of(case, args.cases) is not None:
            label = f"{label.parent.as_posix()}/"
        if version and spec["since"] > version:
            skipped += 1
            print(f"SKIP {label} (since {'.'.join(map(str, spec['since']))})")
            continue
        if spec["until"] and version and version >= spec["until"]:
            skipped += 1
            print(f"SKIP {label} (until {'.'.join(map(str, spec['until']))})")
            continue
        program = program_of(case, args.cases)
        if package is None and program is not None and (program / "repos").is_dir():
            # a script whose frontmatter reads from git: built from a copy, its cache its own
            with tempfile.TemporaryDirectory() as work:
                work = pathlib.Path(work)
                copy = prepare_package(program, work)
                env = dict(os.environ, LYRIC_SCRIPT_CACHE=str(work / "cache"))
                ok, reason = run_case(copy / "main.lyrs", spec, args.lyric_script.resolve(), None, env)
        elif package is None:
            ok, reason = run_case(case, spec, args.lyric_script.resolve())
        else:
            # built from a copy, with a cache of its own: what it fetches and locks stays there
            with tempfile.TemporaryDirectory() as work:
                work = pathlib.Path(work)
                copy = prepare_package(package, work)
                env = dict(os.environ, LYRIC_SCRIPT_CACHE=str(work / "cache"))
                ok, reason = run_case(copy / "src" / "main.lyrs", spec, args.lyric_script.resolve(), copy, env)
        if ok:
            print(f"PASS {label}")
        else:
            failed += 1
            print(f"FAIL {label}: {reason}")

    ran = len(cases) - skipped
    tail = f", {skipped} skipped" if skipped else ""
    print(f"\n{ran - failed}/{ran} passed{tail}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
