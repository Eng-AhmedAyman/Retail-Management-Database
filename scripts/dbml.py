"""Minimal DBML parser for this project (tables, columns, indexes, refs, domain groups)."""
import re, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
DBML = ROOT / 'diagrams' / 'schema.dbml'


def split_flags(raw):
    return [f.strip() for f in re.split(r',\s*(?=(?:pk|increment|not null|null|unique|default)\b)', raw or '') if f.strip()]


def parse(path=DBML):
    tables = collections.OrderedDict()
    refs, group = [], None
    lines = pathlib.Path(path).read_text(encoding='utf-8').split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        m = re.match(r'// ===== (.+?) =====', line)
        if m:
            group = None if m.group(1).startswith(('Foreign', 'Review v2')) else m.group(1)
        m = re.match(r'Table (\w+) \{', line)
        if m:
            name, cols, idx = m.group(1), [], []
            i += 1
            while lines[i].rstrip() != '}':
                l = lines[i].strip()
                if l.startswith('indexes'):
                    block = l
                    if not l.endswith('}'):
                        while not lines[i].strip() == '}':
                            i += 1; block += ' ' + lines[i].strip()
                    for cols_, fl in re.findall(r'\(([^)]*)\)\s*\[([^\]]*)\]', block):
                        idx.append(([c.strip() for c in cols_.split(',')], split_flags(fl)))
                elif l and not l.startswith('//'):
                    mm = re.match(r"(\w+) ([\w\(\),]+)\s*(?:\[(.*)\])?$", l)
                    if mm:
                        cols.append({'name': mm.group(1), 'type': mm.group(2), 'flags': split_flags(mm.group(3))})
                i += 1
            pk = [c['name'] for c in cols if 'pk' in c['flags']]
            uniques = []
            for c in cols:
                if 'unique' in c['flags']: uniques.append([c['name']])
            for cs, fl in idx:
                if 'pk' in fl: pk = cs
                elif 'unique' in fl: uniques.append(cs)
            tables[name] = {'group': group, 'cols': cols, 'pk': pk, 'uniques': uniques}
        m = re.match(r'Ref: (\w+)\.(\(?[\w, ]+\)?) > (\w+)\.(\(?[\w, ]+\)?)', line)
        if m:
            refs.append({'child': m.group(1), 'cols': [x.strip() for x in m.group(2).strip('()').split(',')],
                         'parent': m.group(3), 'pcols': [x.strip() for x in m.group(4).strip('()').split(',')]})
        i += 1
    return tables, refs
