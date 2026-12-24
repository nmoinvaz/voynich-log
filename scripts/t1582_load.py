"""IVTFF loader for the T1582 recount. brace='delete' drops letters inside {...}, 'keep' keeps them."""
import os
import re

DL = os.path.expanduser('~/Source/voynich-log/dl')


def read(name, brace='delete'):
    pages, lines = {}, []
    page = None
    with open(os.path.join(DL, 'ivtff', name), encoding='latin-1') as fh:
        for raw in fh:
            if raw.startswith('#'):
                continue
            m = re.match(r'<(f\w+)>\s*(.*)', raw)
            if m:
                page = m.group(1)
                pages[page] = dict(re.findall(r'\$(\w)=(\S)', m.group(2)))
                continue
            m = re.match(r'<(f\w+)\.(\w+),(.)(\w)(\w)[^>]*>\s+(.*)', raw)
            if not m or m.group(4) != 'P':
                continue
            text = m.group(6).strip()
            start = '<%>' in text
            end = '<$>' in text
            text = re.sub(r'<!.*?>', '', text)
            text = re.sub(r'<->|<~>', '.', text)
            text = re.sub(r'<[^>]*>', '', text)
            text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
            if brace == 'delete':
                text = re.sub(r'\{[^}]*\}', '', text)
            text = re.sub(r'@\d+;', '?', text)
            words = [w for w in re.split(r'[.,]', text.strip()) if re.fullmatch('[a-z]+', w)]
            if words:
                lines.append({'page': m.group(1), 'words': words, 'start': start, 'end': end, 'type': m.group(4) + m.group(5)})
    return pages, lines


def hands(reading, brace='delete'):
    """Lines per group, with page info taken from ZL."""
    info, _ = read('ZL3b-n.txt')
    _, lines = read({'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}[reading], brace)
    out = {g: [] for g in ('all', '1', '2', '3', '5', 'A-1')}
    for ln in lines:
        pi = info.get(ln['page'], {})
        h, lang = pi.get('H'), pi.get('L')
        ln['lang'] = lang
        if lang not in ('A', 'B'):
            continue
        out['all'].append(ln)
        if h in (None, '@') or ln['page'] == 'f115r':
            continue
        if h in out:
            out[h].append(ln)
        if lang == 'A' and h != '1':
            out['A-1'].append(ln)
    return out


def layout_words(lines, lay):
    return [w for ln in lines if ln['lang'] == lay for w in ln['words'] if len(w) >= 2]
