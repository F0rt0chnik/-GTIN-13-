"""Rebuild the annotated image set on macOS."""
import csv
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter

def check(s):
    return str(-sum(int(d)*(1 if i%2==0 else 3) for i,d in enumerate(s))%10)

if __name__ == '__main__':
    rng=np.random.default_rng(202612)
    Path('data').mkdir(exist_ok=True)
    with open('labels.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['file','truth','font','level','sigma','noise','angle','repeat'])
        for i in range(3600):
            name=['Arial','Courier New','Tahoma','Verdana'][i%4]
            font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name+'.ttf',38)
            s=''.join(map(str,rng.integers(10,size=12)))
            s+=check(s)
            level=(i//4)%3+3*(i>=1200)
            sigma=[0.6,1.6,2.4,3.0,3.5,4.0][level]
            noise=[4,12,20,24,28,32][level]
            angle=round(rng.uniform(-2,2),3)
            im=Image.new('L',(round(font.getlength(s))+20,52),240)
            ImageDraw.Draw(im).text((im.width//2,26),s,font=font,fill=25,anchor='mm')
            im=im.rotate(angle,Image.Resampling.BICUBIC,fillcolor=240).filter(ImageFilter.GaussianBlur(sigma))
            x=np.asarray(im)+rng.normal(0,noise,(im.height,im.width))
            path=f'data/{i:04}.png'
            Image.fromarray(x.clip(0,255).astype('uint8')).save(path)
            writer.writerow([path,s,name,level,sigma,noise,angle,int(any(a==b for a,b in zip(s,s[1:])))])
