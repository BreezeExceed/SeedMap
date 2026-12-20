#!/usr/bin/env python3
"""Reproduce the CMake native-only build using the NDK compiler directly."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os, re, shutil, subprocess, sys
root=Path(__file__).resolve().parents[1]
build=root/'build-arm64'
build.mkdir(exist_ok=True)
compiler=Path(os.environ['NDK_ROOT'])/'toolchains/llvm/prebuilt/linux-x86_64/bin/clang++'
preloader=Path(os.environ['PRELOADER_SO']).resolve()
flags=['--target=aarch64-linux-android28','-std=c++20','-O3','-DNDEBUG','-fPIC',
       '-fvisibility=hidden','-fvisibility-inlines-hidden','-fno-exceptions','-fno-rtti',
       '-fno-stack-protector','-fno-unwind-tables','-fno-asynchronous-unwind-tables',
       '-ffreestanding','-mno-outline-atomics','-nostdinc++',
       '-Wall','-Wextra','-Wpedantic','-Werror','-I'+str(root/'include'),'-I'+str(root/'third_party/minjni')]
sources=re.findall(r'^\s+(src/\S+\.cpp)$',(root/'CMakeLists.txt').read_text(),re.M)
assert sources and len(set(sources))==len(sources)
def compile_one(src):
    obj=build/(Path(src).stem+'.o')
    subprocess.run([str(compiler),*flags,'-c',str(root/src),'-o',str(obj)],check=True)
    return obj
with ThreadPoolExecutor(max_workers=4) as pool:
    objects=list(pool.map(compile_one,sources))
so=build/'libchunkbase_ui.so'
subprocess.run([str(compiler),'--target=aarch64-linux-android28','-shared','-fuse-ld=lld',
                '-nostdlib','-nodefaultlibs','-Wl,-s,--build-id=sha1,-z,max-page-size=16384,--no-undefined',
                '-Wl,-soname,libchunkbase_ui.so',*map(str,objects),str(preloader),'-llog','-o',str(so)],check=True)
package=build/'package'/'chunkbase_ui'
if package.exists():shutil.rmtree(package)
package.mkdir(parents=True)
for src,dst in [('manifest.json','manifest.json'),('config/config.json','config/config.json'),
                ('config/config.schema.json','config/config.schema.json'),('LICENSE.txt','LICENSE.txt'),
                ('compatibility/target.json','resources/compatibility.json'),('resources/chunkbase_button.png','resources/chunkbase_button.png'),
                ('resources/adblock/hosts.txt','resources/adblock/hosts.txt'),('resources/adblock/url_tokens.txt','resources/adblock/url_tokens.txt'),
                *[(str(p.relative_to(root)),str(p.relative_to(root))) for p in sorted((root/'resources/buttons').glob('*')) if p.is_file()]]:
    path=package/dst
    path.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/src,path)
shutil.copyfile(so,package/so.name)
shutil.copyfile(root/'manifest.json',build/'manifest.json')
subprocess.run([sys.executable,str(root/'scripts/repack-deterministic.py'),'--root',str(package),'--output',str(build/'ChunkBaseUI_1.5.8.levipack')],check=True)
print(f'Built {len(objects)} translation units and packaged {so.name}')
