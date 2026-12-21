"""Check the two releases on June 14 and replay optional historical ranges. Zeel Patel."""
import argparse
import csv
import hashlib
import io
import itertools
from pathlib import Path
import urllib.request

HERE = Path(__file__).resolve().parent
WITNESSES = ['1','2','10','34','35','36']
PAIR = [
    ('117ac604063d2ec5beef39bff30f5da588f87077','bed6ed6220bd4d3b0c76c03f1bb254d5b95f3a73e4e771f4545cbbd6e3bcba61'),
    ('26f972959e9555e6eb6ce6a7d8109af23eb56a28','418ca33a5b878066e5c3c8efce3a3717bce492b637788e1028489fd83b319dc2'),
]


def url(sha):
    return f'https://media.githubusercontent.com/media/metmuseum/openaccess/{sha}/MetObjects.csv'


def check(ok, error):
    if not ok:
        raise ValueError(error)


def inspect(data):
    text = data.decode('utf-8-sig', errors='replace')
    records = csv.DictReader(io.StringIO(text))
    field = next((k for k in records.fieldnames if k in ('Constiuent ID','Constituent ID')), '')
    cells = {r['Object ID']:(r.get(field, '') if field else '') for r in records if r['Object ID'] in WITNESSES}
    check(all(i in cells for i in WITNESSES), 'Missing witnesses')
    return [field]+[cells[i] for i in WITNESSES]+[hashlib.sha256(data).hexdigest()]


def retrieve(sha):
    request = urllib.request.Request(url(sha),headers={'Range':'bytes=0-16383'})
    with urllib.request.urlopen(request,timeout=30) as response:
        return response.read(16384)


def timeline(live=False):
    with (HERE/'timeline.csv').open() as f:
        table = list(csv.reader(f))[1:]
    check(len(table)==len({row[1] for row in table})==298, 'Incomplete history')
    for stamp, sha, field, *cells in table:
        if live:
            check(inspect(retrieve(sha)) == [field]+cells, f'Different prefix: {sha}')
        good = ['164292','1079','1080','1082','1083|162539','1085']
        short = [value.replace('|','')[:-1] for value in good]
        valid = [good,short] if field else [['']*6]
        check(cells[:-1] in valid, f'Unexpected values on {stamp}')
    for key,entries in itertools.groupby(table,key=lambda r:(r[2],r[3])):
        entries=list(entries)
        print(entries[0][0], len(entries), 'revisions', key)


def compare(paths):
    for path, (_, expected) in zip(paths, PAIR,strict=True):
        with path.open('rb') as data:
            check(hashlib.file_digest(data,'sha256').hexdigest()==expected,
                  f'Wrong file: {path}')
    summary = dict(single=0,multiple=0,empty=0,exact=0)
    seen = set()
    with paths[0].open(encoding='utf-8-sig',newline='') as before, \
         paths[1].open(encoding='utf-8-sig',newline='') as after:
        a,b = csv.reader(before,strict=True), csv.reader(after,strict=True)
        header = next(a)
        check(header==next(b), 'Schema differs')
        ids, obj, names = (header.index(k) for k in ('Constituent ID','Object ID','Artist Display Name'))
        for x,y in zip(a,b,strict=True):
            check(len(header)==len(x)==len(y), 'Malformed row')
            check(x[obj]==y[obj] and x[obj] not in seen, f'Object mismatch {x[obj]}')
            seen.add(x[obj])
            if not x[ids]:
                check(not y[ids],f'Unexpected value on {x[obj]}')
                summary['empty']+=1
                continue
            parts = x[ids].split('|')
            check(len(parts)==len(x[names].split('|')) and all(s.isdecimal() for s in parts),
                  f'Invalid IDs on {x[obj]}')
            summary['single' if len(parts)==1 else 'multiple']+=1
            check(''.join(parts)[:-1]==y[ids], f'Formula fails on {x[obj]}')
            summary['exact']+=1
    print(len(seen),summary)
    check(summary==dict(single=180382,multiple=93449,empty=202183,exact=273831),'Different counts')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true',help='Recheck each of 298 pinned ranges')
    p.add_argument('--pair',type=Path,nargs=2,metavar=('BEFORE','AFTER'))
    p.add_argument('--fetch-pair',action='store_true',help='Download and compare the two June releases')
    args=p.parse_args()
    timeline(args.live)
    if args.fetch_pair:
        args.pair=[Path('before.csv'),Path('after.csv')]
        for target,(sha,_) in zip(args.pair,PAIR):
            if not target.exists():
                urllib.request.urlretrieve(url(sha),target)
    if args.pair:
        compare(args.pair)
