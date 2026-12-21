# T442 sources

Fetched 2026-12-21 with the archive's own tool, from `/Users/nathan/Source/voynich-research` at revision 816e49d8 (clean):
`python3 -B tools/recover.py --ivtff --fetch-public --out /Users/nathan/Source/voynich-log/dl/ivtff`.
The tool fetches only the `opt_in_https` IVTFF items of `sources/acquisition.json` and checks each SHA-256 against it.
ZL3b-n and IT2a-n were copied from the archive (`voynich_20261028/data/`), not fetched.
Every digest below matches the acquisition plan and `sources/ivtff.csv`. The files stay in `dl/ivtff/` (gitignored) and are not committed.
They were read only by scripts run under `python3 -I`.

| File | URL | Bytes | SHA-256 |
|---|---|---:|---|
| CD2a-n.txt | https://www.voynich.nu/data/CD2a-n.txt | 132,833 | edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5 |
| FG2a-n.txt | https://www.voynich.nu/data/FG2a-n.txt | 264,787 | a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06 |
| GC2a-n.txt | https://www.voynich.nu/data/GC2a-n.txt | 314,916 | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |
| RF1b-e.txt | https://www.voynich.nu/data/RF1b-e.txt | 362,373 | e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782 |
| RF1b-er.txt | https://www.voynich.nu/data/RF1b-er.txt | 343,891 | eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2 |
| VT0e-n.txt | https://www.voynich.nu/data/VT0e-n.txt | 335,205 | e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426 |
| ZL3b-n.txt (archive copy) | https://www.voynich.nu/data/ZL3b-n.txt | 411,671 | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt (archive copy) | https://www.voynich.nu/data/IT2a-n.txt | 342,104 | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Credits and terms

The archive's NOTICE.md asks that each transcription keep the credits of its edition, read from the file header, and gives no
general license for the corpus. The IVTFF conversions are by René Zandbergen (voynich.nu). The readings are by their transcribers:
Prescott Currier and Mary D'Imperio (CD), William Friedman's First Study Group via Jim Reeds' 1994 file (FG), Glen Claston (GC, v101),
Takeshi Takahashi (IT, VT) and René Zandbergen with Gabriel Landini (ZL). RF is Zandbergen's reference file built from GC and ZL.
These notes quote no transcribed text beyond single glyph codes in the alphabet tables.
