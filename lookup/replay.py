"""Replay the two joins in The Horse and the Silversmith. Zeel Patel, 2026."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

SOURCES = [
    ('117ac604063d2ec5beef39bff30f5da588f87077', 'bed6ed6220bd4d3b0c76c03f1bb254d5b95f3a73e4e771f4545cbbd6e3bcba61'),
    ('26f972959e9555e6eb6ce6a7d8109af23eb56a28', '418ca33a5b878066e5c3c8efce3a3717bce492b637788e1028489fd83b319dc2'),
    ('45c700be6bf38a0af7974a5edf14e86bb0df6480', '80a36c9f1ee744fcfa243f2a5ba01fdadad9e1525800e4496015650df1a65189')
]

def ensure(test, reason):
    if not test:
        raise ValueError(reason)

def rows(index):
    version, digest = SOURCES[index]
    p = Path(version+'.csv')
    with p.open('rb') as f:
        ensure(hashlib.file_digest(f, 'sha256').hexdigest() == digest, 'Check download '+p.name)
    with p.open(encoding='utf-8-sig', newline='') as f:
        data = csv.reader(f, strict=True)
        head = next(data)
        fields = [head.index(key) for key in ('Object ID','Constituent ID','Artist Display Name','Artist Role','Artist Prefix','Artist Suffix')]
        for r in data:
            ensure(len(r)==len(head),'Wrong number of fields')
            yield tuple(r[n] if i<2 else r[n].strip() for i,n in enumerate(fields))

def summarize(buckets):
    totals = Counter()
    for k, hist in buckets.items():
        n = sum(hist.values())
        possible = math.comb(n,2)
        same = sum(math.comb(x,2) for x in hist.values())
        totals.update(keys=1,rows=n,full_ids=len(hist),ambiguous_keys=int(len(hist)>1),
                rows_in_ambiguous_keys=n if len(hist)>1 else 0,unavoidable_errors_if_one_answer_per_key=n-max(hist.values()),
                matching_pairs=possible,same_id_pairs=same,different_id_pairs=possible-same)
    return dict(totals)

def study():
    people = defaultdict(Counter)
    examples = {}
    original = {}
    singles = defaultdict(Counter)
    witnesses = {}
    c = Counter()
    for a, b in itertools.zip_longest(rows(0), rows(1)):
        ensure(a and b and a[0] == b[0] and a[0] not in original, 'Object order or uniqueness')
        obj, key, artist, role, prefix, suffix = a
        short = b[1]
        original[obj] = None
        ensure(short == key.replace('|','')[:-1], 'Transformation failed on '+obj)
        if not key:
            continue
        c['populated'] += 1
        if '|' in key:
            continue
        ensure(key.isascii() and key.isdecimal() and short, 'Check format '+obj)
        ensure(a[2:] == b[2:], 'Changed credit '+obj)
        original[obj] = a[1:]
        c['one_id'] += 1
        credit = (artist, role, prefix, suffix)
        people[key][credit] += 1
        examples.setdefault((key,credit), obj)
        singles[short][key] += 1
        if obj in ('39901','364'):
            witnesses[obj] = [a,b]
    c['all_objects'] = len(original)
    records = []
    hits = defaultdict(Counter)
    kept = defaultdict(Counter)
    newer = set()
    for a in rows(2):
        obj, short, *credit = a
        ensure(obj not in newer, 'Repeated ID in later file')
        newer.add(obj)
        if obj in witnesses:
            witnesses[obj].append(a)
        old = original.get(obj)
        if not old or short != old[0][:-1] or tuple(credit) != old[1:]:
            continue
        kept[short][old[0]] += 1
    for obj, old in original.items():
        if not old:
            continue
        key = old[0]
        alias = key[:-1]
        if alias not in people:
            continue
        hits[alias][key] += 1
        records.append((int(obj),int(key),int(alias)))
        c['match_in_older_directory'] += 1
        c['different_from_every_display_name_for_target'] += all(old[1] != a[0] for a in people[alias])
        c['neither_label_empty'] += bool(old[1] and all(a[0] for a in people[alias]))
    c['distinct_earlier_ids_returned'] = len(hits)
    c['distinct_original_ids_affected'] = sum(map(len,hits.values()))
    c['still_same_key_and_credit_in_last_export'] = sum(kept.get(k,{}).get(j,0) for k,h in hits.items() for j in h)
    def label(k):
        credit = people[k].most_common(1)[0][0]
        artist, role, before, after = credit
        return [' '.join(t for t in (before, artist, after) if t), int(examples[k,credit]), role]
    index = [[k,*label(k),*label(alias),count,kept.get(alias,{}).get(k,0)]
             for alias, hist in hits.items() for k, count in hist.items()]
    index.sort(key=lambda r:(-r[-2],int(r[0])))
    return {'counts':dict(c), 'all_single':summarize(singles), 'retained':summarize(kept),
            'witnesses':witnesses}, index, sorted(records), singles, kept

def write_csv(name, fields, data):
    with open(name, 'w', newline='', encoding='utf8') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(fields)
        out.writerows(data)

def run():
    args = argparse.ArgumentParser()
    args.add_argument('--download', action='store_true')
    if args.parse_args().download:
        for commit, _ in SOURCES:
            dest = Path(commit+'.csv')
            if not dest.exists():
                url = f'https://raw.githubusercontent.com/metmuseum/openaccess/{commit}/MetObjects.csv'
                urllib.request.urlretrieve(url, dest)
    report, index, matches, singles, kept = study()
    for filename, data in [('summary.json',report), ('index.json',index)]:
        with open(filename,'w',encoding='utf8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2 if filename.startswith('summary') else None)
            f.write('\n')
    write_csv('matches.csv', ['object_id','before','after'],matches)
    write_csv('groups.csv', ['short_key','full_id','rows_2021','retained_2026'],
              ([k,j,singles[k][j],kept[k][j]] for k in sorted(singles) for j in sorted(singles[k])))
    print(report['counts'])

if __name__=='__main__':
    run()
