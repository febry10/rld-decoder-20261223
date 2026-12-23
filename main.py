"""Fastest run-length decoder in Python 3.13 (make.fun entry).

Contract: each run reads the one file in /input (named /input/<id>.in)
and writes the decoded string plus exactly one trailing newline to
/output/<id>.out. Standard input is empty and standard output is not
read, so everything goes through those two files.

Method (all C-level work, no Python loop over the pairs):
  1. read the file as bytes and decode it once (ASCII input);
  2. translate #1: delete the digits -> the letters, one per pair;
  3. translate #2: turn the letters into spaces, split -> the counts;
  4. map(int, counts) and map(mul, letters, counts) repeat each letter,
     ''.join assembles the answer;
  5. write the answer with unbuffered I/O, the newline as a second
     write so no extra 1 MB copy is made.

Adjacent pairs with the same letter are kept separate (each pair is
its own element of the join), and counts keep their trailing zeros
because they are parsed as integers, never summed digit by digit.
"""

import os
from operator import mul

_DIGITS = str.maketrans('', '', '0123456789')
_SPACES = str.maketrans('abcdefghijklmnopqrstuvwxyz', ' ' * 26)


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb', buffering=0) as f:
        data = f.read()
    s = data.decode()
    if s.endswith('\n'):
        s = s[:-1]
    letters = s.translate(_DIGITS)
    counts = s.translate(_SPACES).split()
    out = ''.join(map(mul, letters, map(int, counts)))
    with open('/output/' + name[:-3] + '.out', 'wb', buffering=0) as f:
        f.write(out.encode())
        f.write(b'\n')


main()
