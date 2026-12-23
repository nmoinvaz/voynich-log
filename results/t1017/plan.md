# T1017 · Boundary handling census

Freeze [#620](https://github.com/nmoinvaz/voynich-log/issues/620) at 27b5db70.
The [fixture](fixture.txt) has a test line and its dot control.
The internal paragraph end is deliberately artificial. In a file
where that mark always ends a record, deleting it need not join any
real tokens. Check isolated marks with the same surrounding words
if a line filter masks another mark. Change the locator or wrapper
for readers of particular record types. Do not edit earlier scripts.

Inventory committed scripts T800 through T1007. Track the parser
responsible for each input, including shared readers. Exercise
importable parsers on the fixture. Where safe direct import is
unavailable, read the code and cite the source line. Identify scripts
that delegate, use only metadata, work with already split words or
do not process these inputs. Exclude decoding work. A word space
retains a boundary, a join fuses the neighboring pieces, and a drop
loses the record or marked material without joining it.

Count each joining script once across all marks. At most ten with
complete classification supports, more refutes. Incomplete
classification is undecided. For joins compare to the same parse
with the affected mark read as a word space. Give ZL3b and IT2a
A and B counts, one mark at a time and combined. Check the combined
T974 inventory against T1003. Link published findings and distinguish
parser effects from changes in a statistic. No scores are rerun.
Check an intentional classification flip. Verify all tables byte
for byte.
