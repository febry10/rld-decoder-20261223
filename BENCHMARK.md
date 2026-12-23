# Benchmarks

All timings are CPU time (user + system, via `resource.getrusage`
`RUSAGE_CHILDREN`) of a fresh `python3 -P -s` process per run, on this VM
(Python 3.12.3, 1.5 shared vCPUs). Absolute milliseconds drift between
runs as the shared VM's load changes (the do-nothing control ranged
~26–32 ms per run across sessions), so only the ordering *within* a
single run is meaningful; the winner below won its head-to-head run.

## Final head-to-head (31 runs, trimmed mean, 6 cases)

| candidate | p1-practice | p2-large | ex3-one-pair | h1-both-caps | h2-big-counts | h3-mostly-ones | TOTAL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| c17 map(mul) + unbuffered I/O | 56.11 | 62.94 | 37.34 | 63.52 | 37.88 | 52.29 | 310.08 |
| c15 listcomp + os.read/os.write | 55.93 | 64.02 | 37.65 | 61.36 | 39.05 | 56.20 | 314.20 |
| c03 map(mul) + buffered I/O | 57.35 | 64.11 | 42.82 | 63.68 | 40.94 | 59.91 | 328.80 |
| c11 listcomp + buffered I/O | 60.74 | 67.93 | 44.30 | 63.37 | 39.53 | 62.60 | 338.47 |
| null (do nothing) | 27.72 | 30.64 | 29.08 | 32.48 | 32.36 | 29.05 | 181.33 |

## Refinement (25 runs, trimmed mean, 4 big cases)

| candidate | p1-practice | p2-large | h1-both-caps | h3-mostly-ones | TOTAL | net of null |
| --- | --- | --- | --- | --- | --- | --- |
| **c20 (chosen): map(mul) + unbuffered I/O + two writes** | 49.85 | 62.57 | 56.53 | 52.17 | **221.11** | **95.58** |
| c19 map(mul) + os.read/os.write | 52.78 | 64.23 | 55.34 | 56.26 | 228.61 | 103.08 |
| c17 map(mul) + unbuffered I/O, one write | 53.69 | 63.03 | 61.46 | 54.76 | 232.94 | 107.41 |
| null (do nothing) | 30.71 | 31.03 | 31.14 | 32.64 | 125.52 | 0.00 |

The two-write variant (c20) avoids allocating an extra 1 MB copy of the
answer for the trailing newline, which is what separates it from c17.

## Full first round (7 runs, median, 11 cases)

| candidate | total median ms |
| --- | --- |
| null (do nothing) | 324.65 |
| c03 str translate + map(mul) | 460.06 |
| c05 str translate + text write | 468.32 |
| c04 bytes translate | 487.82 |
| c01 regex reference | 628.88 |
| c06 bytearray loop (table) | 655.02 |
| c02 bytearray loop | 692.12 |

Per-case medians, round 1 (ms):

| case | null | regex | bytearray loop | str translate (c03) |
| --- | --- | --- | --- | --- |
| ex1-brief | 28.42 | 41.81 | 29.90 | 29.11 |
| ex2-brief | 29.72 | 37.77 | 29.14 | 37.61 |
| ex3-one-pair | 27.88 | 41.99 | 32.78 | 33.32 |
| ex4-edges | 28.81 | 34.78 | 31.90 | 28.27 |
| p1-practice | 28.66 | 71.98 | 93.60 | 47.20 |
| p2-large | 30.87 | 86.94 | 129.27 | 55.70 |
| h1-both-caps | 30.93 | 95.09 | 113.36 | 64.73 |
| h2-big-counts | 29.75 | 40.12 | 42.05 | 35.59 |
| h3-mostly-ones | 29.69 | 86.02 | 107.10 | 56.97 |
| h4-same-letter | 31.11 | 48.38 | 37.91 | 35.03 |
| h5-zeros | 28.80 | 43.99 | 45.10 | 36.53 |

## Findings

- The regex reference is ~1.5–1.9× slower than the translate approach on
  the large cases, and importing `re` alone costs more than the whole
  decode on small cases.
- Manual byte loops are ~2× slower than the translate approach on
  100,000-pair cases: a Python loop over the pairs cannot beat C-level
  `translate` + `map` + `join`.
- The whole translate family (buffered vs unbuffered vs os I/O,
  `map(mul)` vs list comprehension) sits within a few percent of each
  other; the chosen variant won its head-to-head runs and is the
  simplest of the fast ones.
- Synthetic hidden-like cases: h1 (100,000 pairs → exactly 1,000,000
  letters, counts 1–6), h2 (counts 10–5,000), h3 (90% counts of 1),
  h4 (same letter as previous pair ~50%), h5 (counts containing zeros
  such as 20, 101, 110, 1000). All decode correctly against an
  independent oracle.

## Correctness

Byte-exact against `examples/reference/*.out` for all 6 public cases,
deterministic across two runs, and correct for inputs without a trailing
newline and for a single pair (`z1`).
