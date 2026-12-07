from asm_vm.arms import GatedPool
from asm_vm.isa import decode_code

def legal(word):
 o,a=decode_code(word)
 return (o!=2 or a in (0,1)) and (o!=3 or a in (0,2,3))

def veto(word,index,new,commit):
 if not commit or word[index]==new:return False
 after=list(word);after[index]=new
 return legal(word) and not legal(after)

class G1Pool(GatedPool):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs);self.vetoes=[]
 def _veto_gate(self,ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit):
  if address<48 or not would_commit or old==new:return False
  start=48+4*((address-48)//4);word=self.nodes[uid].mem[start:start+4];i=address-start
  assert word[i]==old
  decision=veto(word,i,new,would_commit)
  if decision:
   after=word.copy();after[i]=new
   self.vetoes.append(dict(ordinal=ordinal,tick=tick,uid=uid,pc=pc,address=address,old=old,new=new,before=word,proposed=after,state_sha256=state_sha256))
  return decision
