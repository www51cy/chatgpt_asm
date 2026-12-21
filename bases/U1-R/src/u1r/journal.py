"""D05 engineering journal: one writer, separately durable SQLite authority.

No natural-run approval; both paths are local prototype storage. Independent
authority means writer data rollback cannot roll back its separate database
under this trust assumption, not a deployed independent service or power-loss proof.
"""
import gzip,json,os,sqlite3,tempfile,stat,io,errno
from pathlib import Path
from . import continuity as co
from .state import enc, World as BaseWorld, _rows_from_image

MAX_SEGMENT=4352
MAX_EVENT_BYTES=256*1024 # host I/O policy, not physical credit
MAX_BYTES=64*1024*1024 # bounded combined receipt/event segment
MAX_ANCHOR_BYTES=16384
MAX_INDEX=999999999999
MAX_LINE_BYTES=MAX_EVENT_BYTES+co._MAX_RECEIPT_BYTES+4
_JOURNAL_SOURCE=Path(__file__)
_JOURNAL_ID=co.sha256(_JOURNAL_SOURCE.read_bytes()).hexdigest()

def _sync(folder):
    d=os.open(folder,os.O_RDONLY)
    try:os.fsync(d)
    finally:os.close(d)

def _blob(path,max_bytes):
    path=Path(path)
    if not stat.S_ISREG(path.lstat().st_mode):raise ValueError('not regular journal object')
    flags=os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0)
    try:fd=os.open(path,flags)
    except OSError as e:
        if e.errno==errno.ELOOP:raise ValueError('not regular journal object') from e
        raise
    with os.fdopen(fd,'rb') as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode):raise ValueError('not regular journal object')
        if not 0<=info.st_size<=max_bytes:raise ValueError('segment exceeds bound')
        # Do not allocate the entire ceiling for a small on-disk object.
        raw=f.read(info.st_size+1)
        if len(raw)!=info.st_size or f.read(1):raise ValueError('journal object size changed')
    return raw

def _publish(path,raw):
    path=Path(path)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.segment-')
    try:
        with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        try:os.link(tmp,path)
        except FileExistsError:
            if _blob(path,len(raw))!=raw:raise ValueError('archive conflict')
    finally:os.unlink(tmp)
    _sync(path.parent)

def _event(raw,rec):
    if len(raw)>MAX_EVENT_BYTES or co.sha256(raw).hexdigest()!=rec['event']:
        raise ValueError('event identity mismatch')
    evt=json.loads(raw)
    if type(evt) is not dict or enc(evt)!=raw:raise ValueError('event encoding')
    return evt

def _anchor(w,ctx):
    b=w.base
    return enc({'context':ctx.identity(),'rows':b.rows,'history':w.history,
                'tick':b.tick,'cursor':b.cursor,'credit':b.credit})

def _restore_anchor(raw,root,ctx,u):
    if type(raw) is not bytes or len(raw)>MAX_ANCHOR_BYTES:raise ValueError('anchor size')
    x=json.loads(raw)
    if type(x) is not dict or set(x)!= {'context','rows','history','tick','cursor','credit'} or enc(x)!=raw or x['context']!=ctx.identity():
        raise ValueError('anchor encoding')
    b=object.__new__(BaseWorld)
    for key,value in (('profile',ctx.profile),('rows',_rows_from_image(x['rows'])),('tick',x['tick']),
                      ('tape',root.base.tape),('cursor',x['cursor']),('credit',x['credit'])):
        object.__setattr__(b,key,value)
    b._validate_boundary()
    w=co.World(b,_rows_from_image(x['history']))
    if b.tick!=root.base.tick+u[0] or b.cursor!=root.base.cursor+u[0] or co._state(w,ctx)!=u[2]:
        raise ValueError('anchor state mismatch')
    return w

def _unitname(i):return f'{i:012d}.json'
def _index(name):
    if len(name)!=17 or not name.endswith('.json') or not name[:12].isascii() or not name[:12].isdigit():
        raise ValueError('bad unit/event filename')
    i=int(name[:12])
    if not 1<=i<=MAX_INDEX:raise ValueError('bad unit/event index')
    return i
def _segname(first,last):return f'{first:012d}-{last:012d}'

class Authority:
    """CAS authority, separate from writer directory, externally pinned identity."""
    def __init__(self,path,root,expected_root,expected_law,identity,writer_folder,*,create=False):
        if type(identity) is not str or not identity:raise ValueError('authority identity required')
        self.path=Path(path).resolve();self.root=root;self.writer=Path(writer_folder).resolve()
        if self.path.is_relative_to(self.writer):raise ValueError("authority must be outside writer directory")
        self.ctx=co.open_context(root,expected_root,expected_law);self.key=self.ctx.identity()
        if create:
            fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        elif not self.path.is_file():raise ValueError('authority missing: recovery blocked')
        # Existing authority must never silently become a new empty database.
        self.db=sqlite3.connect(self.path.as_uri()+'?mode=rw',uri=True,isolation_level=None)
        try:
            self.db.execute('PRAGMA synchronous=FULL')
            if create:
                self.db.executescript('''BEGIN IMMEDIATE;
                  CREATE TABLE metadata(identity TEXT NOT NULL, context TEXT NOT NULL, writer TEXT NOT NULL, journal TEXT NOT NULL);
                  CREATE TABLE units(i INTEGER PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL);
                  CREATE TABLE anchor(singleton INTEGER PRIMARY KEY CHECK(singleton=0), i INTEGER NOT NULL, image BLOB NOT NULL);
                  CREATE TABLE segments(first INTEGER PRIMARY KEY, last INTEGER UNIQUE NOT NULL, manifest TEXT NOT NULL);
                  ''')
                with self.db:
                    self.db.execute('INSERT INTO metadata VALUES(?,?,?,?)',(identity,self.key,str(self.writer),_JOURNAL_ID))
                    self.db.execute('INSERT INTO units VALUES(0,?,?)',(self.key,co._state(root,self.ctx)))
                    self.db.execute('INSERT INTO anchor VALUES(0,0,?)',(_anchor(root,self.ctx),))
                _sync(self.path.parent)
            if self.db.execute('SELECT identity,context,writer,journal FROM metadata').fetchall()!=[(identity,self.key,str(self.writer),_JOURNAL_ID)]:
                raise ValueError('authority identity mismatch')
            u,_=self.head();self.anchor(u)
        except BaseException:
            self.db.close()
            raise
    def close(self):self.db.close()
    def head(self):
        if co.sha256(_JOURNAL_SOURCE.read_bytes()).hexdigest()!=_JOURNAL_ID or co.physics_id()!=self.ctx.law:raise ValueError('journal or implementation source changed')
        u=self.db.execute('SELECT i,digest,state FROM units ORDER BY i DESC LIMIT 1').fetchone()
        a=self.db.execute('SELECT last,manifest FROM segments ORDER BY last DESC LIMIT 1').fetchone()
        if self.unit(0)!=(self.key,co._state(self.root,self.ctx)):raise ValueError('authority root mismatch')
        limit=min(MAX_INDEX,len(self.root.base.tape)-self.root.base.cursor,2**64-1-self.root.base.tick)
        if u is None or type(u[0]) is not int or not 0<=u[0]<=limit or not all(co._is_digest(x) for x in u[1:]):
            raise ValueError('invalid authority head')
        if a is None:a=(0,self.key)
        if type(a[0]) is not int or not 0<=a[0]<=u[0] or not co._is_digest(a[1]):raise ValueError('invalid archive head')
        return u,a
    def anchor(self,u):
        row=self.db.execute('SELECT i,image FROM anchor WHERE singleton=0').fetchone()
        if row is None or row[0]!=u[0]:raise ValueError('anchor missing or stale')
        return _restore_anchor(row[1],self.root,self.ctx,u)
    def event(self,i,record):
        return _event(_blob(self.writer/'events'/_unitname(i),MAX_EVENT_BYTES),record)
    def unit(self,i):
        row=self.db.execute('SELECT digest,state FROM units WHERE i=?',(i,)).fetchone()
        if row is None:raise ValueError('unknown confirmed unit')
        return row
    def segments(self):
        return self.db.execute('SELECT first,last,manifest FROM segments ORDER BY first')
    def authenticate(self,i,record):
        co._validate_receipt(record)
        if record['context']!=self.key or self.unit(i)!=(co.digest(record),record['after']):
            raise ValueError('unit differs from authority')
        return record
    def confirm_unit(self,i,expected,w,path):
        if type(i) is not int or not 1<=i<=MAX_INDEX or Path(path).absolute()!=self.writer/'units'/_unitname(i):raise ValueError('unit location or index')
        rec=co.read(path)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            u,_=self.head()
            if i<=u[0]:
                self.authenticate(i,rec);self.event(i,rec);return self.unit(i)
            if i!=u[0]+1 or expected!=u:raise ValueError('unit CAS mismatch')
            self.anchor(u)
            # Bind complete dynamic boundary AND immutable tape to the pinned root.
            if type(w) is not co.World or (w.base.tape is not self.root.base.tape and w.base.tape!=self.root.base.tape) or co._state(w,self.ctx)!=u[2]:
                raise ValueError('untrusted confirmation before-state')
            after,actual,evt=co._record(w,self.ctx,u[1])
            if enc(actual)!=enc(rec) or enc(self.event(i,rec))!=enc(evt):raise ValueError('confirmation replay mismatch')
            token=(co.digest(actual),co._state(after,self.ctx))
            self.db.execute('INSERT INTO units VALUES(?,?,?)',(i,*token))
            self.db.execute('UPDATE anchor SET i=?,image=? WHERE singleton=0',(i,_anchor(after,self.ctx)))
            return token
    def segment_records(self,folder,first,last,expected_manifest=None,*,include_events=False):
        if Path(folder).absolute()!=self.writer/'archive' or type(first) is not int or type(last) is not int or not 1<=first<=last or last-first+1>MAX_SEGMENT:raise ValueError('invalid segment range')
        stem=_segname(first,last);folder=Path(folder)
        raw_m=_blob(folder/(stem+'.json'),2048);m=json.loads(raw_m)
        if enc(m)!=raw_m:raise ValueError('noncanonical manifest')
        body=_blob(folder/(stem+'.gz'),MAX_BYTES+65536)
        if type(m) is not dict or set(m)!= {'context','first','last','previous','head','body_sha','raw_sha','raw_bytes','previous_segment'}:
            raise ValueError('manifest schema')
        if (m['context']!=self.key or type(m['first']) is not int or type(m['last']) is not int or
            type(m['raw_bytes']) is not int or not 0<=m['raw_bytes']<=MAX_BYTES or
            any(not co._is_digest(m[k]) for k in ('context','previous','head','body_sha','raw_sha','previous_segment')) or
            (m['first'],m['last'])!=(first,last) or m['previous']!=self.unit(first-1)[0] or
            m['head']!=self.unit(last)[0] or m['body_sha']!=co.sha256(body).hexdigest()):
            raise ValueError('segment identity mismatch')
        mh=co.sha256(raw_m).hexdigest()
        if expected_manifest is not None and mh!=expected_manifest:raise ValueError('unconfirmed manifest')
        # Bound decoded bytes per line; ordinary recovery retains only receipts.
        records=[];size=0;h=co.sha256()
        with gzip.GzipFile(fileobj=io.BytesIO(body),mode='rb') as f:
            for i in range(first,last+1):
                line=f.readline(MAX_LINE_BYTES+1)
                size+=len(line)
                if not line or len(line)>MAX_LINE_BYTES or size>m['raw_bytes']:raise ValueError('archive line/size bound')
                h.update(line)
                pair=json.loads(line)
                if type(pair) is not list or len(pair)!=2 or enc(pair)+b'\n'!=line:raise ValueError('archive record bytes')
                rec,evt=pair
                self.authenticate(i,rec);_event(enc(evt),rec)
                records.append((rec,evt) if include_events else rec)
            if f.read(1):raise ValueError('extra archive bytes')
        if size!=m['raw_bytes'] or h.hexdigest()!=m['raw_sha']:raise ValueError('archive raw identity')
        return m,mh,records
    def confirm_archive(self,folder,first,last,expected):
        if type(first) is not int or type(last) is not int or not 1<=first<=last:raise ValueError('archive sequence')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            u,a=self.head()
            if last<=a[0]:
                old=self.db.execute('SELECT manifest FROM segments WHERE first=? AND last=?',(first,last)).fetchone()
                if old is None:raise ValueError('archive overlap')
                self.segment_records(folder,first,last,old[0]);return old[0]
            if expected!=a or first!=a[0]+1 or last>u[0]:raise ValueError('archive CAS mismatch')
            m,mh,_=self.segment_records(folder,first,last)
            if m['previous_segment']!=a[1]:raise ValueError('archive chain mismatch')
            self.db.execute('INSERT INTO segments VALUES(?,?,?)',(first,last,mh))
            return mh

class Journal:
    """Writer uses only the actual shared transition; recover from trusted U/A."""
    def __init__(self,folder,authority,*,create=False):
        self.folder=Path(folder).resolve();self.a=authority
        if self.folder!=authority.writer:raise ValueError('writer identity mismatch')
        self.units=self.folder/'units';self.archive=self.folder/'archive';self.events=self.folder/'events'
        if create:
            self.folder.mkdir();self.units.mkdir();self.archive.mkdir();self.events.mkdir();_sync(self.folder);_sync(self.folder.parent)
        elif not self.units.is_dir() or not self.archive.is_dir() or not self.events.is_dir():raise ValueError('journal missing')
        self.w,self.u=self.recover()
    def _records(self,u,a):
        expected=1;previous_segment=self.a.key
        for first,last,mh in self.a.segments():
            if first!=expected:raise ValueError('archive gap')
            m,_,records=self.a.segment_records(self.archive,first,last,mh)
            if m['previous_segment']!=previous_segment:raise ValueError('archive predecessor mismatch')
            yield from records
            expected=last+1;previous_segment=mh
        if expected!=a[0]+1 or previous_segment!=a[1]:raise ValueError('archive authority gap')
        for i in range(expected,u[0]+1):
            rec=self.a.authenticate(i,co.read(self.units/_unitname(i)));self.a.event(i,rec);yield rec
    def recover(self,*,verify_physics=False):
        u,a=self.a.head()
        w=self.a.anchor(u)
        if verify_physics:
            actual=co.replay(self.a.root,self.a.ctx.root,self.a.ctx.law,self._records(u,a),u[1])
            if actual!=w:raise ValueError('anchor replay mismatch')
        else:
            head=self.a.key;before=co._state(self.a.root,self.a.ctx);n=0
            for n,rec in enumerate(self._records(u,a),1):
                if (rec['previous']!=head or rec['before']!=before or
                    rec['tick']!=self.a.root.base.tick+n-1 or rec['cursor']!=self.a.root.base.cursor+n-1):
                    raise ValueError('confirmed record discontinuity')
                head=co.digest(rec);before=rec['after']
            if (n,head,before)!=u:raise ValueError('confirmed chain mismatch')
        if co._state(w,self.a.ctx)!=u[2]:raise ValueError('authority state mismatch')
        # No confirmed tail is silently lost. Extra suffix beyond one is illegal.
        pending=[]
        for p in self.units.iterdir():
            if p.name.startswith('.receipt-'):continue # uncommitted temp, not authority
            i=_index(p.name)
            if i>u[0]:
                pending.append(i)
                if len(pending)>1:raise ValueError("multiple unconfirmed units")
        if pending and pending!=[u[0]+1]:raise ValueError('multiple unconfirmed units')
        if pending:
            rec=co.read(self.units/_unitname(pending[0]))
            if w.base.cursor==len(w.base.tape) or w.base.tick==2**64-1:raise ValueError('tail beyond physical boundary')
            _,actual,_=co._record(w,self.a.ctx,u[1])
            if enc(rec)!=enc(actual):raise ValueError('unconfirmed tail mismatch')
            self.a.event(pending[0],rec)
        for p in self.events.iterdir():
            if p.name.startswith('.segment-'):continue
            if _index(p.name)>u[0]+1:raise ValueError('bad event index')
            # A single event-only suffix is unpublished; advance must reproduce it exactly.
        orphan=self.events/_unitname(u[0]+1)
        if not pending and os.path.lexists(orphan):
            if w.base.cursor==len(w.base.tape) or w.base.tick==2**64-1:raise ValueError('event beyond physical boundary')
            _,actual,_=co._record(w,self.a.ctx,u[1]);self.a.event(u[0]+1,actual)
        self.w,self.u=w,u
        return w,u
    def advance(self,*,fault=None):
        u,_=self.a.head()
        if u!=self.u or self.w!=self.a.anchor(u):raise ValueError('writer must recover')
        i=u[0]+1
        if i>MAX_INDEX:raise ValueError('journal index bound')
        after,rec,evt=co._record(self.w,self.a.ctx,u[1])
        raw=enc(evt);_event(raw,rec)
        _publish(self.events/_unitname(i),raw)
        if fault:fault('after_event_publish')
        path=self.units/_unitname(i);co.publish(path,rec)
        if fault:fault('after_publish')
        token=self.a.confirm_unit(i,u,self.w,path)
        if fault:fault('after_confirm')
        self.w=after;self.u=(i,*token)
        return rec,self.u
    def pack(self,last,*,fault=None):
        u,a=self.a.head();first=a[0]+1
        if type(last) is not int or not 1<=last<=u[0]:raise ValueError('archive bounds')
        if last<=a[0]:
            old=self.a.db.execute('SELECT first,manifest FROM segments WHERE last=?',(last,)).fetchone()
            if old is None:raise ValueError('archive overlap')
            self.a.segment_records(self.archive,old[0],last,old[1])
            return old[0],last,old[1]
        if last-first+1>MAX_SEGMENT:raise ValueError('archive bounds')
        # Stream canonical lines into the compressed body; do not retain raw
        # segment or list of decoded events in memory.
        size=0;h=co.sha256();buf=io.BytesIO()
        with gzip.GzipFile(fileobj=buf,mode='wb',mtime=0) as f:
            for i in range(first,last+1):
                r=self.a.authenticate(i,co.read(self.units/_unitname(i)));line=enc([r,self.a.event(i,r)])+b'\n'
                size+=len(line)
                if size>MAX_BYTES or len(line)>MAX_LINE_BYTES:raise ValueError('segment exceeds bound')
                h.update(line);f.write(line)
        body=buf.getvalue();stem=_segname(first,last)
        m={'context':self.a.key,'first':first,'last':last,'previous':self.a.unit(first-1)[0],
           'head':self.a.unit(last)[0],'raw_bytes':size,'raw_sha':h.hexdigest(),
           'body_sha':co.sha256(body).hexdigest(),'previous_segment':a[1]}
        _publish(self.archive/(stem+'.gz'),body)
        _publish(self.archive/(stem+'.json'),enc(m))
        if fault:fault('after_archive_publish')
        mh=self.a.confirm_archive(self.archive,first,last,a)
        if fault:fault('after_archive_confirm')
        return first,last,mh
    def reclaim(self,first,last,*,fault=None):
        self.a.head()
        if type(first) is not int or type(last) is not int or not 1<=first<=last:raise ValueError('archive sequence')
        row=self.a.db.execute('SELECT manifest FROM segments WHERE first=? AND last=?',(first,last)).fetchone()
        if row is None:raise ValueError('archive not confirmed')
        _,_,records=self.a.segment_records(self.archive,first,last,row[0])
        # First authenticate ALL remaining sources. No deletion until every
        # source passes, while allowing partially reclaimed sources after crash.
        for i,r in enumerate(records,first):
            path=self.units/_unitname(i);ep=self.events/_unitname(i)
            if os.path.lexists(ep):self.a.event(i,r)
            if os.path.lexists(path) and co.read(path)!=r:raise ValueError('source differs from archive')
        for i in range(first,last+1):
            path=self.units/_unitname(i);ep=self.events/_unitname(i)
            if os.path.lexists(path):
                path.unlink()
                if fault:fault("after_reclaim_delete")
            if os.path.lexists(ep):
                ep.unlink()
                if fault:fault('after_reclaim_event_delete')
        _sync(self.units);_sync(self.events)
