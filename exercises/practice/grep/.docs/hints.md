# Hints

## Reading the subtle flag cases

The grep exercise searches for fixed strings. Its instructions require output
in file order and, within a file, line order. The `-l` flag changes the output
to file names for files with at least one match; when no file has a match, the
result is empty. When `-l` and `-n` appear together, the file-name output takes
precedence because there are no matching-line records to number.

| Test case | Input | Required output | Why |
| --- | --- | --- | --- |
| `oneFileNoMatchesVariousFlags` | Pattern `Gandalf`; flags `-n -l -x -i`; file `iliad.txt` | Empty string | No line matches the case-insensitive whole-line search, so `-l` has no filename to report. |
| `oneFileOneMatchFileFlagTakesPrecedenceOverLineFlag` | Pattern `ten`; flags `-n -l`; file `iliad.txt` | `iliad.txt` | `-l` reports the file name; `-n` does not add a line number to that name. |
| `multipleFilesSeveralMatchesFileFlagTakesPrecedenceOverLineNumberFlag` | Pattern `who`; flags `-n -l`; files `iliad.txt`, `midsummer-night.txt`, `paradise-lost.txt` | `iliad.txt`, then `paradise-lost.txt` | Only files with matches are listed, in the input order; `-n` does not number file names. |

For example, the second row returns the name `iliad.txt`, not `1:...`: the
exercise defines `-l` as outputting only file names. The third row also follows
the instruction to visit files in the order supplied. The exercise requires
one or more input files; it does not define behavior for an empty file list or
unknown flags, so this hint makes no claims about those inputs.
