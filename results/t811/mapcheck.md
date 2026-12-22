# T811 map check: the served files against T742's values

## FG2a: pass

| Value | T742 | Native file, T742's reader | Served file | Same |
|---|---|---|---|---|
| seven pairs: rows | 3190 | 3190 | 3190 | yes |
| seven pairs: pages | 194 | 194 | 194 | yes |
| seven pairs: total | 636 | 636 | 636 | yes |
| seven pairs: expected | 367.4334 | 367.4334 | 367.4334 | yes |
| seven pairs: counts | 87, 107, 130, 120, 74, 64, 54 | 87, 107, 130, 120, 74, 64, 54 | 87, 107, 130, 120, 74, 64, 54 | yes |
| seven pairs: exp_by_pair | 63.6, 74.2, 63.4, 69.0, 49.7, 21.7, 25.9 | 63.6, 74.2, 63.4, 69.0, 49.7, 21.7, 25.9 | 63.6, 74.2, 63.4, 69.0, 49.7, 21.7, 25.9 | yes |
| map check: aligned | 2362 | 2362 | 2362 | yes |
| map check: unmapped | 5 | 5 | 5 | yes |
| map check: agree8 | 2338 | 2338 | 2338 | yes |
| map check: agree12 | 2331 | 2331 | 2331 | yes |
| map check: confusion | 23 cells, sum 2362 | 23 cells, sum 2362 | 23 cells, sum 2362 | yes |
| openers: lines | 3919 | - | 3919 | yes |
| openers: first_token_skipped | 22 | - | 22 | yes |
| openers: no_opener | 0 | - | 0 | yes |
| openers: classes | 12 cells, sum 3919 | - | 12 cells, sum 3919 | yes |

Served file sha256 `5b6212d037eae0536c0a74685d17e191ad9ee53c9e261965484f786cad0f5f14`, the same on a second build: True. Gap flags added: 639.
The loaders drop any word with an unreadable unit (254 of 33,233). Read that way, the seven-pair total is 632 against 366.9 over 3,190 rows. This is not part of the check.

## CD2a: pass (beside only)

| Value | T742 | Native file, T742's reader | Served file | Same |
|---|---|---|---|---|
| seven pairs: rows | 1932 | 1932 | 1932 | yes |
| seven pairs: pages | 131 | 131 | 131 | yes |
| seven pairs: total | 427 | 427 | 427 | yes |
| seven pairs: expected | 243.8033 | 243.8033 | 243.8033 | yes |
| seven pairs: counts | 55, 45, 100, 85, 58, 45, 39 | 55, 45, 100, 85, 58, 45, 39 | 55, 45, 100, 85, 58, 45, 39 | yes |
| seven pairs: exp_by_pair | 35.6, 31.9, 53.3, 49.7, 36.0, 18.0, 19.4 | 35.6, 31.9, 53.3, 49.7, 36.0, 18.0, 19.4 | 35.6, 31.9, 53.3, 49.7, 36.0, 18.0, 19.4 | yes |
| map check: aligned | 1382 | 1382 | 1382 | yes |
| map check: unmapped | 5 | 5 | 5 | yes |
| map check: agree8 | 1344 | 1344 | 1344 | yes |
| map check: agree12 | 1342 | 1342 | 1342 | yes |
| map check: confusion | 30 cells, sum 1382 | 30 cells, sum 1382 | 30 cells, sum 1382 | yes |
| openers: lines | 2175 | - | 2175 | yes |
| openers: first_token_skipped | 14 | - | 14 | yes |
| openers: no_opener | 0 | - | 0 | yes |
| openers: classes | 12 cells, sum 2175 | - | 12 cells, sum 2175 | yes |

Served file sha256 `bd61a9dfeaa116f686b2474c71904bf82fbe5702d0fb6aff44e84d6710bdeeaf`, the same on a second build: True. Gap flags added: 507.
The loaders drop any word with an unreadable unit (165 of 16,231). Read that way, the seven-pair total is 422 against 242.6 over 1,932 rows. This is not part of the check.

