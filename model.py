"""Single-strip ECG pattern retrieval. No diagnostic use."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import find_peaks
from scipy.ndimage import median_filter,gaussian_filter1d
import json, argparse
ROOT=Path(__file__).resolve().parent
def group(rate,cv):
    if cv>=.16:return 'Variable'
    if rate<105:return 'Lower'
    return 'Higher' if rate>=130 else 'Middle'
def stats(p):
    rr=np.diff(p)
    return 60/rr.mean(),rr.std()/rr.mean()
def render(y):
    im=Image.new('RGB',(1600,280),'white');d=ImageDraw.Draw(im)
    for i in range(0,1600,10):
        c='#f1c6c6' if i%50==0 else '#fbe5e5'
        d.line((i,0,i,280),c);d.line((0,i,1600,i),c)
    y=y-np.median(y)
    d.line(list(zip(np.linspace(0,1599,len(y)),140-119*y/np.percentile(abs(y),99.95))),'#162639',2)
    return im
def extract(image,seconds=8):
    im=image.convert('RGB')
    w,h=im.size
    if w<400 or h<50 or w/h<2 or not 2<=seconds<=30:raise ValueError('Expected one horizontal strip at least 400 x 50 pixels, 2 to 30 seconds')
    a=np.asarray(im).max(2)<135
    n=a.sum(0);idx=np.where(n>0)[0]
    if len(idx)<w*.85 or n.mean()>h*.22:raise ValueError('Ink coverage outside limits')
    y=np.interp(np.arange(w),idx,((a[::-1].argmax(0)-a.argmax(0))/2)[idx])
    fs=w/seconds
    y=gaussian_filter1d(y,max(.5,.004*fs))
    y-=median_filter(y,int(.19*fs)//2*2+1)
    scale=np.percentile(abs(y),99)
    if scale<h*.045:raise ValueError('Insufficient excursion')
    y/=scale
    p=find_peaks(abs(y),distance=max(1,int(.21*fs)),height=.49,prominence=.32)[0]
    if len(p)<4:raise ValueError('Fewer than four detected peaks')
    r,c=stats(p/fs)
    rr=np.diff(p)/fs
    widths=[]
    for i in p:
        l=u=i
        while l>0 and abs(y[l])>.5*abs(y[i]):l-=1
        while u<w-1 and abs(y[u])>.5*abs(y[i]):u+=1
        widths.append((u-l)/fs)
    return np.array([r,c,rr.max()/np.median(rr),np.median(widths)*1000]),p/fs
def rank(x,bank,mode='full'):
    z=(np.array([b['x'] for b in bank])-x)/[20,.08,1.2,50]
    if mode=='rate':z=z[:,:1]
    if mode=='timing':z=z[:,:2]
    dist=np.linalg.norm(z,axis=1)
    ix=np.argsort(dist,kind='stable')[:5]
    votes=[bank[i]['label'] for i in ix]
    winner=max(votes,key=votes.count)
    return winner,votes.count(winner),[(bank[i]['id'],bank[i]['label'],round(float(dist[i]),4)) for i in ix]
def compare(path,seconds=8,flag='bad',exclude=None):
    if flag!='bad':return dict(status='not routed',flag=flag)
    bank=json.loads((ROOT/'bank.json').read_text())
    with Image.open(path) as im:
        try:x,p=extract(im,seconds)
        except ValueError as e:return dict(status='unreadable',reason=str(e))
    rows=[b for b in bank if b['x'] and b['dog']!=exclude]
    winner,n,near=rank(x,rows)
    return dict(status='review' if n<3 or near[0][2]>1.5 else 'timing match',direct_group=group(*x[:2]),candidate=winner,votes=n,features=x.tolist(),peak_seconds=p.tolist(),neighbors=near,warning='Research only. Timing groups are not diagnoses.')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('image');a.add_argument('--seconds',type=float,default=8);a.add_argument('--flag',choices=['good','bad'],default='bad');a.add_argument('--exclude',type=int)
    print(json.dumps(compare(**{('path' if k=='image' else k):v for k,v in vars(a.parse_args()).items()}),indent=2))
