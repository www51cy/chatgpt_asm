"""Build the frozen unified candidate from the pinned M5 CORE zip.

The candidate is a byte-for-byte copy of the zip's design/ files with two
explicit semantic patches (d04_composition.js and d04_isa_rom.js).  No other
file is edited.  Run from repository root.
"""
import hashlib
import json
import pathlib
import shutil
import zipfile

ROOT = pathlib.Path('.').resolve()
HERE = pathlib.Path(__file__).resolve().parent
ZIP = ROOT / 'local-archive/ASM_M5_ORIGIN128_complete_CORE.zip'
ZIP_SHA = 'e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
DESIGN = ROOT / 'design'
CAND = HERE / 'candidate'
MANIFEST = HERE / 'manifest.json'


def sha(b):
    return hashlib.sha256(b).hexdigest()


PATCHES = {
    'd04_composition.js': [
        (
            "  const fault=()=>{set(j,'status',3);set(j,'fault',1);return 'fault'}",
            "  const fault=()=>{set(j,'pc',op('MOD',op('ADD',pc+1)%11));return 'soft_fault'}",
        ),
        (
            "  let code=op('PAIR',3*d[0]+d[1]),arg=op('PAIR',3*d[2]+d[3])\n  let [name,which,ptr,reg]=op('DECODE',c.op_table[code][arg]).split(' ')",
            "  let code=op('PAIR',3*d[0]+d[1]),arg=op('PAIR',3*d[2]+d[3])\n"
            "  if(code===0)arg=0\n"
            "  else if(code===1)arg=0\n"
            "  else if(code===2)arg=arg%2\n"
            "  else if(code===3)arg=[0,2,3][arg%3]\n"
            "  else if(code===4)arg=0\n"
            "  else if(code===5)arg=0\n"
            "  let [name,which,ptr,reg]=op('DECODE',c.op_table[code][arg]).split(' ')",
        ),
        (
            "   if(s===1)return 'refuse'",
            "   if(s===1)return name==='ALLOC'?advance():'refuse'",
        ),
        (
            "   return 'refuse'\n  }\n  if(name==='W'||name==='R'){",
            "   advance();return 'refuse_advance'\n  }\n  if(name==='W'||name==='R'){",
        ),
    ],
    'd04_isa_rom.js': [
        (
            "  emit('LD','v','idx',F.payload[0]+96+2*i,2);eq('tmp','v',3);br('tmp','fault')",
            "  emit('LD','v','idx',F.payload[0]+96+2*i,2);eq('tmp','v',3);br('tmp','badfetch')",
        ),
        (
            " emit('MOD','arg','code',9);emit('ADD','pc','pc',1);emit('MOD','pc','pc',11)",
            " emit('LT','tmp','code',9);br('tmp','norm0')\n"
            " emit('LT','tmp','code',18);br('tmp','norm1')\n"
            " emit('LT','tmp','code',27);br('tmp','norm2')\n"
            " emit('LT','tmp','code',36);br('tmp','norm3')\n"
            " emit('LT','tmp','code',45);br('tmp','norm4')\n"
            " emit('LT','tmp','code',54);br('tmp','norm5')\n"
            " go('norm_done')\n"
            " label('norm0');mov('code',0);go('norm_done')\n"
            " label('norm1');mov('code',9);go('norm_done')\n"
            " label('norm2');emit('MOD','arg','code',2);emit('ADD','code','arg',18);go('norm_done')\n"
            " label('norm3');emit('MOD','arg','code',3);eq('tmp','arg',0);br('tmp','norm3z');emit('ADD','arg','arg',1)\n"
            " label('norm3z');emit('ADD','code','arg',27);go('norm_done')\n"
            " label('norm4');mov('code',36);go('norm_done')\n"
            " label('norm5');mov('code',45);go('norm_done')\n"
            " label('norm_done');emit('MOD','arg','code',9);emit('ADD','pc','pc',1);emit('MOD','pc','pc',11)",
        ),
        (
            " label('alloc');eq('tmp','s',1);br('tmp','end');mov('slot',0)",
            " label('alloc');eq('tmp','s',1);br('tmp','repeated');mov('slot',0)",
        ),
        (
            " label('next');emit('ADD','slot','slot',1);emit('LT','tmp','slot','C');br('tmp','scan');go('end')",
            " label('next');emit('ADD','slot','slot',1);emit('LT','tmp','slot','C');br('tmp','scan');go('repeated')",
        ),
        (
            " label('fault');one();st(A,'status',3);st(A,'fault',1);go('publish')",
            " label('badfetch');emit('ADD','pc','pc',1);emit('MOD','pc','pc',11);one();go('advance')\n"
            " label('fault');one();go('advance')",
        ),
    ],
}


def main():
    zbytes = ZIP.read_bytes()
    assert sha(zbytes) == ZIP_SHA, 'pinned zip sha'
    if CAND.exists():
        shutil.rmtree(CAND)
    CAND.mkdir(parents=True)
    files = {}
    zip_design = []
    with zipfile.ZipFile(ZIP) as z:
        names = sorted(n for n in z.namelist() if n.startswith('design/') and not n.endswith('/'))
        assert len(names) == 217
        for name in names:
            rel = name[len('design/'):]
            data = z.read(name)
            # The repository design tree must be byte-identical to the zip design tree.
            repo = DESIGN / rel
            assert repo.is_file() and repo.read_bytes() == data, ('repo design differs', rel)
            zip_design.append(rel)
            if rel in PATCHES:
                text = data.decode('utf-8')
                for old, new in PATCHES[rel]:
                    assert text.count(old) == 1, ('patch anchor', rel, old[:50])
                    text = text.replace(old, new)
                data = text.encode('utf-8')
            out = CAND / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            files[rel] = sha(data)
    assert sorted(files) == sorted(zip_design)
    repo_extra = sorted(
        str(p.relative_to(DESIGN)) for p in DESIGN.rglob('*') if p.is_file()
        if str(p.relative_to(DESIGN)) not in set(zip_design)
    )
    assert repo_extra == ['__pycache__/d04_stream_archive.cpython-313.pyc', '__pycache__/d04_version_edges.cpython-313.pyc']
    manifest = {
        'format': 'd09-unified-frozen-candidate-v1',
        'source_zip': str(ZIP.relative_to(ROOT)),
        'source_zip_sha256': ZIP_SHA,
        'design_files': len(zip_design),
        'repo_design_equal': True,
        'repo_design_ignored_extras': repo_extra,
        'patched_files': sorted(PATCHES),
        'patches': {k: [{'old': o, 'new': n} for o, n in v] for k, v in PATCHES.items()},
        'candidate_files_sha256': dict(sorted(files.items())),
        'candidate_tree_sha256': sha('\n'.join(f'{h}  {p}' for p, h in sorted(files.items())).encode()),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print(json.dumps({
        'files': len(files),
        'tree_sha256': manifest['candidate_tree_sha256'],
        'patched': {p: files[p] for p in sorted(PATCHES)},
    }, indent=2))


if __name__ == '__main__':
    main()
