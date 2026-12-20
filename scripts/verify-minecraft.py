#!/usr/bin/env python3
"""Check exact target Minecraft Bedrock AArch64 ELF identity for 1.26.71.1."""
import hashlib,json,pathlib,re,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
def verify(path):
    target=json.loads((root/'compatibility/target.json').read_text())['minecraft']
    data=path.read_bytes()
    assert data[:6]==b'\x7fELF\x02\x01' and int.from_bytes(data[18:20],'little')==183, 'Not ELF64/AArch64'
    assert len(data)==target['size'], 'Wrong libminecraftpe.so size'
    digest=hashlib.sha256(data).hexdigest()
    assert digest==target['sha256'], 'Wrong Minecraft library SHA256 '+digest
    note=subprocess.check_output(['readelf','-n',str(path)],text=True)
    match=re.search(r'Build ID:\s*([0-9a-f]+)',note)
    assert match and match.group(1)==target['gnu_build_id'], 'Wrong Minecraft Build ID'
    print('PASS: supplied Minecraft 1.26.71.1 ELF64/AArch64 identity, SHA256, size and Build ID')
    (root/'reports/target_game_verification.json').write_text(json.dumps({'status':'PASS','minecraft_version':target['version_label'],'sha256':digest,'build_id':match.group(1),'size':len(data)},indent=2)+'\n')
if __name__=='__main__':
    assert len(sys.argv)==2, 'usage: verify-minecraft.py /path/to/libminecraftpe.so'
    verify(pathlib.Path(sys.argv[1]))
