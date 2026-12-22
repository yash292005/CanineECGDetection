from report import *
import csv
from collections import Counter
import tempfile
def audit():
    bank=json.loads((ROOT/'bank.json').read_text())
    cases=json.loads((ROOT/'cases/index.json').read_text())
    with open(ROOT/'results.csv') as file:results=list(csv.DictReader(file))
    byid={r['id']:r for r in bank}
    assert len(byid)==272 and len(results)==1904
    output=[]
    for row in results:
        r=byid[row['id']]
        if row['nearest']:assert byid[row['nearest']]['dog']!=r['dog']
        if row['mode']=='full' and row['status']=='match':
            near=search(r['found'],r['x'][0],cases)
            output.append([r['id'],r['label']]+[t for d,c in near[:3] for t in (c['id'],round(d,5))])
    with open(ROOT/'gallery_audit.csv','w') as file:
        w=csv.writer(file);w.writerow('query reference first d1 second d2 third d3'.split());w.writerows(output)
    print(Counter(o[2] for o in output))
    assert all((ROOT/'cases'/c['figure']).exists() for c in cases)
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'blank.png'
        for color in ('white','black'):
            Image.new('RGB',(1200,200),color).save(f)
            assert compare(f)['status']=='unreadable'
        assert compare(f,flag='good')['status']=='not routed'
    for r in bank:
        if r['x']:
            nearest=rank(r['x'],[b for b in bank if b['x'] and b['dog']!=r['dog']])[2]
            assert all(byid[i]['dog']!=r['dog'] for i,_,_ in nearest)
    report(ROOT/'images/D01_000.png',8,'bad',1,ROOT/'comparison.html')
if __name__=='__main__':audit()
