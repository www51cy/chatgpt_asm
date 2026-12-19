"""Verify interrupted archive from actual raw frames; never step or restore continuation."""
import csv,gzip,hashlib,json
from pathlib import Path
T=Path(__file__).resolve().parent;R=T/'run229';A=T.parent/'coexisting_branch_condition/run200'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(gzip.decompress(p.read_bytes()))
def main():
    p=json.loads((T/'PREREG229.json').read_text());root=T.parents[2]
    assert H((T/'run229.py').read_bytes())==p['runner_sha256'] and H((root/'engineering/candidates/u1_content_route_coexistence.py').read_bytes())==p['candidate_sha256']
    for line in (A/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1);q=A/n;b=q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes());assert H(b)==h
    for line in (R/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1);q=R/(n+'.gz');assert H(gzip.decompress(q.read_bytes()))==h
    cp=read(R/'start.json.gz');assert cp['sha256']==p['start_sha256']
    with gzip.open(R/'attempts.jsonl.gz','rt') as f: attempts=[json.loads(l) for l in f]
    n=len(attempts)//2;assert n==8192 and attempts==[v for i in range(n) for v in [['attempt',i],['done',i]]]
    first=firstother=firstprogram=firstcontrol=None;diff=0;live=set();oldlive=set();birth=[];oldbirth=[];peak=0;end=None;coverage=[];nframe=0;firstcells=[]
    with gzip.open(R/'states.jsonl.gz','rt') as f,gzip.open(A/'states.jsonl.gz','rt') as g:
        for l in f:
            t,ns=json.loads(l);tt,os=json.loads(next(g));assert t==tt==nframe;nframe+=1;peak=max(peak,len(ns));now={x[0]:x for x in ns};old={x[0]:x for x in os};nl={u for u,x in now.items() if x[5]};ol={u for u,x in old.items() if x[5]}
            if t:
                birth.extend([t,u,now[u][1],now[u][2],now[u][3][48:]] for u in sorted(nl-live));oldbirth.extend([t,u,old[u][1],old[u][2],old[u][3][48:]] for u in sorted(ol-oldlive))
            live=nl;oldlive=ol
            if ns!=os:
                diff+=1
                if first is None:
                    first=t;firstcells=[[u,i,old[u][3][i],now[u][3][i]] for u in sorted(now.keys()&old.keys()) for i in range(92) if now[u][3][i]!=old[u][3][i]]
                if firstother is None and (now.keys()!=old.keys() or any(now[u]!=old[u] for u in now.keys()&old.keys() if u!=2)):firstother=t
                if firstprogram is None and any(now[u][3][48:]!=old[u][3][48:] for u in now.keys()&old.keys()):firstprogram=t
                if firstcontrol is None and any(now[u][6:]!=old[u][6:] for u in now.keys()&old.keys()):firstcontrol=t
            if 3 in now and 3 in old:
                def counts(row):return [sum(v is not None for v in row[3][:48]),sum(v is not None for v in row[3][48:])]
                coverage.append([t,*counts(old[3]),*counts(now[3])])
            end=[t,ns,os]
    assert nframe==n and firstcells==[[2,6,1,0],[2,42,1,0]] and birth==oldbirth and peak<=3
    with (T/'coverage229.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','control_content','control_program','candidate_content','candidate_program']);w.writerows(coverage)
    t,ns,os=end
    def terminal(rs):return [[x[0],x[5],sum(v is not None for v in x[3][:48]),sum(v is not None for v in x[3][48:])] for x in rs]
    z=dict(status='INTERRUPTED',completed_steps=n,budget=p['budget'],attempt_done_records=len(attempts),matching_ticks=n-diff,different_ticks=diff,first_difference=first,first_cells=firstcells,first_control_difference=firstcontrol,first_program_difference=firstprogram,first_other_node_difference=firstother,peak=peak,birth_boundary_matches=len(birth),births=[b[:4] for b in birth],end_tick=t,candidate_coverage=terminal(ns),control_coverage=terminal(os),end_checkpoint_present=False,events_present=False)
    (T/'verified229.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print(json.dumps(z,ensure_ascii=False))
if __name__=='__main__':main()
