#!/usr/bin/env python3
"""Offline package, target fingerprints, Android binary ABI and asset checks."""
import hashlib,io,json,pathlib,re,subprocess,sys,zipfile
root=pathlib.Path(__file__).resolve().parents[1]
target=json.loads((root/'compatibility/target.json').read_text())
def sha(data):return hashlib.sha256(data).hexdigest()
def check(path):
    assert path.name=='ChunkBaseUI_1.5.8.levipack' and path.is_file(),str(path)
    with zipfile.ZipFile(path) as z:
        names=set(z.namelist());p='chunkbase_ui/'
        assert z.testzip() is None
        assert len([n for n in names if n.endswith('.so')]) == 1
        assert all(n.startswith(p) for n in names)
        required={p+v for v in ['manifest.json','libchunkbase_ui.so','config/config.json','config/config.schema.json','resources/chunkbase_button.png','resources/compatibility.json','LICENSE.txt','resources/adblock/hosts.txt','resources/adblock/url_tokens.txt','resources/buttons/chest_minecart.svg','resources/buttons/chest_minecart_bfr.png','resources/buttons/chest_minecart_aft.png','resources/buttons/template_bfr.png','resources/buttons/template_aft.png']}
        assert not (required-names),f'Missing package members: {required-names}'
        assert all(not n.startswith('/') and '..' not in pathlib.PurePosixPath(n).parts for n in names)
        m=json.loads(z.read(p+'manifest.json'));cfg=json.loads(z.read(p+'config/config.json'));schema=json.loads(z.read(p+'config/config.schema.json'));compat=json.loads(z.read(p+'resources/compatibility.json'))
        assert m['type']=='preload-native' and m['version']=='1.5.8' and m['entry']=='libchunkbase_ui.so'
        assert m['minecraft_versions']==['1.26.7*']
        assert cfg['toggle_keybind']=='138' and 'toggle_keybind' in schema['properties']
        assert cfg['website_toggle_keybind']=='139' and 'website_toggle_keybind' in schema['properties']
        assert compat['minecraft']['sha256']==target['minecraft']['sha256'] and compat['levilauncher']['sha256']==target['levilauncher']['sha256']
        so=z.read(p+m['entry']);assert so[:6]==b'\x7fELF\x02\x01' and int.from_bytes(so[18:20],'little')==183
        assert so==(root/'build-arm64/libchunkbase_ui.so').read_bytes(),'Packaged binary differs from built ELF'
        assert b'PLGetModRegistration' in so and b'nativeOnKeyEvent' in so and b'chunkbase_ui' in so
        assert b'https://mcseedmap.net/Bedrock' in so
        assert m['icon'] in {n[len(p):] for n in names}
    print('PASS: levipack file structure, native entry, source binary identity and compatibility')
    print('ELF SHA256:',sha(so),'levipack SHA256:',sha(path.read_bytes()))
if __name__=='__main__':
    assert len(sys.argv)==2,'usage: verify-package.py ChunkBaseUI_1.5.8.levipack'
    check(pathlib.Path(sys.argv[1]))
