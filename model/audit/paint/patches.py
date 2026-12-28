"""Compare projected edge patches around visible mesh landmarks, including low-coverage areas."""
import csv,json,cv2
import numpy as np
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
cams=json.loads((here.parents[1]/'survey/cameras.json').read_text())
def edge(a):
    x,y=np.gradient(cv2.GaussianBlur(a.astype(np.float32),(5,5),.85))
    return np.minimum(np.hypot(x,y),35)
rows=list(csv.DictReader((here/'visibility.csv').open()))
Y,X=np.indices((904,1200),dtype=np.float32)
with (here/'coverage_by_view.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['view','object','x','y','matches of 9','median offset px','review'])
    for v,c in cams.items():
        a=here/(v+'.png')
        if not a.exists():continue
        im=Image.open(here.parents[2]/'photos'/('PXL_20261227_'+c['photo']+'.jpg'))
        h=edge(np.array(im.resize((1200,904)).convert('L')))
        m=1+c['k']*((X-600)**2+(Y-451.75)**2)/c['f']**2
        g=edge(cv2.remap(np.array(Image.open(a).convert('L')),(X-600)/m+600,(Y-451.75)/m+451.75,cv2.INTER_LINEAR))
        for r in rows:
            if not r.get(v):continue
            x,y=map(int,r[v].split(':')[1].split(','))
            errors=[]
            for xx in [x-22,x,x+22]:
                for yy in [y-22,y,y+22]:
                    if not (56<xx<1144 and 56<yy<848):continue
                    t=g[yy-24:yy+24,xx-24:xx+24]
                    if t.std()<2:continue
                    score=cv2.matchTemplate(h[yy-41:yy+41,xx-41:xx+41],t,cv2.TM_CCOEFF_NORMED)
                    _,best,_,(i,j)=cv2.minMaxLoc(score)
                    if best>=.50 and max(abs(i-17),abs(j-17))<17:errors.append(np.hypot(i-17,j-17))
            e=round(float(np.median(errors)),1) if errors else ''
            flag='low coverage' if len(errors)<3 else 'offset' if e>6 else ''
            w.writerow([v,r['Object'],x,y,len(errors),e,flag])

