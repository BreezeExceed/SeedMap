#!/usr/bin/env python3
"""Check features/assets and mask compatibility against an original release."""
import json,zipfile,pathlib,sys,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
old_package=pathlib.Path(sys.argv[1]);old_source=pathlib.Path(sys.argv[2]);new_package=pathlib.Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(old_package) as o,zipfile.ZipFile(new_package) as n:
    old_names={f for f in o.namelist() if not f.endswith('/')}
    new_names={f for f in n.namelist() if not f.endswith('/')}
    assert new_names==old_names, (new_names-old_names,old_names-new_names)
    changes={f for f in new_names if o.read(f)!=n.read(f)}
    expected={'chunkbase_ui/manifest.json','chunkbase_ui/libchunkbase_ui.so','chunkbase_ui/resources/compatibility.json'}
    assert changes==expected,changes
    old_manifest=json.loads(o.read('chunkbase_ui/manifest.json'))
    new_manifest=json.loads(n.read('chunkbase_ui/manifest.json'))
    assert all(old_manifest[k]==new_manifest[k] for k in old_manifest if k not in ('version','minecraft_versions'))
    assert new_manifest['version']=='1.5.8' and new_manifest['minecraft_versions']==['1.26.7*']
    assert n.testzip() is None
    assert all(x.compress_type==zipfile.ZIP_DEFLATED for x in n.infolist())
    unchanged={f:sha(n.read(f)) for f in sorted(new_names-changes)}
with zipfile.ZipFile(old_source) as z:
    prefix='ChunkBaseUI_V1.5.6_Source/'
    previous=json.loads(z.read(prefix+'compatibility/target.json'))
    current=json.loads((root/'compatibility/target.json').read_text())
    for name,d in previous['bridge_abi'].items():
        orig=d['wildcard_signature'].split()
        new=current['bridge_abi'][name]['wildcard_signature'].split()
        assert len(orig)==len(new) and all(b=='??' or a==b for a,b in zip(orig,new)),name
    same_source=[]
    for path in sorted((root/'src').glob('*.cpp')):
        if path.name in ('ModMenuBridgeHooks.cpp','RuntimeState.cpp','FloatingButtonController.cpp'):continue
        rel=path.relative_to(root).as_posix()
        assert path.read_bytes()==z.read(prefix+rel),rel
        same_source.append(rel)
report={'status':'PASS','same_package_member_files':True,'unchanged_files_sha256':unchanged,'changed_members':sorted(changes),'unchanged_feature_translation_units':same_source,'old_mask_acceptance_superset':True,'package_sha256':sha(new_package.read_bytes()),'note':'Compared the original source and archive, not a live old preloader.'}
(root/'reports/feature_regression.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS: identical feature assets/config/licenses, unchanged feature units, previous masks accepted')
