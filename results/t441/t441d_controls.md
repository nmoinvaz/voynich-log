## T441d: law of abbreviation among content words

rho = Spearman(log count, length) over types with >= 3 tokens below the 50 commonest; rho_all keeps the commonest.

| Group | Text | Size | Stretches | Types | rho mean | rho range | rho_all mean |
|---|---|---|---:|---:|---:|---:|---:|
| class code | Roget-coded KJV | A | 5 | 474 | -0.228 | -0.245 to -0.207 | -0.362 |
| coined roots | Latin with Lingua Ignota roots | A | 5 | 590 | -0.183 | -0.254 to -0.150 | -0.290 |
| coined roots | German with Lingua Ignota roots | A | 5 | 509 | -0.110 | -0.156 to -0.060 | -0.277 |
| natural | Latin | A | 5 | 583 | -0.307 | -0.383 to -0.226 | -0.388 |
| natural | German | A | 5 | 498 | -0.293 | -0.371 to -0.246 | -0.413 |
| natural | Italian | A | 5 | 517 | -0.325 | -0.364 to -0.256 | -0.424 |
| natural | French | A | 5 | 451 | -0.331 | -0.341 to -0.308 | -0.453 |
| natural | Spanish | A | 5 | 468 | -0.230 | -0.292 to -0.189 | -0.350 |
| natural | English | A | 5 | 436 | -0.284 | -0.390 to -0.226 | -0.390 |
| natural | Portuguese | A | 5 | 480 | -0.244 | -0.261 to -0.208 | -0.356 |
| natural | Dutch | A | 5 | 505 | -0.278 | -0.384 to -0.237 | -0.399 |
| natural | Czech | A | 5 | 631 | -0.269 | -0.362 to -0.207 | -0.351 |
| natural | Polish | A | 5 | 623 | -0.241 | -0.257 to -0.224 | -0.333 |
| natural | Finnish | A | 5 | 595 | -0.227 | -0.248 to -0.183 | -0.307 |
| natural | Hungarian | A | 5 | 498 | -0.269 | -0.297 to -0.245 | -0.377 |
| natural | Romanian | A | 5 | 542 | -0.269 | -0.305 to -0.204 | -0.380 |
| natural | Swedish | A | 5 | 493 | -0.286 | -0.335 to -0.234 | -0.392 |
| natural | Croatian | A | 5 | 621 | -0.237 | -0.324 to -0.180 | -0.351 |
| natural | Lithuanian | A | 5 | 625 | -0.288 | -0.310 to -0.255 | -0.381 |
| competing | Naibbe verbose cipher | A | 4 | 663 | -0.113 | -0.133 to -0.068 | -0.142 |
| competing | Timm & Schinner generator | A | 1 | 618 | -0.166 | -0.166 to -0.166 | -0.248 |
| class code | Roget-coded KJV | B | 5 | 835 | -0.192 | -0.243 to -0.143 | -0.289 |
| coined roots | Latin with Lingua Ignota roots | B | 5 | 1179 | -0.125 | -0.161 to -0.109 | -0.190 |
| coined roots | German with Lingua Ignota roots | B | 5 | 956 | -0.093 | -0.132 to -0.068 | -0.194 |
| natural | Latin | B | 5 | 1150 | -0.295 | -0.344 to -0.249 | -0.352 |
| natural | German | B | 5 | 936 | -0.292 | -0.315 to -0.273 | -0.369 |
| natural | Italian | B | 5 | 962 | -0.342 | -0.358 to -0.310 | -0.406 |
| natural | French | B | 5 | 832 | -0.342 | -0.364 to -0.318 | -0.424 |
| natural | Spanish | B | 5 | 873 | -0.275 | -0.313 to -0.250 | -0.344 |
| natural | English | B | 5 | 754 | -0.284 | -0.326 to -0.251 | -0.364 |
| natural | Portuguese | B | 5 | 904 | -0.287 | -0.312 to -0.247 | -0.355 |
| natural | Dutch | B | 5 | 919 | -0.277 | -0.303 to -0.239 | -0.358 |
| natural | Czech | B | 5 | 1189 | -0.308 | -0.364 to -0.263 | -0.357 |
| natural | Polish | B | 5 | 1170 | -0.253 | -0.287 to -0.199 | -0.313 |
| natural | Finnish | B | 5 | 1240 | -0.252 | -0.289 to -0.190 | -0.301 |
| natural | Hungarian | B | 5 | 1047 | -0.267 | -0.295 to -0.241 | -0.334 |
| natural | Romanian | B | 5 | 993 | -0.264 | -0.287 to -0.224 | -0.335 |
| natural | Swedish | B | 5 | 901 | -0.280 | -0.306 to -0.260 | -0.357 |
| natural | Croatian | B | 5 | 1182 | -0.260 | -0.304 to -0.195 | -0.331 |
| natural | Lithuanian | B | 5 | 1271 | -0.247 | -0.293 to -0.218 | -0.303 |
| competing | Naibbe verbose cipher | B | 2 | 1464 | -0.141 | -0.141 to -0.140 | -0.162 |

Size A: highest natural rho -0.180; lowest class-code rho -0.245 (FAIL); lowest coined-roots rho -0.254 (FAIL).
Size B: highest natural rho -0.190; lowest class-code rho -0.243 (FAIL); lowest coined-roots rho -0.161 (pass).

Controls: FAIL (at least one positive group passes at each size).

