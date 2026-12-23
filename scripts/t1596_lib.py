"""Readers for the IVTFF editions and the 1998 interlinear files."""
import gzip
import re

LOCUS = re.compile(r"^<([^.<>]+)\.([^,<>]+),([^<>]+)>\s*(.*)$")
EVT = re.compile(r"^<([^.<>]+)\.([^;<>]+);(\w)>\s*(.*)$")
UNIT = re.compile(r"[@&]\d+;|<->|<~>|.")
CUTS = {".", ",", "<->", "<~>"}


def split_units(text, cuts):
    """Return the native units and a map from unit offset to the cut marks found there."""
    units, found = [], {}
    for token in UNIT.findall(text):
        if token in cuts:
            found.setdefault(len(units), []).append(token)
        else:
            units.append("@" + token[1:] if len(token) > 1 else token)
    return units, found


def ivtff(path, braces=True):
    """Yield (folio, locus, type, units, cuts, raw) for each locus of an IVTFF file."""
    for line in path.read_bytes().decode("latin-1").splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        folio, number, kind, raw = match.groups()
        text = re.sub(r"<!.*?>|<%>|<\$>|\s", "", raw)
        text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
        if braces:
            text = re.sub(r"[{}]", "", text)
        units, cuts = split_units(text, CUTS)
        yield folio, f"{folio}.{number}", kind, units, cuts, raw


def interlinear(path):
    """Yield (folio, locator, reader, units, cuts, raw) for each record of a 1998 file."""
    for line in gzip.decompress(path.read_bytes()).decode("latin-1").splitlines():
        match = EVT.match(line)
        if not match:
            continue
        folio, number, reader, raw = match.groups()
        text = re.sub(r"\{[^}]*\}|[!%\s]", "", raw)
        units, cuts = split_units(text, {".", ",", "-", "="})
        yield folio, f"{folio}.{number}", reader, units, cuts, raw
