from model import *
import csv,io
def build():
    rows=[]
    (ROOT/'images').mkdir(exist_ok=True)
    for dog in range(1,18):
        def read(name):return np.loadtxt(ROOT/f'source/{name}_Dog_{dog:02}.txt',skiprows=14)
        y=read('electrography');p=read('peaks')/500
        starts=[t for t in range(0,len(y)//500-7,8) if ((p>=t)&(p<t+8)).sum()>=5]
        for j in np.linspace(0,len(starts)-1,16,dtype=int):
            t=starts[j];q=p[(p>=t)&(p<t+8)]-t;r,c=stats(q)
            id=f'D{dog:02}_{t:03}';im=render(y[t*500:(t+8)*500])
            im.save(ROOT/f'images/{id}.png')
            try:x,b=extract(im);x=x.tolist();b=b.tolist()
            except ValueError:x=b=None
            rows.append(dict(id=id,dog=dog,start=t,label=group(r,c),rate=r,cv=c,ref=q.tolist(),x=x,found=b))
    (ROOT/'bank.json').write_text(json.dumps(rows,indent=1))
    return rows
def evaluate(rows):
    results=[]
    for a in rows:
        bank=[b for b in rows if b['dog']!=a['dog'] and b['x']]
        im=Image.open(ROOT/('images/'+a['id']+'.png'))
        buf=io.BytesIO();im.save(buf,format='JPEG',quality=35);buf.seek(0)
        for mode in ['full','rate','timing','direct','jpeg','small','speed']:
            try:
                if mode=='jpeg':x,p=extract(Image.open(buf))
                elif mode=='small':x,p=extract(im.resize((800,140)))
                elif mode=='speed':x,p=extract(im,7.2)
                elif a['x']:x,p=np.array(a['x']),a['found']
                else:raise ValueError()
                pred,n,near=rank(x,bank,mode)
                if mode=='direct':pred=group(*x[:2])
                status='review' if n<3 or near[0][2]>1.5 else 'match'
                if mode=='direct':status='rule'
                rec=[pred,status,*x,n,near[0][0],near[0][2],len(p)]
            except ValueError:rec=['Reject','reject']+['']*8
            results.append([a['id'],a['dog'],a['label'],mode,*rec])
    with open(ROOT/'results.csv','w') as f:
        w=csv.writer(f);w.writerow('id dog label mode prediction status rate cv gap width votes nearest distance count'.split());w.writerows(results)
if __name__=='__main__':evaluate(build())
