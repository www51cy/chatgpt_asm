"""§116: finite frozen pure-law panel. No pool, checkpoint restore, ISA or natural run.
Run from an assembled checkout or set ASM116_SOURCE to the repository root.
Synthetic 48-trit states; fixed panels, not natural preimages or installation.
"""
import itertools as it, json, os, sys
from pathlib import Path
ROOT=Path(os.environ.get('ASM116_SOURCE',Path(__file__).resolve().parent/'source'))
sys.path.insert(0,str(ROOT/'bases/U1/G14J/source'))
from asm_core.state import S, Extended, candidate_step, reference_step, flat
from asm_core.law import local
T3=list(it.product(range(3),repeat=3))
BASES=[tuple([0]*42),tuple(i%3 for i in range(42)),tuple((i*i+i//7)%3 for i in range(42)),tuple((i*7+i//5+1)%3 for i in range(42))]
CHARS=('A','甲','🌱')
def donor(i,t,r):
    return None if t==0 or r==2 else (i-1 if (t,r) in ((1,0),(2,1)) else i+1)%3

def snaps(z,ch):return [local(v[:7],v[7:],ch,k) for k,v in enumerate(z.base.sec)]
def edges(z,ch):
    sn=snaps(z,ch);d=[donor(i,t,r) for i,(t,r) in enumerate(zip(z.base.T,z.rule))]
    return {(j,i) for i,j in enumerate(d) if j is not None and sn[j][sn[j][0]%7]!=0}

def advance(z,ch):
    x=candidate_step(z,ch);assert x==reference_step(z,ch);return x

def make(b,t,r):return Extended(S(tuple(b[i*14:(i+1)*14] for i in range(3)),t),r)

def main():
    patterns={tuple(donor(i,t,r) for i,(t,r) in enumerate(zip(ts,rs))) for ts in T3 for rs in T3}
    by_count={str(k):sum(sum(v is not None for v in p)==k for p in patterns) for k in range(4)}
    sums={str(m):sum((x+y)%3==v for x,y in it.product(range(3),repeat=2) for v in [0 if m=='off' else x if m=='left' else y]) for m in ['off','left','right']}
    assert len(patterns)==27 and sums=={'off':3,'left':3,'right':3}
    # Fixed finite 4x3x729 panel: compare actual frozen twins and exact donor formula.
    checked=0; active_hist=[0]*4; formation=0; causal=0; new_route=0; mediated=0; joint_factorial=0; example=None; factorial=[]
    A=(2,0);B=(0,1)
    for bi,b in enumerate(BASES):
        for ch in CHARS:
            for t,r in it.product(T3,repeat=2):
                z=make(b,t,r);w=advance(z,ch);checked+=1
                sn=snaps(z,ch); E=edges(z,ch);active_hist[len(E)]+=1
                for i in range(3):
                    j=donor(i,t[i],r[i]);delta=0 if j is None else sn[j][sn[j][0]%7]
                    assert w.base.sec[i][6]==(sn[i][6]+delta)%3
                # Test new effective edge B in next fixed-character pure-law evaluation.
                # A must remain nonzero, B absent initially; same full synthetic background.
                if A in E and B not in E:
                    F=edges(w,ch)
                    if A in F and B in F:
                        formation+=1
                        if donor(1,t[1],r[1])!=0:new_route+=1
                        # Actual second frozen transition, not just inferred routing.
                        ww=advance(w,ch)
                        ss=snaps(w,ch)
                        assert ww.base.sec[0][6]!=ss[0][6] and ww.base.sec[1][6]!=ss[1][6]
                        # Isolate output/selector mediator from first-step rule rewrite.
                        # This is an artificial intermediate-state substitution, not a legal natural intervention.
                        sn0=sn[0];sec=list(w.base.sec);v=list(sec[0]);v[6]=sn0[6];sec[0]=tuple(v)
                        tt=list(w.base.T);tt[0]=(t[0]+sn0[0]+sn0[7]+sn0[6])%3
                        med=Extended(S(tuple(sec),tuple(tt)),w.rule)
                        if B not in edges(med,ch):mediated+=1
                        # At the second synthetic state, disable each receiver independently.
                        fs={}
                        for aa,bb in it.product((0,1),repeat=2):
                            rr=(w.rule[0] if aa else 2,w.rule[1] if bb else 2,w.rule[2])
                            out=advance(Extended(w.base,rr),ch);fs[aa,bb]=(out.base.sec[0][6],out.base.sec[1][6])
                        assert fs[1,0][0]==fs[1,1][0]!=fs[0,0][0]==fs[0,1][0] and fs[0,1][1]==fs[1,1][1]!=fs[0,0][1]==fs[1,0][1]
                        joint_factorial+=1
                        ab=Extended(z.base,(2,r[1],r[2]));wa=advance(ab,ch)
                        if B not in edges(wa,ch):
                            causal+=1
                            advance(wa,ch)
                            if example is None:example=dict(base=bi,char=ch,T=t,R=r,initial_edges=sorted(E),next_edges=sorted(F),ablation_next_edges=sorted(edges(wa,ch)),initial_state=flat(z),next_state=flat(w),ablation_next_state=flat(wa))
            # Four artificial arms, receivers0/1; r2=2, fixed selectors, no state writes in execution.
            arms={}
            for a,c in it.product((0,1),repeat=2):
                z=make(b,(1,1,0),(0 if a else 2,0 if c else 2,2));w=advance(z,ch)
                arms[f'{a}{c}']=[w.base.sec[0][6],w.base.sec[1][6]]
            v=arms; assert v['10'][0]==v['11'][0] and v['00'][0]==v['01'][0] and v['01'][1]==v['11'][1] and v['00'][1]==v['10'][1]
            factorial.append(dict(base=bi,char=ch,arms=arms,both_nonzero=v['10'][0]!=v['00'][0] and v['01'][1]!=v['00'][1]))
    print(json.dumps(dict(whole_machine_steps=0,synthetic_panel_cases=checked,active_edge_histogram=active_hist,distinct_route_patterns=len(patterns),route_patterns_by_edges=by_count,single_receiver_sum_matches_of_9=sums,factorial_cases=len(factorial),factorial_both_nonzero=sum(x['both_nonzero'] for x in factorial),factorial=factorial,two_stage_joint_edge_formation=formation,first_rule_ablation_removes_second=causal,initial_second_route_absent=new_route,artificial_output_mediator_removes_second=mediated,second_state_joint_factorials=joint_factorial,example=example),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
