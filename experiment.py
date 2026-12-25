import csv
import ctypes as ct
from itertools import groupby
import numpy as np
from PIL import Image
import onnxruntime as ort

solve=ct.CDLL('./decode.so').decode
solve.argtypes=[np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS'),ct.c_int,
                np.ctypeslib.ndpointer(np.int64,flags='C_CONTIGUOUS')]
solve.restype=None

def constrained(prob):
    assert prob.shape[1]==11 and len(prob)>=25
    out=np.empty(2,dtype=np.int64)
    logp=np.ascontiguousarray(np.log(np.maximum(prob.astype(float),1e-30)))
    solve(logp,len(prob),out)
    return tuple(f'{n:013d}' for n in out)

def greedy(prob,chars):
    return ''.join(chars[i] for i,_ in groupby(prob.argmax(1)) if i).strip()

def read(path):
    im=Image.open(path).convert('L')
    w=round(im.width*48/im.height)
    x=np.zeros((3,48,320),np.float32)
    x[:,:,:w]=np.asarray(im.resize((w,48),Image.Resampling.BILINEAR))/127.5-1
    return x

def predict(version,rows):
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=3
    sess=ort.InferenceSession(f'models/{version}.onnx',opt,providers=['CPUExecutionProvider'])
    chars=['']+sess.get_modelmeta().custom_metadata_map['character'].splitlines()+[' ']
    digits=list('0123456789')
    idx=[chars.index(d) for d in digits]+[0]
    for i in range(0,len(rows),16):
        batch=rows[i:i+16]
        x=np.stack([read(r['file']) for r in batch])
        probs=sess.run(None,{sess.get_inputs()[0].name:x})[0]
        if i==0: print(version,probs.shape,len(chars),idx,flush=True)
        assert np.allclose(probs.sum(2),1,atol=1e-4)
        for r,p in zip(batch,probs):
            q=p[:,idx]
            length,full=constrained(q)
            values=[greedy(p,chars),greedy(q[:,[10]+list(range(10))],['']+digits),length,full]
            for key,val in zip(('raw','digits','length','full'),values):
                r[key+str(version)]=val
        if i==0: print(rows[0],flush=True)

if __name__=='__main__':
    rows=list(csv.DictReader(open('labels.csv')))
    assert len(set(r['truth'] for r in rows))==len(rows)
    for v in (4,5): predict(v,rows)
    with open('results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
