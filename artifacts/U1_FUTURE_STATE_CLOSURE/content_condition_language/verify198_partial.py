"""Zero-step audit of completed node trajectory after terminal serialization timeout.
Cannot reconstruct future-effective state or original native events from node rows.
"""
import csv,gzip,json,sys
from pathlib import Path
from itertools import zip_longest
T=Path(__file__).resolve().parent; F=T.parent
sys.path.insert(0,str(F/'recursive_product_feedback'))
import run181 as r
import run198 as run
from engineering.candidates.u1_content_condition_language import ContentConditionLanguagePool as C, completions
from asm_core._bootstrap.isa import decode_code
O=T/'run198'

def main():
    p,cp=run.start();arch=r.load(O/'start.json.gz');assert arch==cp
    r.exact(arch,r._decode(arch['payload']['pool_state']),C)
    prev=[None,None]; births=[[],[]]; alloc=[[],[]]; first=None;diff=0;peak=[0,0]; first_pair=None; samples=[]; count=0; word_changes=[]; last_word=None
    with gzip.open(O/'states.jsonl.gz','rt') as states,gzip.open(O/'attempts.jsonl.gz','rt') as log:
        for t,(a,b) in enumerate(zip_longest(run.refs(),states)):
            assert a is not None and b is not None
            ta,x=json.loads(a);tb,y=json.loads(b);assert ta==tb==t
            assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
            count+=1
            for i,rs in enumerate([x,y]):
                d={z[0]:z for z in rs}; peak[i]=max(peak[i],len(d));assert len(d)<=3
                if prev[i] is not None:
                    old=prev[i]
                    for uid,z in d.items():
                        if uid not in old:alloc[i].append([t,uid,z[1],z[5]])
                        if z[5] and (uid not in old or not old[uid][5]):
                            births[i].append(dict(tick=t,uid=uid,parent=z[1],gen=z[2],program=z[3][48:],pc=z[6],ptr=z[7],reg=z[8]))
                prev[i]=d
            # Diagnostic of the first divergent observed word, not a physical selector.
            if 64587<=t<=65021:
                n=next((z for z in y if z[0]==13),None)
                if n is not None:
                    word=n[3][68:72]
                    if word!=last_word:
                        word_changes.append([t,word,completions(*word[2:])]);last_word=word
            if x!=y:
                diff+=1
                if first is None:first=t;first_pair=[x,y]
            if t in (64618,64624,64625,64627,64642,64964,65097,65102,65535,65719,67089,68487):
                samples.append((t,x,y))
        assert not log.read()
    assert count==68488
    matrix=[]
    for t,x,y in samples:
        a={z[0]:z for z in x};b={z[0]:z for z in y}
        for uid in sorted(a.keys()|b.keys()):
            for i in range(92):matrix.append([t,uid,i,'content' if i<48 else 'program',a[uid][3][i] if uid in a else None,b[uid][3][i] if uid in b else None,uid in a,uid in b])
    with (T/'matrix198_partial.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','uid','address','band','control','candidate','control_present','candidate_present']);w.writerows(matrix)
    with (T/'births198_partial.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','uid','parent','generation','program','pc','ptr','reg']);
        for arm,rows in zip(('control','candidate'),births):
            w.writerows([[arm,z['tick'],z['uid'],z['parent'],z['gen'],r.enc(z['program']),z['pc'],z['ptr'],z['reg']] for z in rows])
    changes=[]
    for a,b in zip(*births):
        if a['uid']==b['uid'] and a['parent']==b['parent']:
            changes.append(dict(uid=a['uid'],control_tick=a['tick'],candidate_tick=b['tick'],program_differences=[48+i for i,(u,v) in enumerate(zip(a['program'],b['program'])) if u!=v]))
    a,b=({z[0]:z for z in rs} for rs in first_pair)
    first_cells=[dict(uid=u,address=i,control=x,candidate=y) for u in a.keys()&b.keys() for i,(x,y) in enumerate(zip(a[u][3],b[u][3])) if x!=y]
    assert [z[:2] for z in word_changes]==[[64587,[None,None,None,None]],[64618,[None,2,None,None]],[64625,[None,2,2,None]],[64958,[None,2,2,2]],[65016,[0,2,2,2]]]
    with (T/'word198_partial.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','observed_word','admissible_operand_completions']);w.writerows([[t,r.enc(word),r.enc(opts)] for t,word,opts in word_changes])
    result=dict(word_state_changes=word_changes,state='PARTIAL_TERMINAL_ARCHIVE',steps=count,attempt_done_rows=count*2,first_node_difference=first,different_node_ticks=diff,peak_resident_nodes=peak,first_cells=first_cells,first_nodes=first_pair,observed_births=births,observed_allocations=alloc,birth_program_comparison=changes,final_nodes=[list(x.values()) for x in prev],matrix_rows=len(matrix),terminal_checkpoint=False,native_events=False,condition_writes_at_65536_reported=2)
    r.write(T/'partial198.json',result)
    print(r.enc({k:v for k,v in result.items() if k not in ('first_nodes','final_nodes','observed_births')}));print('births',[[[z['tick'],z['uid'],z['parent']] for z in bb] for bb in births]);print('final',[[[z[0],z[1],z[5],z[6],z[9],z[10],sum(v is not None for v in z[3])] for z in d.values()] for d in prev]);print('first cells',first_cells)
if __name__=='__main__':main()
