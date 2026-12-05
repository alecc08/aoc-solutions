# Advent of Code 2026 - day 4 (Python)
import sys

def min_instr(s):
    known=[(i,c) for i,c in enumerate(s) if c!='?']
    diffs=set()
    for a in range(len(known)):
        for b in range(a+1,len(known)):
            if known[a][1]!=known[b][1]:
                diffs.add(known[b][0]-known[a][0])
    bad=set()
    for d in diffs:
        r=int(d**0.5)
        for k in range(1,r+1):
            if d%k==0:
                bad.add(k); bad.add(d//k)
    k=1
    while k in bad: k+=1
    return k

def solve(lines):
    return sum(min_instr(s) for s in lines)

def solve_big(s):
    import numpy as np
    n=len(s)
    idx={'r':0,'o':1,'y':2,'g':3,'b':4,'v':5}
    arr=np.frombuffer(s.encode(),dtype=np.uint8)
    codes=np.full(len(s),-1,dtype=np.int8)
    for c,i in idx.items():
        codes[arr==ord(c)]=i
    known=codes>=0
    isdiff=np.zeros(n+1,dtype=bool)
    for i in range(6):
        a=(codes==i).astype(np.float64)
        if not a.any(): continue
        b=(known&(codes!=i)).astype(np.float64)
        if not b.any(): continue
        m=2*n-1
        corr=np.fft.irfft(np.fft.rfft(a[::-1],m)*np.fft.rfft(b,m),m)
        isdiff[1:n]|=(corr[n:]>0.5)
    k=1
    while isdiff[k::k].any(): k+=1
    return k

EXAMPLES=[("""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
""",16,None),
("""rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
""",None,16)]

if __name__=='__main__':
    data=sys.stdin.read()
    print(solve(data.split()))
    print(solve_big(''.join(data.split())))
