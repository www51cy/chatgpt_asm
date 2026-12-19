"""Read-only production edges. A slot number alone is not an actor."""
import gzip,json,collections,csv,sys
from pathlib import Path
if not __debug__:raise RuntimeError
def analyze(rows,out):
    w=csv.writer(out,lineterminator='\n')
    w.writerow('unit tick parent child cell old new relation'.split())
    edges={};grants=[];last=None;seen={}
    for i,b in enumerate(rows,1):
        x=json.loads(b);e=x['events'];s=e[-1]
        assert x['index']==i and s['op']=='SLOTS' and (last is None or s['before']==last)
        last=s['after']
        def key(j,when='before'):
            epoch,status=s[when][j];assert status
            return str(j)+'@'+str(epoch)
        for a in e:
            if a['op']=='WRITE' and s['before'][a['j']][1]==1:
                p=key(a['slot']);q=key(a['j']);k=a['k']
                edge=edges.setdefault(p+'>'+q,dict(writes=0,empty=0,equal=0))
                edge['writes']+=1;edge['empty']+=int(a['old']==3 and a['value']!=3)
                edge['equal']+=int(a['old']==a['value'])
                seen[p,q,k]=(x['tick'],i)
                w.writerow([i,x['tick'],p,q,k,a['old'],a['value'],''])
            if a['op']=='GRANT':
                p=key(a['slot']);j,=[j for j in range(3) if s['before'][j][1]==1 and last[j][1]==2]
                q=key(j,'after');assert q==key(j)
                t,k,src,d=map(int,a['relation']);assert (k-src)%92==d and d%2 and d%23
                assert seen[p,q,k][0]==t
                grants.append([i,p,q,seen[p,q,k][1],d])
                w.writerow([i,x['tick'],p,q,k,'','',d])
    return dict(edges=edges,grants=grants)
if __name__=='__main__':
    with gzip.open(sys.argv[1]) as f,open('production.csv','w') as o:r=analyze(f,o)
    print(json.dumps(r,indent=2))
