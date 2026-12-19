"""Post-production feedback at a real native self-WRITE (independent candidate).
The material is a completed, currently resident child's actual program product.
No feedback is added to an unfinished production transaction, no child write
is redirected. One extra material access; history matching costs are explicit.
"""
from asm_core._bootstrap.isa import decode_instruction
from .u1_coexisting_branch_condition import CoexistingBranchPool
from .u1_effective_source_inheritance import effective_source_address
from .u1_product_feedback_consumer import combine


def postproduction_operand(pool,n,t):
    if not (n and n.live and not n.halt and not n.fault and pool.pair_only
            and pool.normalize_operands and pool.mode=='repair'
            and 0<=n.pc<11 and 48<=n.ptr<92 and n.reg in (0,1,2)):
        return None
    op,arg=decode_instruction(n.mem,n.pc)
    if (op,arg%2)!=(2,1) or n.mem[n.ptr]==n.reg:return None
    c=pool.nodes.get(n.child); a=n.ptr
    if not c or not c.live or c.parent!=n.uid or c.mem[a] not in (1,2):return None
    births=[b for b in pool.events if b[0]=='BIRTH' and tuple(b[2:4])==(n.uid,c.uid)]
    if len(births)!=1 or not births[0][1]<t:return None
    birth=births[0]
    if len(birth)!=6 or birth[5][a-48]!=c.mem[a]:return None
    s=pool.reg_source.get(n.uid)
    if not s or set(s)!={'op','pc','ptr','tick','value'} or s['op'] not in (1,6) or s['value']!=n.reg or s['tick']>=t:return None
    sa=effective_source_address(dict(writer=n.uid,source=s),pool.trace)
    if sa is None:return None
    # Last actual program delivery to this cell, including same-value rewrites.
    p=next((x for x in reversed(pool.provenance) if x['recipient']==c.uid and x['ptr']==a),None)
    if not p or p['writer']!=n.uid or p['selfwrite'] or p['new']!=c.mem[a] or not p['tick']<birth[1]:return None
    if any(g['uid']==c.uid and g['address']==a and g['changed'] and g['tick']>=p['tick'] for g in pool.generic_writes):return None
    if any(w['writer']==c.uid and w['ptr']==a and w['tick']>=p['tick'] for w in pool.selfwrites_all):return None
    q=[x for x in pool.copy_checks if (x['writer'],x['recipient'],x['ptr'],x['tick'],x['pc'])==(n.uid,c.uid,a,p['tick'],p['instruction_pc'])]
    if len(q)!=1:return None
    src=q[0]['source']
    if not src or set(src)!={'op','pc','ptr','tick','value'} or src['op'] not in (1,6) or src['value']!=p['new'] or src['tick']>p['tick']:return None
    pa=effective_source_address(dict(writer=n.uid,source=src),pool.trace)
    if pa is None or pa==sa:return None
    # Use ordered native trace to disambiguate same-tick READ and WRITE.
    reads=[i for i,w in enumerate(pool.trace) if (w['uid'],w['tick'],w['pc'],w['op'],w['ptr'])==(n.uid,src['tick'],src['pc'],src['op'],src['ptr'])]
    writes=[i for i,w in enumerate(pool.trace) if (w['uid'],w['tick'],w['pc'],w['op'],w['arg'],w['ptr'],w['child'],w['reg'])==(n.uid,p['tick'],p['instruction_pc'],2,0,a,c.uid,p['new'])]
    if len(reads)!=1 or len(writes)!=1 or reads[0]>=writes[0]:return None
    return c,dict(s),dict(p),dict(src),birth[1]

class PostproductionFeedbackPool(CoexistingBranchPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.postproduction_events=[]
    def observe(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);hit=postproduction_operand(self,n,t)
                if hit is None:
                    yield uid;continue
                c,s,p,src,birth=hit
                a,pc,reg=n.ptr,n.pc,n.reg;old=n.mem[a];b=48+4*((a-48)//4)
                before=list(n.mem[b:b+4]);child_before=list(c.mem);value=combine(reg,c.mem[a])
                k,j,h=len(self.selfwrites_all),len(self.trace),len(self.copy_checks)
                receipt=dict(tick=t,uid=uid,child=c.uid,child_birth=birth,pc=pc,ptr=a,native=reg,product=p,product_source=src,source=s,result=value,old=old,word_before=before,extra_reads=1)
                n.reg=value;self.reg_source[uid]=dict(s,value=value,feedback_product=receipt)
                try:yield uid
                finally:n.reg=reg;self.reg_source[uid]=s
                w=self.selfwrites_all[k:];tr=self.trace[j:];q=self.copy_checks[h:]
                assert len(w)==1 and (w[0]['writer'],w[0]['tick'],w[0]['ptr'],w[0]['new'],w[0]['old'])==(uid,t,a,value,old)
                assert len(tr)==1 and (tr[0]['uid'],tr[0]['op'],tr[0]['arg'],tr[0]['ptr'],tr[0]['reg'])==(uid,2,1,a,value)
                assert len(q)==1 and q[0]['recipient']==uid and not q[0]['actual_read'] and q[0]['source']['feedback_product']==receipt
                assert n.mem[a]==value and n.ptr==a and c.mem==child_before
                self.postproduction_events.append(dict(receipt,word_after=list(n.mem[b:b+4])))
        yield from super().observe(t,slots())
    def profile_record(self):
        p=super().profile_record();p['postproduction_feedback']='native changed program self-WRITE adds a real continuous pre-birth child product after actual birth; independent effective supplier, one extra read; native register restored';return p
