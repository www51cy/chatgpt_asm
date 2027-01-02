"""Actual-version A→B→A return paths, with conditional value propagation.
Observer only: neither machine transition calls nor state modifications.
"""
import collections as C
def hid(j,b):return (j,b['epoch'])
def key(j,b,f):return (*hid(j,b),f)
def mode(qs):return 'relative' if all(q['raw'][0]>=235 for q in qs) else 'legacy' if all(q['raw'][0]<235 for q in qs) else 'mixed'
def calc(q,reads):
    a=[x[1] for x in reads];op=q['word'][0]
    return a[0] if 'span_index' in q else (a[0] if op==0 else a[0]+a[1] if op==1 else a[0]-a[1])%(a[-1] or 243)
def common_alt(qs,addr,alt,val):
    """All actual accepted writers must read same address and agree on altered result.
    Exclude altered word data itself; other reads are held fixed, not a full trajectory."""
    outs=[]
    for q in qs:
        if not any(a==addr for a,_ in q['reads']):return None
        if q['actor']*40+q['window']<=addr<q['actor']*40+q['window']+5:return None
        assert calc(q,q['reads'])==val
        out=calc(q,[[a,alt if a==addr else z] for a,z in q['reads']])
        if out==val:return None
        outs.append(out)
    return outs[0] if len(set(outs))==1 else None
def rec(t,actor,target,val,qs,alt=None,address=None):
    return dict(tick=t+1,actor=actor,target=target,actual=val,alternative=alt,read_address=address,mode=mode(qs),accepted=[dict(raw=q['raw'],word=q['word'],reads=q.get('reads',[]),window=q['window']) for q in qs])
class Observer:
    def __init__(self):
        self.links={};self.birth_links={};self.phase=C.defaultdict(C.Counter);self.types=C.defaultdict(C.Counter)
        self.births=[];self.examples=C.defaultdict(list);self.postbirth=[];self.birth_types=C.defaultdict(C.Counter)
    def example(self,cycle,kind,obj):
        k=f'{cycle}:{kind}'
        if len(self.examples[k])<8:self.examples[k].append(obj)
    def observe(self,t,pre,post,groups,versions,life,updates):
        cycle=t//68488+1;m=self.phase[cycle];changes={}
        for j,b,f,prev,val,_,phase,ps in updates:
            assert phase=='write'
            dst=key(j,b,f);qs=groups[('WRITE',j*40+f)]
            actors={hid(q['actor'],pre[q['actor']]) for q in qs}
            # Clear any prior link if exact target version changed even when multi-contributor.
            stamp=[t,'write',j,b['epoch'],f];changes[dst]=dict(id=stamp,edges=[],loops=[])
            if len(actors)!=1:continue
            actor=next(iter(actors));m['single_actor_effective_targets']+=1
            common=set(a for a,_ in qs[0]['reads'])
            for q in qs[1:]:common&={a for a,_ in q['reads']}
            edge_keys=set();loop_keys=set()
            for addr in sorted(common):
                u,g=divmod(addr,40);src=key(u,pre[u],g);p=versions.get(src)
                if p is None or p['phase']!='write':continue
                assert all(z==p['value'] for q in qs for ad,z in q['reads'] if ad==addr)
                rootactors={tuple(q['actor']) for q in p['producers']}
                if len(rootactors)==1 and actor not in rootactors and p['before'] is not None:
                    aa=next(iter(rootactors));alt=common_alt(qs,addr,p['before'],val)
                    if alt is not None:
                        e=dict(root_actor=aa,writer=actor,source=src,root=dict(tick=p['tick']+1,actor=aa,target=src,actual=p['value'],alternative=p['before'],mode=mode(p['producers']),accepted=p['producers']),step2=rec(t,actor,dst,val,qs,alt,addr),alt=alt)
                        changes[dst]['edges'].append(e);m['cross_actor_sensitive_edges']+=1
                old=self.links.get(src)
                if old and old['id']==p['id']:
                    for edge in old['edges']:
                        if tuple(edge['root_actor'])!=actor or tuple(edge['writer'])==actor:continue
                        alt=common_alt(qs,addr,edge['alt'],val)
                        if alt is None:continue
                        loop=dict(root=edge['root'],middle=edge['step2'],last=rec(t,actor,dst,val,qs,alt,addr),alternative=alt,
                                  pending=pre[j]['status']==1,firstfill=prev is None)
                        lk=(tuple(edge['root_actor']),edge['root']['tick'],tuple(edge['root']['target']),edge['step2']['tick'],tuple(edge['step2']['target']),addr)
                        if lk in loop_keys:continue
                        loop_keys.add(lk);changes[dst]['loops'].append(loop);m['return_paths']+=1
                        typ='/'.join(q['mode'] for q in (loop['root'],loop['middle'],loop['last']))
                        self.types[cycle][typ]+=1
                        if pre[j]['status']==1:
                            m['pending_return_paths']+=1
                            if prev is None:m['firstfill_return_paths']+=1
                        self.example(cycle,'return_path',loop)
                # The newly born actor itself consumes an exact birth-loop field and
                # a propagated alternative changes a new committed output.
                if actor==src[:2]:
                    old=self.birth_links.get(src)
                    if old and old['id']==p['id']:
                        for loop in old['loops']:
                            alt=common_alt(qs,addr,loop['alternative'],val)
                            if alt is not None:
                                m['birth_loop_own_sensitive_consumptions']+=1
                                r=dict(loop=loop,consumer=rec(t,actor,dst,val,qs,alt,addr))
                                if len(self.postbirth)<60:self.postbirth.append(r)
            if changes[dst]['loops']:
                m['return_target_changes']+=1
                if pre[j]['status']==1:m['pending_return_target_changes']+=1
                if prev is None:m['firstfill_return_target_changes']+=1
        self.links.update(changes)
    def seal(self,t,j,b,versions,life):
        h=hid(j,b);cycle=t//68488+1;final=[]
        for f in range(40):
            k=key(j,b,f);a=self.links.get(k);v=versions.get(k)
            if a and v and a['id']==v['id'] and a['loops']:
                self.birth_links[k]=a
                final.append(dict(field=f,loops=a['loops']))
                for loop in a['loops']:
                    self.birth_types[cycle]['/'.join(q['mode'] for q in (loop['root'],loop['middle'],loop['last']))]+=1
        self.births.append(dict(handle=h,generation=life[h]['generation'],parent=life[h]['parent'],tick=t+1,cycle=cycle,final_fields=final))
        self.phase[cycle]['births_with_return_path']+=bool(final);self.phase[cycle]['birth_final_return_fields']+=len(final)
    def result(self):
        return dict(status='EXACT_VERSION_CONDITIONAL_RETURN_PATHS',cycles={str(k):dict(v) for k,v in self.phase.items()},return_path_types={str(k):dict(v) for k,v in self.types.items()},birth_return_types={str(k):dict(v) for k,v in self.birth_types.items()},births=self.births,examples=dict(self.examples),birth_loop_consumption_examples=self.postbirth,native_calls=0,
                    boundary='Each of three effective writes has one actual writer identity; second/third share actual exact previous write version and all accepted proposals read altered address, agree on propagated changed output, and do not directly use changed address as own operation word. Other reads and actual operations fixed. A→B→A role recurrence is not full causal trajectory, unique functional identity, or proof of recursive accumulation.')
