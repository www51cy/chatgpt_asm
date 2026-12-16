"""M3 verified-original storage interface.

Sealed files are opened read-only, hashed once, pinned by inode and held under
a Linux read lease (F_SETLEASE/F_RDLCK). Any later write-open/truncate by
another process (or the same process) breaks the lease and signals SIGIO;
unlink/replacement is detected by path inode identity. Normal operations
therefore do not re-read sealed originals; an invalidation forces full
re-authentication before use. Failures are fail-closed; no metadata-only
substitute is used for content.
"""
import fcntl, os, signal, hashlib, stat
H=lambda b: hashlib.sha256(b).hexdigest()
F_SETLEASE=1024
F_GETLEASE=1025
F_RDLCK=0
F_UNLCK=2
_breaks=[0]
def _sigio(sig,frame):
    _breaks[0]+=1
signal.signal(signal.SIGIO,_sigio)

def breaks():
    return _breaks[0]

class Invalid(ValueError):
    pass

class Sealed:
    def __init__(self):
        self.files={}
        self.breaks=_breaks[0]
        self.checks=0
    def __len__(self):return len(self.files)
    def clear(self):
        for fd,dev,ino,h,size in self.files.values():
            try:os.close(fd)
            except OSError:pass
        self.files.clear()
        self.breaks=_breaks[0]
    def reset_breaks(self):
        self.breaks=_breaks[0]
    def open_sealed(self,path):
        """Open read-only, pin ownership by read lease, verify path identity."""
        path=str(path)
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            st=os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise Invalid('sealed path type')
            fcntl.fcntl(fd,F_SETLEASE,F_RDLCK)
            cur=os.stat(path)
            if (cur.st_dev,cur.st_ino)!=(st.st_dev,st.st_ino):
                raise Invalid('sealed path replaced')
            if fcntl.fcntl(fd,F_GETLEASE)!=F_RDLCK:
                raise Invalid('lease not held')
            return fd,st.st_dev,st.st_ino,st.st_size
        except Exception:
            try:os.close(fd)
            except OSError:pass
            raise
    def register(self,path,fd,dev,ino,digest,size):
        path=str(path)
        try:
            if fcntl.fcntl(fd,F_GETLEASE)!=F_RDLCK:
                raise Invalid('lease not held')
            st=os.stat(path)
        except Exception:
            try:os.close(fd)
            except OSError:pass
            raise
        if (st.st_dev,st.st_ino)!=(dev,ino) or st.st_size!=size:
            try:os.close(fd)
            except OSError:pass
            raise Invalid('sealed path replaced')
        self.files[path]=(fd,dev,ino,digest,size)
        return digest
    def seal_bytes(self,path,expected_hash=None):
        """Open path, hash the pinned fd (one read), hold read lease."""
        path=str(path)
        if path in self.files:
            if expected_hash is not None and self.files[path][3]!=expected_hash:
                raise Invalid('sealed content mismatch')
            return self.files[path][3]
        fd,dev,ino,size=self.open_sealed(path)
        try:
            h=hashlib.sha256();total=0
            os.lseek(fd,0,0)
            while True:
                b=os.read(fd,65536)
                if not b:break
                total+=len(b);h.update(b)
            digest=h.hexdigest()
            if expected_hash is not None and digest!=expected_hash:
                raise Invalid('sealed content mismatch')
            if total!=size:
                raise Invalid('sealed size changed')
            return self.register(path,fd,dev,ino,digest,total)
        except Exception:
            try:os.close(fd)
            except OSError:pass
            raise
    def unseal(self,path):
        rec=self.files.pop(str(path),None)
        if rec:
            try:os.close(rec[0])
            except OSError:pass
    def unseal_under(self,directory):
        prefix=str(directory)+os.sep
        for p in list(self.files):
            if p.startswith(prefix):self.unseal(p)
    def valid(self):
        if _breaks[0]!=self.breaks:
            return False
        for path,(fd,dev,ino,h,size) in self.files.items():
            self.checks+=1
            try:
                if fcntl.fcntl(fd,F_GETLEASE)!=F_RDLCK:
                    return False
                st=os.stat(path)
            except (OSError,ValueError):
                return False
            if (st.st_dev,st.st_ino)!=(dev,ino) or st.st_size!=size:
                return False
        return True
    def check_path(self,path,expected_hash):
        rec=self.files.get(str(path))
        if not rec:return False
        fd,dev,ino,h,size=rec
        if h!=expected_hash:return False
        self.checks+=1
        try:
            if fcntl.fcntl(fd,F_GETLEASE)!=F_RDLCK:return False
            st=os.stat(path)
        except (OSError,ValueError):
            return False
        return (st.st_dev,st.st_ino)==(dev,ino) and st.st_size==size
    def counts(self):
        return dict(files=len(self.files),bytes=sum(v[4] for v in self.files.values()))
