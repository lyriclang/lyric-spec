# 16. Diagnostics

**Base.** Lyric 5.0 [§16](https://github.com/lyriclang/lyric-spec/blob/v5.0.0/spec/16-diagnostics.md) applies, with the deviations below.

## Forms

1. **Codes** carry the prefix `LYS-`; the catalogue is `diagnostics.toml` in lyric-script
   ([12](https://github.com/lyriclang/lyric-script/blob/main/design/v1/spec/12-stdlib-und-werkzeuge.md)). In each area that Lyric 5 has as well — `LEX`, `PAR`, `SEM`, `RT` — a code means
   what Lyric 5's code of the same number means, whatever its number; Lyric-Script's own codes
   start at **0900**, beyond the numbers Lyric 5 uses (its `SEM` codes reach 0239).
2. **The text form** is Lyric 5's: `severity[CODE]: message`, the place as `--> file:line:column`
   with the column in characters, the line with the span marked under it (a tab drawn as four
   spaces), and `= help: …` where the finding has a short answer.
3. **The JSON form** (`--json` on `run` and `check`) is Lyric 5's events, schema version 1: one
   object a line on the standard output, a `diagnostic` for each finding — `code`, `severity`,
   `message`, `span` with `file` and its `start` and `end` as `line`, `column` and `offset`,
   `labels`, `notes` (a help as a note of `kind` `help`), `rendered` — and a `summary` with the
   counts of errors and warnings that closes the compilation, before a script runs.

## Help for a name

4. **The name meant.** A name nothing declares, and a member a type does not have, carry a help
   with the nearest name where one is near: what is in scope there, the visible members of the
   type, the types in scope for a type's name, the parameters for a named argument, the variants
   for a variant. Near is a Damerau-Levenshtein distance of at most 1 for a name of up to 4
   characters, 2 up to 8 and 3 above, a character in the other case counting half; to a
   name of one character only its other case is near; the least
   distance wins, a tie names the first declared. A bare name that is a field or a method of the
   type one stands in says to write `this.name`; `append` and `add` name `push`, `size`, `count`
   and `len` name `length()`, `indexOf` names `find`, where the type has it. A member asked of an optional whose value
   has it says how to reach it: `?.`, or `if let`.

**Conformance.** `conformance/cases/16-diagnostics/` (`since: 1.0.0`).
