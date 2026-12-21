"""Generate docs/data_dictionary.md and the per-domain Mermaid ER diagrams (docs/erd/) from diagrams/schema.dbml.
Usage (repo root):  python scripts/generate_docs.py
"""
import re, collections
from dbml import parse, ROOT

tables, refs = parse()
groups = collections.OrderedDict()
for t, d in tables.items():
    groups.setdefault(d['group'], []).append(t)
fkcols = collections.defaultdict(set)
for r in refs:
    fkcols[r['child']].update(r['cols'])

DESC = {
 'Organization & Employees': 'Branches, departments, employees, their employment type (full-time, part-time, contract), roles (sales rep, tech support) and dependents.',
 'Customers & Loyalty': 'Customers (individual or corporate), addresses, phones and loyalty accounts.',
 'Products, Suppliers & Audit': 'Product catalog with categories and bill of materials, suppliers, supply agreements and audits.',
 'Inventory & Sales': 'Warehouses, stock levels, sales orders with their lines, and the stock reserved for open orders.',
 'Payments & Shipping': 'Payments (cash, card, wallet, bank transfer), delivery companies, shipments and split shipment lines.',
 'Purchasing & Reviews': 'Purchase orders to suppliers and customer product reviews.',
 'Promotions & Training': 'Campaigns and offers per branch, training courses, enrollments and certificates.',
}

# ---------------------------------------------------------------- data dictionary
def pretty(flags):
    out = []
    for f in flags:
        f = {'pk': 'PK', 'increment': 'IDENTITY', 'not null': 'NOT NULL', 'unique': 'UNIQUE'}.get(f, f)
        if f.startswith('default:'):
            f = 'DEFAULT ' + f.split(':', 1)[1].strip()
        out.append(f)
    return ', '.join(out)

dd = ['# Data Dictionary\n',
      f'> Auto-generated from [`diagrams/schema.dbml`](../diagrams/schema.dbml): **{len(tables)} tables**, **{len(refs)} foreign keys**. '
      'Regenerate with `python scripts/generate_docs.py`. CHECK constraints are in the SQL scripts '
      '(see [`sql/02_constraints`](../sql/02_constraints); cross-row business rules are discussed in [`schema_review.md`](schema_review.md) and checked with verification queries).\n']
for g, ts in groups.items():
    dd.append(f'\n## {g}\n')
    for t in ts:
        d = tables[t]
        comp = f'  \nPrimary key: `({", ".join(d["pk"])})`' if len(d['pk']) > 1 else ''
        extra = [u for u in d['uniques'] if len(u) > 1]
        if extra:
            comp += '  \nUnique: ' + ', '.join(f'`({", ".join(u)})`' for u in extra)
        dd.append(f'\n### `{t}`{comp}\n')
        dd.append('| Column | Type | Constraints | References |\n|---|---|---|---|')
        by = collections.defaultdict(list)
        for r in refs:
            if r['child'] == t:
                for c in r['cols']:
                    by[c].append(f"{r['parent']}({', '.join(r['pcols'])})")
        for c in d['cols']:
            fl = pretty(c['flags'])
            if len(d['pk']) > 1 and c['name'] in d['pk']:
                fl = (fl + ', PK (part)').strip(', ')
            dd.append(f"| {c['name']} | {c['type']} | {fl} | {', '.join(dict.fromkeys(by[c['name']]))} |")
(ROOT / 'docs' / 'data_dictionary.md').write_text('\n'.join(dd) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- mermaid
def entity(name, stub=False):
    d = tables[name]
    out = [f'    {name} {{']
    for c in d['cols']:
        isp = c['name'] in d['pk']
        if stub and not isp:
            continue
        keys = [k for k, f in (('PK', isp), ('FK', c['name'] in fkcols[name]), ('UK', [c['name']] in d['uniques'])) if f]
        out.append(f"        {re.sub(r'[(].*', '', c['type'])} {c['name']}" + (' ' + ', '.join(keys) if keys else ''))
    out.append('    }')
    return '\n'.join(out)

def nullable(t, col):
    c = next(x for x in tables[t]['cols'] if x['name'] == col)
    return not ('not null' in c['flags'] or 'pk' in c['flags'])

def rel(r):
    ch, pa, cc = r['child'], r['parent'], r['cols']
    label = '+'.join(cc)
    if set(tables[ch]['pk']) <= set(cc):                    # FK covers the whole PK -> 1:1 subtype
        return f'    {pa} ||--o| {ch} : "{label}"'
    mand = not any(nullable(ch, c) for c in cc)
    return f'    {pa} {"||" if mand else "|o"}--o{{ {ch} : "{label}"'

outdir = ROOT / 'docs' / 'erd'
outdir.mkdir(exist_ok=True)
for f in outdir.glob('*.md'):
    f.unlink()
ids = {g: f'D{i+1}' for i, g in enumerate(groups)}
cross = collections.Counter()
group_of = {t: d['group'] for t, d in tables.items()}
for r in refs:
    if group_of[r['child']] != group_of[r['parent']]:
        cross[(group_of[r['child']], group_of[r['parent']])] += 1
flow = ['```mermaid', 'flowchart LR']
for g, ts in groups.items():
    flow.append(f'    {ids[g]}["{g}<br/>{len(ts)} tables"]')
for (a, b), n in cross.items():
    flow.append(f'    {ids[a]} -->|{n} FK| {ids[b]}')
flow.append('```')
index = ['# Entity-Relationship Diagrams by Domain\n',
         'The schema is split into seven domains so every diagram stays readable. Tables from other domains appear as compact boxes '
         '(primary key only) wherever a foreign key crosses a domain boundary. Diagrams are generated from '
         '[`schema.dbml`](../../diagrams/schema.dbml) with `python scripts/generate_docs.py`; GitHub renders them automatically.\n',
         '**Notation:** `||` exactly one, `|o` zero or one, `o{` zero or many. `PK` primary key, `FK` foreign key, `UK` unique.\n',
         '## Domain map\n'] + flow + ['\n*Arrows point from the domain that holds the foreign key to the domain it references.*\n',
                                     '## Domains\n', '| # | Domain | Tables | Diagram |', '|---|---|---|---|']
for i, (g, ts) in enumerate(groups.items(), 1):
    fn = f"{i:02d}_{re.sub(r'[^a-z]+', '_', g.lower()).strip('_')}.md"
    index.append(f'| {i} | {g} | {len(ts)} | [{fn}]({fn}) |')
    inside = set(ts)
    drel = [r for r in refs if r['child'] in inside]
    stubs = sorted({r['parent'] for r in drel if r['parent'] not in inside})
    page = [f'# {i}. {g}\n', DESC[g] + '\n', '```mermaid', 'erDiagram']
    page += [entity(t) for t in ts] + [entity(t, True) for t in stubs] + [rel(r) for r in drel] + ['```\n']
    page.append('**Tables in this domain:** ' + ', '.join(f'`{t}`' for t in ts) + '.\n')
    if stubs:
        page.append('**Referenced from other domains:** ' + ', '.join(f'`{t}`' for t in stubs) + '.\n')
    page.append('Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)\n')
    (outdir / fn).write_text('\n'.join(page), encoding='utf-8')
(outdir / 'README.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
print(len(tables), 'tables,', len(refs), 'FKs;', {g: len(t) for g, t in groups.items()})
