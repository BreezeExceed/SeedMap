#!/usr/bin/env python3
"""Validate the supplied 1.7.8 launcher and all twelve source-embedded masks."""
import hashlib, json, pathlib, re, subprocess, sys
root = pathlib.Path(__file__).resolve().parents[1]
target = json.loads((root/'compatibility/target.json').read_text())
def cmd(*args):return subprocess.check_output(args,text=True)
def check(path):
    data=path.read_bytes()
    assert data[:6]==b'\x7fELF\x02\x01' and int.from_bytes(data[18:20],'little')==183
    digest=hashlib.sha256(data).hexdigest()
    assert digest==target['levilauncher']['sha256'], f'Unexpected preloader SHA256: {digest}'
    assert len(data)==target['levilauncher']['size']
    assert target['levilauncher']['gnu_build_id'] in cmd('readelf','-n',str(path))
    sec=re.search(r'\s\.text\s+PROGBITS\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)',cmd('readelf','-W','-S',str(path)))
    assert sec, 'ELF text section missing'
    va,offset,size=[int(v,16) for v in sec.groups()]
    executable=data[offset:offset+size]
    syms={}
    for line in cmd('readelf','-W','-s',str(path)).splitlines():
        m=re.search(r'\s([0-9a-f]{16})\s+(\d+)\s+FUNC\s+\S+\s+\S+\s+\d+\s(\S+)$',line)
        if m:syms[m.group(3)]=(int(m.group(1),16),int(m.group(2)))
    source=(root/'src/ModMenuBridgeHooks.cpp').read_text()
    checked={}
    for name,desc in target['bridge_abi'].items():
        v,n=syms[desc['symbol']]
        assert v==int(desc['rva'],16) and n==desc['symbol_size'], name
        pattern=desc['wildcard_signature'].split()
        values=[0 if t=='??' else int(t,16) for t in pattern]
        mask=[0 if t=='??' else 255 for t in pattern]
        assert 0 in mask and len(values)<=n
        for suffix, expected in [('Signature',values), ('Mask',mask)]:
            block=re.search(r'constexpr u8 k'+name+suffix+r'\[\] = \{(.*?)\};',source,re.S)
            assert block
            assert [int(x,16) for x in re.findall(r'0x([0-9A-Fa-f]{2})',block[1])]==expected, (name,suffix)
        regex=b''.join(b'.' if not m else re.escape(bytes([b])) for b,m in zip(values,mask))
        matches=[va+m.start() for m in re.finditer(b'(?='+regex+b')',executable,re.S) if m.start()%4==0]
        assert matches==[v],f'{name} is not unique at the named target: {matches[:7]}'
        checked[name]={'rva':hex(v),'symbol_size':n,'matches':len(matches)}
    assert len(checked)==12
    for name, stub in target['branch_stubs'].items():
        addr,n=syms[stub['symbol']]
        assert addr==int(stub['rva'],16) and n==stub['size']==4
        word=int.from_bytes(executable[addr-va:addr-va+4],'little')
        assert word&0xfc000000==0x14000000
        displacement=word&0x03ffffff
        displacement-=0x04000000 if displacement&0x02000000 else 0
        jump=addr+4*displacement
        assert jump==int(stub['target_rva'],16)==int(checked[stub['target']]['rva'],16)
    print('PASS: 1.7.8 preloader identity, 12 unique source patterns, 3 direct branch stubs')
    return {'status':'PASS','preloader_sha256':digest,'verified_symbols':checked,'verified_branch_stubs':target['branch_stubs']}
if __name__=='__main__':
    assert len(sys.argv)==2,'usage: verify-target-abi.py /path/to/libpreloader.so'
    result=check(pathlib.Path(sys.argv[1]))
    (root/'reports').mkdir(exist_ok=True)
    (root/'reports/target_abi_verification.json').write_text(json.dumps(result,indent=2)+'\n')
