import json,random,hashlib,sys,collections as C
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from prior import DriftProbe,repeat,tape as oldtape
N=160000
TEXT=['春风吹过田野，种子怎样生长？','溪水漫过石桥，远处传来鸟鸣。','秋叶飘过山路，暮色落入林间。','纸带连续读入，子代留下什么？']
CASES=['A']+[f'T{i}' for i in range(4)]+[f'S{i}' for i in range(4)]+[f'R{i}' for i in range(4)]
def tape(k):
 if k=='A':return oldtape('A')
 i=int(k[1:]);s=TEXT[i]
 if k[0]=='T':return repeat(s,N)
 if k[0]=='S':return repeat(s,10000)+repeat(TEXT[(i+1)%4],N-10000)
 r=random.Random(20261205+i);return ''.join(chr(x if x<0xd800 else x+0x800) for x in (r.randrange(0x110000-0x800) for _ in range(N)))
def main(k):
 s=tape(k);p=DriftProbe(s);occ=C.Counter();birthmem={};switch=None;instr=C.Counter()
 for t in range(N):
  ec=len(p.events);tc=len(p.trace)
  if t==10000:switch=[dict(uid=u.uid,live=u.live,mem=list(u.mem),pc=u.pc,ptr=u.ptr) for u in p.nodes.values()]
  p.step(t);occ[len(p.nodes)]+=1
  for e in p.trace[tc:]:instr[str(e['op'])]+=1
  for e in p.events[ec:]:
   if e[0]=='BIRTH':birthmem[e[3]]=list(p.nodes[e[3]].mem)
 births=[e for e in p.events if e[0]=='BIRTH'];groups=[]
 for e in births:
  _,t,parent,child,*_=e;final={w['address']:w for w in p.copy_writes if w['writer']==parent and w['recipient']==child and w['tick']<t};g=C.defaultdict(list)
  for a,w in final.items():
   if a<48 and w['source_op'] in (1,6):g[(w['source_op'],w['source_tick'],w['source_address'],w['source_value'])].append(a)
  groups.append(dict(birth=e[:5],coverage=len(final),groups=[dict(read=list(h),addresses=sorted(a)) for h,a in g.items() if len(a)>=2]))
 out=dict(arm=k,tape_sha=hashlib.sha256(s.encode()).hexdigest(),events=p.events,removed=p.removed,occupancy=occ,birthmem=birthmem,groups=groups,copy_writes=p.copy_writes,switch=switch,instructions=instr,final_nodes=[dict(uid=u.uid,live=u.live,fill=sum(v is not None for v in u.mem)) for u in p.nodes.values()]);Path(k+'.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print(k,len(births),len(p.copy_writes),max((len(g['addresses']) for b in groups for g in b['groups']),default=0),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(main,sys.argv[1:] or CASES))
