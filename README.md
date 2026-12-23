# Fastest Run-Length Decoder in Python 3.13

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/febry10/rld-decoder-20261223/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/febry10/rld-decoder-20261223/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Bounty: [Fastest Run-Length Decoder in Python 3.13](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

make.fun entry for **Fastest Run-Length Decoder in Python 3.13**
(`u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8`).

`main.py` reads the one file in `/input` (`/input/<id>.in`), decodes the
run-length encoded line (`a3b2c1` → `aaabbc`), and writes the decoded
string plus exactly one trailing newline to `/output/<id>.out`.
Standard library only, no network, no regular expressions.

## Approach

Everything is done by C-level primitives — there is no Python loop over
the pairs:

1. Read the file as bytes and decode it once (the input is ASCII).
2. `str.translate` with the digits deleted gives the letters, one per pair.
3. `str.translate` with the letters turned into spaces, then `.split()`,
   gives the counts as strings.
4. `map(int, counts)` parses the counts and `map(mul, letters, counts)`
   repeats each letter; `''.join` assembles the answer.
5. Unbuffered I/O throughout; the trailing newline is a second write so
   no extra 1 MB copy of the answer is allocated.

Adjacent pairs with the same letter stay separate (each pair is its own
element of the join), and counts keep their trailing zeros because they
are parsed as integers.

## Benchmarks (local, Python 3.12, `python3 -P -s`, fresh process per run)

Median CPU time per run over the public examples and synthetic
hidden-like cases (100,000 pairs → 1,000,000 letters), versus the
reference regex decoder and a do-nothing program. Full table in
`BENCHMARK.md`.

| case | this entry | regex reference | null |
| --- | --- | --- | --- |
| p1-practice (72k pairs → 523k letters) | ~50 ms | ~72 ms | ~29 ms |
| p2-large (100k pairs → 1M letters) | ~63 ms | ~87 ms | ~29 ms |

The regex baseline is ~1.5× slower and the manual byte loop ~2× slower
than this entry on the large cases.
