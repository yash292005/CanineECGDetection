from model import *
import csv
def match(a,b,tol):
    i=j=0;errs=[]
    while i<len(a) and j<len(b):
        if abs(a[i]-b[j])<=tol:
            errs.append(abs(a[i]-b[j]));i+=1;j+=1
        elif a[i]<b[j]:i+=1
        else:j+=1
    return errs
def run():
    bank=json.loads((ROOT/'bank.json').read_text())
    rows=list(csv.DictReader(open(ROOT/'results.csv')))
    with open(ROOT/'summary.txt','w') as f:
        count=sum(len(r['ref']) for r in bank)
        found=sum(len(r['found'] or []) for r in bank)
        for tol in [.01,.02,.04,.08]:
            errors=[e for r in bank for e in match(r['ref'],r['found'] or [],tol)]
            print('tolerance, matches, reference, detected, median and p95 abs. error (s)',tol,len(errors),count,found,np.percentile(errors,[50,95]),file=f)
        draws=np.random.default_rng(44).integers(0,17,(10000,17))
        def score(mode):
            return np.array([np.mean([r['prediction']==r['label'] for r in rows if r['mode']==mode and int(r['dog'])==d]) for d in range(1,18)])
        for m in ('full','timing','direct','rate','small','speed','jpeg'):
            s=score(m)
            print(m, s.mean(),np.percentile(s[draws].mean(1),[2.5,97.5]),'difference vs full',np.percentile((s-score('full'))[draws].mean(1),[2.5,97.5]),file=f)
if __name__=='__main__':run()
