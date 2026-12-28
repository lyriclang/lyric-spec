# 18. Stability

**Base.** Lyric-Script's own; Lyric 5 has no counterpart.

**Status.** Written (S14a); it holds from 1.0.0.

## The promise

1. **A program keeps running.** A program that compiles without an error and runs under 1.0 does so under every 1.x,
   with the same result, except where it rests on a fault that is fixed.

## What a 1.x may add

2. **Names** of the standard library and of the prelude. A name a script declares or imports hides the prelude's
   ([§4 rule 12](04-modules.md)), so a new one stops no script.
3. **Members** of the standard library's types.
4. **Variants** of an enum marked `@NonExhaustive` ([§9 rule 3](09-patterns.md), [§12 rule 55](12-stdlib.md),
   [§13 rule 19](13-embedding.md)).
5. **Fields** of the JSON output, **options** of the commands, **warnings** and **hints**.

## What is not promised

6. The wording of messages (their codes are promised), the form of a backtrace, the style `fmt` writes, the bytecode
   (a file of another version is refused and compiled again), the order in which tasks interleave, and the fuel an
   operation costs.

## For a host

7. The API in Lyric 5 and the C ABI (`abiLevel`) keep what they have and only gain.
