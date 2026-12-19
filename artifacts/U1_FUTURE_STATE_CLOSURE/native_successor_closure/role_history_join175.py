"""Zero-step acceptance component: join actual material versions and native ports.
No runtime state, target search, step, checkpoint restoration or law change.
Run from anywhere with --run-dir and --projection-dir, or --fixture.
"""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def evaluate(d):
    rows = d['rows']
    groups = Counter(d['origins'])
    assert len(d['origins']) == 44
    assert len(rows) == 34 and all(r[3] == r[12] for r in rows)
    stable = [r for r in rows if r[11] == 0 and r[3] == r[8] == r[12]]
    strict = [r for r in stable if r[9] == r[10] == 0]
    contract = set(d['contract_addresses'])
    # Native instruction word: (op,arg)=(3*a+b,3*c+d).
    def decode(w):
        return 3*w[0]+w[1], 3*w[2]+w[3]
    def pair(reader, writer):
        rop, _ = decode(reader)
        wop, warg = decode(writer)
        return rop == 1 and wop == 2 and warg % 2 == 0
    before_read, new_read, old_write, rejected_write = d['words']
    semantic_arms = [pair(r, w) for r in (before_read, new_read)
                     for w in (rejected_write, old_write)]
    supplies = defaultdict(set)
    for addr,value,dest in d['supplies']:
        supplies[(addr,value)].add(dest)
    out = dict(birth_receipt_counts=dict(groups), program_source_reads=len(rows),
               unchanged_value_history=len(stable), strict_logged_version_candidates=len(strict),
               strict_source_addresses=len({r[2] for r in strict}),
               strict_old_receipts=sorted({f'{r[6]}:{r[7]}' for r in strict}),
               strict_program_destinations=sum(r[4]>=48 for r in strict),
               strict_role_destinations=sum(r[4] in contract for r in strict),
               conflicting_source_value_keys=sum(len(v)>1 for v in supplies.values()),
               semantic_arms=semantic_arms, new_machine_ticks=0)
    assert sorted(groups.values()) == [2,4,38]
    assert (len(stable),len(strict),out['strict_source_addresses'],out['strict_program_destinations'],out['strict_role_destinations']) == (20,15,7,8,1)
    assert out['strict_old_receipts'] == ['64436:6']
    assert out['conflicting_source_value_keys'] == 15
    assert semantic_arms == [False,False,False,True]
    return out


def extract(run, projection):
    manifest = dict((n,h) for h,n in (ln.split() for ln in (run/'SHA256SUMS').read_text().splitlines() if ln))
    for name in ('events.json.gz','states.jsonl.gz'):
        assert hashlib.sha256((run/name).read_bytes()).hexdigest() == manifest[name]
    with gzip.open(run/'events.json.gz','rt') as f:
        ev = json.load(f)
    old = [x for x in ev['delivery_events'] if x['kind']=='advance' and x['pair']==[12,13]]
    new = [x for x in ev['delivery_events'] if x['kind']=='advance' and x['pair']==[13,14]]
    assert (len(old),len(new)) == (481,90)
    prior = {x['address']:x for x in old if x['program_write'] and x['tick']<65254}
    copy = {x['ptr']:x for x in ev['copy_checks'] if x['recipient']==13 and x['tick']<65254}
    assert set(prior)==set(copy)==set(range(48,92))
    for a,x in prior.items():
        assert (copy[a]['tick'],copy[a]['source']) == (x['tick'],x['source'])
    frames, changes, prev = {}, defaultdict(list), None
    with gzip.open(run/'states.jsonl.gz','rt') as f:
        for i,line in enumerate(f):
            t,nodes=json.loads(line)
            assert i==t
            if not 65254<=t<=68027: continue
            mem=next(n[3] for n in nodes if n[0]==13)
            if prev is not None:
                for a in range(48,92):
                    if prev[a]!=mem[a]: changes[a].append(t)
            frames[t]=mem
            prev=mem
    assert i==68487
    assert [prior[a]['source']['value'] for a in range(48,92)]==frames[65254][48:]
    rows=[]
    for n in new:
        s=n['source']; a=s['ptr']; t=s['tick']; v=s['value']
        assert s['op']==1
        if a<48: continue
        x=prior[a]; o=x['source']
        p=sum(y['recipient']==13 and y['ptr']==a and 65254<=y['tick']<=t for y in ev['provenance'])
        g=sum(y['uid']==13 and y['address']==a and 65254<=y['tick']<=t for y in ev['generic_writes'])
        c=sum(k<=t for k in changes[a])
        assert sum(y['uid']==13 and y['tick']==t and y['pc']==s['pc'] and y['ptr']==a and y['op']==1 for y in ev['trace'])==1
        rows.append([n['tick'],t,a,v,n['address'],x['tick'],o['tick'],o['ptr'],o['value'],p,g,c,frames[t][a],frames[t-1][a]])
    contract,=[x for x in ev['production_role_events'] if x['kind']=='contract' and x['pair']==[13,14]]
    with (projection/'projection174.csv').open() as f:
        supplies=[list(map(int,r)) for r in list(csv.reader(f))[1:]]
    assert [(r[1],r[2],r[4],r[6],r[8]) for r in supplies]==[(x['tick'],x['source']['tick'],x['source']['ptr'],x['source']['value'],x['address']) for x in new]
    writer=frames[67716][68:72]
    assert frames[67492][68:72]==frames[67493][68:72]==frames[65254][68:72]==writer
    veto,=[x for x in ev['waiting_writer_events'] if x['tick']==67493 and x['uid']==13]
    assert veto['address']==69 and veto['old']==2 and veto['new']==1
    rejected=writer.copy(); rejected[veto['address']-68]=veto['new']
    return dict(rows=rows, origins=[':'.join(str(prior[a]['source'][k]) for k in ('tick','pc','ptr','op','value')) for a in range(48,92)],
                contract_addresses=[a for a,_ in contract['cells']], supplies=[[r[4],r[6],r[8]] for r in supplies],
                words=[frames[65254][64:68],frames[67715][64:68],writer,rejected])


def main():
    p=argparse.ArgumentParser(); p.add_argument('--run-dir',type=Path); p.add_argument('--projection-dir',type=Path); p.add_argument('--fixture',type=Path); p.add_argument('--out',type=Path)
    a=p.parse_args()
    d=json.loads(a.fixture.read_text()) if a.fixture else extract(a.run_dir,a.projection_dir)
    out=evaluate(d)
    if a.out: a.out.write_text(json.dumps(dict(input=d,result=out),indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
