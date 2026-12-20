"""Exact SQLite page delta, no SQL writes or machine execution."""
import gzip, hashlib, struct
H=lambda b:hashlib.sha256(b).hexdigest()
MAGIC=b'ASMDBD1\x00'
def pages(raw):
    assert raw[:16]==b'SQLite format 3\x00'
    p=int.from_bytes(raw[16:18],'big')
    p=65536 if p==1 else p
    assert p>=512 and p<=65536 and p&(p-1)==0 and len(raw)%p==0
    return p,[raw[i:i+p] for i in range(0,len(raw),p)]
def encode(base,target):
    p,a=pages(base);q,b=pages(target);assert p==q
    lookup={v:i for i,v in enumerate(a)}
    out=bytearray(MAGIC+struct.pack('>III',p,len(a),len(b)))
    reused=0
    for i,v in enumerate(b):
        if i<len(a) and a[i]==v:
            out+=struct.pack('>I',i+1);reused+=1
        elif v in lookup:
            out+=struct.pack('>I',lookup[v]+1);reused+=1
        else:
            out+=b'\x00'*4+v
    return gzip.compress(out,mtime=0),dict(pageBytes=p,basePages=len(a),targetPages=len(b),reusedPages=reused,newPages=len(b)-reused)
def decode(base,compressed,meta):
    assert H(base)==meta['baseSHA'] and len(base)==meta['baseSize']
    assert H(compressed)==meta['deltaSHA'] and len(compressed)==meta['deltaSize']
    p,a=pages(base);raw=gzip.decompress(compressed)
    assert raw[:8]==MAGIC
    q,na,nb=struct.unpack_from('>III',raw,8)
    assert p==q and na==len(a) and nb*p==meta['targetSize']
    out=bytearray();pos=20
    for _ in range(nb):
        idx=struct.unpack_from('>I',raw,pos)[0];pos+=4
        if idx:
            assert idx<=len(a);out+=a[idx-1]
        else:
            assert pos+p<=len(raw);out+=raw[pos:pos+p];pos+=p
    assert pos==len(raw) and len(out)==meta['targetSize'] and H(out)==meta['targetSHA']
    return bytes(out)
