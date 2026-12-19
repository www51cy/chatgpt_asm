"""Second arm derived from U1 witnessed production roles. Uses observed distinct PCs only."""
def witnessed(Base):
 class Roles(Base):
    def reset(self):
        super().reset();self.alloc=None;self.seals={};self.roles=None;self.reader=None
    def before(self,op,arg,ptr,reg,child):
        pc,word=self.current
        if child is None:
            if op==0:self.reset();self.alloc=pc
            return super().before(op,arg,ptr,reg,child)
        if op==4:self.seals[pc]=self.order
        if op==1:self.reader=pc
        if not (op==2 and arg%2==0 and self.stride and self.source and self.source[2]==reg):
            return super().before(op,arg,ptr,reg,child)
        if not self.roles and not self.writer and self.source[0]==1:
            used={self.reader,pc,self.alloc}
            seals=[q for q in self.seals if q not in used]
            if None not in used and len(used)==3 and seals:
                seal=max(seals,key=self.seals.get)
                d={}
                for q,code in [(self.alloc,0),(self.reader,1),(seal,4)]:
                    k=48+4*q;d[k],d[k+1]=divmod(code,3)
                d.update(enumerate(word,48+4*pc))
                if all(child[i] in (3,v) for i,v in d.items()):self.roles=d
        if self.roles:
            for i in sorted(self.roles):
                if child[i]==3 and self.roles[i]==reg:return i,reg
            addr=ptr if self.cursor is None else self.cursor
            for target in (3,reg,None):
                for j in range(92):
                    i=(addr+j*self.stride)%92
                    if i not in self.roles and (target is None or child[i]==target):return i,reg
        return super().before(op,arg,ptr,reg,child)
    def after(self,t,op,arg,pc,ptr,reg,child,word,value):
        grant=super().after(t,op,arg,pc,ptr,reg,child,word,value)
        if self.roles and child is not None and op==2 and arg%2==0 and self.source and self.source[2]==reg:
            self.cursor=(ptr+self.stride)%92
        return grant
 return Roles
