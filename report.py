"""Generate a portable local HTML report, including the original figures."""
from model import *
from html import escape
import base64
def rhythm(p,rate):
    d=np.diff(p);z=d/d.mean()
    return np.array([rate if rate else np.nan,z.std(),np.mean(abs(np.diff(z))),min(z),max(z)])
def search(p,rate,library):
    x=rhythm(p,rate);out=[]
    for c in library:
        if len(c['x_pixels'])<4:continue
        f=rhythm(c['x_pixels'],c['bpm'])
        delta=(x-f)/[40,.12,.18,.25,.4]
        # Missing rate is penalized by one scaled unit.
        out.append((float(np.linalg.norm(np.nan_to_num(delta,nan=1))),c))
    return sorted(out,key=lambda t:t[0])
def embed(path):
    with Image.open(path) as im:kind=im.format.lower()
    return '<img alt="ECG strip" src="data:image/'+kind+';base64,'+base64.b64encode(Path(path).read_bytes()).decode()+'">'
def report(path,seconds=8,flag='bad',exclude=None,out='comparison.html'):
    ans=compare(path,seconds,flag,exclude)
    html="""<!doctype html><meta charset="utf-8"><title>Canine ECG comparison</title>
    <style>body{max-width:920px;margin:4em auto;padding:0 18px;font:17px/1.5 system-ui;color:#18354a}img{display:block;max-width:100%;max-height:540px;margin:1em auto}section{border-top:1px solid #a2b6bb;padding:1em 0}h2,a{color:#006664}small{display:block}strong{color:#913416}</style>
    <h1>Canine ECG comparison</h1><strong>Research use only. A retrieved example does not diagnose the dog. Review the tracing with a veterinarian.</strong>"""
    html+='<h2>'+escape(ans['status'])+'</h2>'+escape(ans.get('reason',''))
    if 'features' in ans:
        r,c,g,w=ans['features']
        html+=f'<p>Direct timing group <b>{group(r,c)}</b> · {r:.1f} bpm · RR CV {c:.3f} · longest/median {g:.2f} · peak half-height span {w:.1f} ms</p>'+embed(path)
        html+=f'<p>Duration {seconds:g} s. Check every detected peak (seconds) before interpreting matches.</p>'+', '.join('%.3f'%p for p in ans['peak_seconds'])
        p=np.array(ans['peak_seconds'])
        rr=np.diff(p)
        html+='<h2>Intervals to inspect</h2><p>Shortest and longest detected intervals, relative to the median of this strip. Check for missed or double-counted beats. These are descriptive extremes only.</p>'
        for label,j in [('Shortest',rr.argmin()),('Longest',rr.argmax())]:
            html+=f'<section><b>{label}</b> {p[j]:.3f} to {p[j+1]:.3f} s · {rr[j]*1000:.0f} ms · {rr[j]/np.median(rr):.2f} times the median</section>'
        html+=f"<h2>PhysioZoo neighbors</h2>Vote {ans['candidate']} ({ans['votes']}/5). Smaller distances are closer. No disease labels."
        for i,l,d in ans['neighbors']:html+=f'<section>{i} · {l} · distance {d}'+embed(ROOT/'images'/(i+'.png'))+'</section>'
        html+='<small>Contains information from Shemla and Behar, <a href="https://doi.org/10.13026/p63q-hq95">PhysioZoo</a>, under the <a href="https://opendatacommons.org/licenses/by/1-0/">ODC Attribution License</a>.</small>'
        if ans['status']=='timing match':
            html+='<h2>Published examples with similar timing</h2><p>Labels belong to the source panels only. No morphology or atrial activity check. All examples may be wrong for this query. Mixed time scales and missing rates limit the ranking.</p>'
            for d,t in search(ans['peak_seconds'],r,json.loads((ROOT/'cases/index.json').read_text()))[:3]:
                html+=f"""<section><b>{t['id']} · {t['label']}</b> · {t['panel']} · distance {d:.2f}<br>Rate {t['bpm'] or 'unavailable'} ({t['rate_source']}){embed(ROOT/'cases'/t['figure'])}<small>{t['author']} et al., <a href="https://doi.org/{t['doi']}">{escape(t['title'])}</a>. Original figure, <a href="{t['license']}">CC BY 4.0</a>.</small></section>"""
        else:html+='<p>Published examples withheld because neighbor support is weak.</p>'
    Path(out).write_text(html,encoding='utf-8')
    return ans
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('path');a.add_argument('--seconds',type=float,required=True);a.add_argument('--exclude',type=int);a.add_argument('--flag',choices=['bad','good'],default='bad');a.add_argument('--out',default='comparison.html')
    print(report(**vars(a.parse_args())))
