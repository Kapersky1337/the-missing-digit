import sqlite3, csv, io, json, pathlib
from replay import SOURCES
db=sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE old(o INTEGER PRIMARY KEY,i INTEGER,n TEXT);
CREATE TABLE new(o INTEGER PRIMARY KEY,i TEXT,n TEXT);
CREATE TABLE last(o INTEGER PRIMARY KEY,i TEXT,n TEXT);
''')
for (file,_), table in zip(SOURCES,['old','new','last']):
    with open(file+'.csv',encoding='utf-8-sig',newline='') as f:
        def produce():
            for r in csv.DictReader(f):
                k=r['Constituent ID']
                if table=='old' and not k.isdecimal():continue
                yield r['Object ID'], k, r['Artist Display Name'].strip()
        db.executemany(f'INSERT INTO {table} VALUES (?,?,?)',produce())
db.executescript('''
CREATE INDEX oi ON old(i);
CREATE VIEW joins AS SELECT old.o AS oid,old.i AS src, CAST(new.i AS INTEGER) AS dst
 FROM old JOIN new USING (o)
 WHERE old.n=new.n AND old.i != new.i AND EXISTS (SELECT 1 FROM old d WHERE d.i=new.i)
 AND NOT EXISTS (SELECT 1 FROM old d WHERE d.i=new.i AND d.n=old.n);
''')
out=io.StringIO()
w=csv.writer(out,lineterminator='\n')
w.writerow(['object_id','before','after'])
w.writerows(db.execute('SELECT * FROM joins ORDER BY oid'))
assert out.getvalue()==pathlib.Path('matches.csv').read_text()
print(db.execute('select count(*), count(distinct src),count(distinct dst) from joins').fetchone())
print('Same key and display name (role, prefix and suffix unrestricted)', db.execute('select count(*) from joins j join last l on l.o=j.oid and j.dst=l.i join old b on b.o=l.o and b.n=l.n').fetchone())
print(db.execute('''WITH hist AS (SELECT new.i dst,old.i src,count(*) n FROM old JOIN new USING (o) GROUP BY new.i,old.i)
SELECT SUM(a.n*b.n) FROM hist a JOIN hist b ON a.dst=b.dst AND a.src<b.src''').fetchone())
