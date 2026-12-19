import json,random,hashlib,sys,collections as C
from pathlib import Path
from asm_core.experiments.nl19_recursive_witness import Witness
from asm_core.experiments.nl13_content_contribution import DriftProbe
N=160000
def repeat(s,n):return (s*((n+len(s)-1)//len(s)))[:n]
def tape(k):
 if k=='A':return Witness().input_tape[:N]
 if k=='B':return repeat('春风吹过田野，种子怎样生长？',N)
 if k=='C':return ''.join(repeat(s,N//4) for s in ['溪水漫过石桥，远处传来鸟鸣。','秋叶飘过山路，暮色落入林间。','纸带连续读入，子代留下什么？','春风吹过田野，种子怎样生长？'])
 r=random.Random(20261205);return ''.join(chr(x if x<0xd800 else x+0x800) for x in (r.randrange(0x110000-0x800) for _ in range(N)))
def main(k):
 s=tape(k);assert len(s)==N;p=DriftProbe(s);occ=C.Counter();resources=[];birthmem={}
 for t in range(N):
  ec=len(p.events);p.step(t);occ[len(p.nodes)]+=1
  for e in p.events[ec:]:
   if e[0]=='BIRTH':birthmem[e[3]]=list(p.nodes[e[3]].mem)
 births=[e for e in p.events if e[0]=='BIRTH'];groups=[]
 for e in births:
  _,t,parent,child,*_=e;final={w['address']:w for w in p.copy_writes if w['writer']==parent and w['recipient']==child and w['tick']<t};g=C.defaultdict(list)
  for a,w in final.items():
   if a<48 and w['source_op']==1:g[(w['source_tick'],w['source_address'],w['source_value'])].append(a)
  groups.append(dict(birth=e[:5],coverage=len(final),groups=[dict(read=list(h),addresses=sorted(a)) for h,a in g.items() if len(a)>=2]))
 out=dict(arm=k,tape_sha=hashlib.sha256(s.encode()).hexdigest(),events=p.events,removed=p.removed,occupancy=occ,birthmem=birthmem,groups=groups,copy_writes=p.copy_writes,final_nodes=[dict(uid=u.uid,live=u.live,fill=sum(v is not None for v in u.mem)) for u in p.nodes.values()],summary=dict(births=len(births),allocs=sum(e[0]=='ALLOC' for e in p.events),reclaims=sum(e[0]=='RECLAIM' for e in p.events),ttl=len(p.removed),maxfan=max((len(g['addresses']) for b in groups for g in b['groups']),default=0),writes=len(p.copy_writes)))
 Path(k+'.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print(k,out['summary'],out['occupancy'],flush=True)
if __name__=='__main__':main(sys.argv[1])
