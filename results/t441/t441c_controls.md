## T441c: invented roots inside a natural grammar (Lingua Ignota model)

Lingua Ignota words parsed from the 1895 edition: 621 (of about 1,011; OCR misses the rest). Sample: aigonz, aiegauz, ziiuenz, liuionz, diuueliz, ispariz, inimois, vanix, peuearrez, korzinthio, falschin, sonziz.

Example, Latin Genesis 1:1 relexified: in pidiuziao orincbioit ziiuenzus forinzum et liuionzam liuionza autem erat

S = JSD (bits) of type-level symbol unigrams, top 100 types vs ranks 101-1,100. MF = T402 end lock.

| Text | Size | Stretches | S mean | S range | MF mean |
|---|---|---:|---:|---:|---:|
| Latin with Lingua Ignota roots | A | 5 | 0.0274 | 0.0215 to 0.0347 | 0.385 |
| German with Lingua Ignota roots | A | 5 | 0.0285 | 0.0238 to 0.0354 | 0.363 |
| Latin | A | 5 | 0.0204 | 0.0132 to 0.0297 | 0.347 |
| German | A | 5 | 0.0409 | 0.0356 to 0.0488 | 0.371 |
| Italian | A | 5 | 0.0356 | 0.0301 to 0.0379 | 0.413 |
| French | A | 5 | 0.0447 | 0.0382 to 0.0524 | 0.411 |
| Spanish | A | 5 | 0.0318 | 0.0196 to 0.0494 | 0.376 |
| English | A | 5 | 0.0251 | 0.0220 to 0.0277 | 0.419 |
| Portuguese | A | 5 | 0.0339 | 0.0207 to 0.0479 | 0.376 |
| Dutch | A | 5 | 0.0232 | 0.0148 to 0.0317 | 0.432 |
| Czech | A | 5 | 0.0319 | 0.0219 to 0.0479 | 0.354 |
| Polish | A | 5 | 0.0234 | 0.0149 to 0.0318 | 0.351 |
| Finnish | A | 5 | 0.0178 | 0.0139 to 0.0232 | 0.322 |
| Hungarian | A | 5 | 0.0275 | 0.0218 to 0.0378 | 0.309 |
| Romanian | A | 5 | 0.0286 | 0.0174 to 0.0432 | 0.374 |
| Swedish | A | 5 | 0.0262 | 0.0162 to 0.0306 | 0.351 |
| Croatian | A | 5 | 0.0178 | 0.0106 to 0.0278 | 0.356 |
| Lithuanian | A | 5 | 0.0205 | 0.0171 to 0.0244 | 0.427 |
| Naibbe verbose cipher | A | 4 | 0.0363 | 0.0339 to 0.0418 | 0.742 |
| Timm & Schinner generator | A | 1 | 0.0374 | 0.0374 to 0.0374 | 0.716 |
| Latin with Lingua Ignota roots | B | 5 | 0.0287 | 0.0246 to 0.0322 | 0.383 |
| German with Lingua Ignota roots | B | 5 | 0.0318 | 0.0241 to 0.0379 | 0.359 |
| Latin | B | 5 | 0.0188 | 0.0102 to 0.0340 | 0.342 |
| German | B | 5 | 0.0473 | 0.0360 to 0.0638 | 0.363 |
| Italian | B | 5 | 0.0383 | 0.0361 to 0.0433 | 0.412 |
| French | B | 5 | 0.0443 | 0.0369 to 0.0539 | 0.404 |
| Spanish | B | 5 | 0.0319 | 0.0242 to 0.0386 | 0.377 |
| English | B | 5 | 0.0266 | 0.0203 to 0.0328 | 0.420 |
| Portuguese | B | 5 | 0.0342 | 0.0291 to 0.0399 | 0.379 |
| Dutch | B | 5 | 0.0257 | 0.0191 to 0.0310 | 0.430 |
| Czech | B | 5 | 0.0315 | 0.0250 to 0.0405 | 0.357 |
| Polish | B | 5 | 0.0215 | 0.0135 to 0.0254 | 0.354 |
| Finnish | B | 5 | 0.0182 | 0.0080 to 0.0276 | 0.322 |
| Hungarian | B | 5 | 0.0304 | 0.0255 to 0.0384 | 0.306 |
| Romanian | B | 5 | 0.0272 | 0.0236 to 0.0315 | 0.376 |
| Swedish | B | 5 | 0.0259 | 0.0192 to 0.0315 | 0.344 |
| Croatian | B | 5 | 0.0199 | 0.0139 to 0.0229 | 0.359 |
| Lithuanian | B | 5 | 0.0221 | 0.0154 to 0.0286 | 0.432 |
| Naibbe verbose cipher | B | 2 | 0.0402 | 0.0374 to 0.0430 | 0.741 |

Size A: highest natural S 0.0524; lowest positive S 0.0215; highest positive MF 0.411 (V = 0.777).
Size B: highest natural S 0.0638; lowest positive S 0.0241; highest positive MF 0.416 (V = 0.777).

Controls: FAIL. MF rule: invented roots do not reach the end lock.

