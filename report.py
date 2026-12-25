import csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from generate import check

rows=list(csv.DictReader(open('results.csv')))
assert all(check(r['truth'][:-1])==r['truth'][-1] for r in rows)
rng=np.random.default_rng(42)
def correct(group,key):
    return np.array([int(r[key]==r['truth']) for r in group])

pilot,rows,holdout=rows[:1200],rows[1200:2400],rows[2400:]
for v in '45':
    for field,values in [('level','345'),('repeat','01'),('all',['all'])]:
        for value in values:
            group=[r for r in rows if r.get(field,'all')==value]
            scores=[correct(group,k+v) for k in ['raw','digits','length','full']]
            print(v,field,value,len(group),[int(x.sum()) for x in scores])
            if field=='all':
                for i in [0,2]:
                    delta=scores[-1]-scores[i]
                    means=rng.choice(delta,(10000,len(delta))).mean(1)
                    print('full vs',i,'gain pp',100*delta.mean(),'CI',100*np.quantile(means,[.025,.975]))
                for k in ['raw','length']:
                    accept=[r for r in rows if len(r[k+v])==13 and r[k+v].isascii() and r[k+v].isdigit() and check(r[k+v][:-1])==r[k+v][-1]]
                    print('valid',k,len(accept),correct(accept,k+v).sum())
for k in ['length','full']:
    group=[r for r in rows if r[k+'4']==r[k+'5']]
    print('agreement',k,len(group),correct(group,k+'5').sum())
    for level in '345':
        sub=[r for r in group if r['level']==level]
        print(level,len(sub),correct(sub,k+'5').sum())

def panel(group,path,results=False):
    height=112 if results else 64
    canvas=Image.new('RGB',(370,height*len(group)),'white')
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.load_default(size=17)
    for i,r in enumerate(group):
        im=Image.open(r['file'])
        y=i*height
        canvas.paste(im,((370-im.width)//2,y+5))
        if results:
            draw.text((24,y+60),'GT   '+r['truth'],font=font,fill='#14305a')
            for x,key,label in [(24,'length5','L'),(192,'full5','C')]:
                draw.text((x,y+83),label+'  '+r[key],font=font,fill='#006853' if r[key]==r['truth'] else '#ac3324')
    canvas.save(path)
panel([rows[j] for j in (0,5,10)],'samples.png')
examples=[next(r for r in rows if r['length5']!=r['truth'] and (r['full5']==r['truth'])==ok and r['length5']!=r['full5']) for ok in (True,False)]
print(examples)
panel(examples,'predictions.png',True)
stable=[r for r in group if r['full4'] in (r['length4'],r['length5'])]
print('stable',len(stable),correct(stable,'full4').sum())
for r in group:
    if r['full4']!=r['truth']: print('false agreement',r['file'],r['truth'],r['full4'])
for part in (pilot,holdout):
    for v in '45':
        print('correct',v,[int(correct(part,k+v).sum()) for k in ('raw','digits','length','full')])
    for key in ('length','full','stable'):
        k='full' if key=='stable' else key
        subset=[r for r in part if r[k+'4']==r[k+'5'] and
                (key!='stable' or r['full4'] in (r['length4'],r['length5']))]
        print(key,len(subset),correct(subset,k+'4').sum())
