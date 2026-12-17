import csv,sys,collections,os
with open(sys.argv[1],encoding='utf-8',newline='') as f:
    r=csv.DictReader(f); assert r.fieldnames==['category','name','lat','lon','source']
    counts=collections.Counter()
    for row in r:
        assert row['name'].strip() and row['source'].strip()
        assert 50.7<=float(row['lat'])<=53.7 and 3.2<=float(row['lon'])<=7.3
        counts[row['category']]+=1
assert set(counts)=={'Huisarts','Apotheek','Tandarts','Supermarkt'}
assert min(counts.values())>=50 and sum(counts.values())<=50000
assert os.path.getsize(sys.argv[1])<=8000000
if os.path.exists('voorzieningen.csv'):
    with open('voorzieningen.csv',encoding='utf-8') as f: old=collections.Counter(r['category'] for r in csv.DictReader(f))
    assert all(counts[k]>=v*.7 for k,v in old.items())
print(dict(counts))
