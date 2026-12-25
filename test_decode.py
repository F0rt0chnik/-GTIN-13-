"""Small exhaustive check with varying CTC alignments and leading zeros."""
import itertools
import numpy as np
from experiment import constrained
from generate import check

assert check('400638133393')=='1'
for seed in range(20):
    rng=np.random.default_rng(seed)
    truth='0001234567895'
    path=[v for c in truth for v in (int(c),10)]
    p=np.zeros((len(path),11))
    p[np.arange(len(path)),path]=1
    assert constrained(p)==(truth,truth)
    loc=[0,1,2,3,4,8,12,16,20,24]
    choices=[]
    for i in loc:
        alt=10 if i%2==0 and i in (0,2) else (path[i]+1)%10
        choices.append((path[i],alt))
        w=rng.uniform(.1,.9)
        p[i,choices[-1]]=[w,1-w]
    best=[(-np.inf,''),(-np.inf,'')]
    for variant in itertools.product(*choices):
        candidate=np.array(path)
        candidate[loc]=variant
        s=''.join(str(k) for k,_ in itertools.groupby(candidate) if k!=10)
        if len(s)!=13: continue
        score=np.log(p[loc,variant]).sum()
        best[0]=max(best[0],(score,s))
        if check(s[:-1])==s[-1]: best[1]=max(best[1],(score,s))
    assert constrained(p)==tuple(b[1] for b in best)
print('20 exhaustive comparisons passed')
