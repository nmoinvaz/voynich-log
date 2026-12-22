| Case | Expected | Result |
|---|---|---|
| dry run by default | dry | pass |
| write: only the listed cells change, a second run is refused | applied | pass |
| last old value differs | untouched | pass |
| one old value differs by a space | untouched | pass |
| unknown id | untouched | pass |
| unknown column | untouched | pass |
| change to an id | untouched | pass |
| cell listed twice | untouched | pass |
| other file named | untouched | pass |
| ledger with other line ends | untouched | pass |

The source ledger is unchanged.
