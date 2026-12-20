#!/usr/bin/env python3
"""Offline checks for the complete keybind / lifecycle source and Android ELF."""
import json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
def test(cond,message):
    if not cond:raise AssertionError(message)
def check(so):
    m=json.loads((root/'manifest.json').read_text());cfg=json.loads((root/'config/config.json').read_text());compat=json.loads((root/'compatibility/target.json').read_text())
    menu=(root/'src/ModMenuBridgeHooks.cpp').read_text();state=(root/'include/RuntimeState.hpp').read_text();settings=(root/'src/SettingsStorage.cpp').read_text();main=(root/'src/main.cpp').read_text()
    test(m['minecraft_versions']==['1.26.7*'],'Minecraft selector mismatch')
    test(m['version']=='1.5.8' and cfg['toggle_keybind']=='138' and cfg['website_toggle_keybind']=='139','Version/key default mismatch')
    test(compat['minecraft']['version_label']=='1.26.71.1' and compat['levilauncher']['version_label']=='1.7.8','Wrong target metadata')
    test('"type\\":5' in menu or '"type\":5' in menu,'Native keybind Mod Menu type missing')
    for token in ['toggle_keybind','hookNativeKeyEvent','kKeyEventSignature','kKeyEventMask','__atomic_exchange_n','keyEventHook','originalKeyEvent','toggleSeedMapOnUiThread','toggleWebsiteOnUiThread','website_toggle_keybind','pendingWebsiteKeyToggle','GlossHookDelete(gState.keyEventHook)']:
        test(token in menu,'Missing key input lifecycle: '+token)
    for token in ['toggleKeyCode','pendingKeyToggle','toggleKeyHeld','websiteToggleKeyCode','websiteToggleKeyHeld','pendingWebsiteKeyToggle']:
        test(token in state,'Missing state: '+token)
    for token in ['setToggleKeyCode','parseJsonString(data, "toggle_keybind"','builder.appendInt(gState.toggleKeyCode)','setWebsiteToggleKeyCode','parseJsonString(data, "website_toggle_keybind"','builder.appendInt(gState.websiteToggleKeyCode)']:
        test(token in settings,'Missing persistent setting: '+token)
    test('gState.pendingKeyToggle = 0' in main,'Missing unload/disable key state clear')
    test('kHardcodedUrl' in (root/'include/RuntimeState.hpp').read_text() and 'https://mcseedmap.net/Bedrock' in state,'MCSeedMap Bedrock URL missing')
    test('button_url' in menu and 'open_hide_website' in menu,'Original website controls missing')
    test('kButtonCountTargetSignature' in menu and 'kRevisionTargetSignature' in menu,'Native overlay hooks missing')
    test('if (!signatureMatched)' in menu and 'return false;' in menu,'Hook signature failure not enforced')
    for token in ['hookGetExternalModCount','hookGetExternalModInfo','kModuleCountTargetSignature','kModuleInfoSignature','gState.originalModuleCount','gState.originalModuleInfo','GlossHookDelete(gState.moduleCountHook)','GlossHookDelete(gState.moduleInfoHook)','indexed::isExtra','embedded_icons::active','embedded_icons::normal']:
        test(token in menu,'Missing indexed floating-button integration: '+token)
    floating=(root/'src/FloatingButtonController.cpp').read_text()
    for token in ['handleExternalModuleToggle','externalButtonOverlayMap','isRuntimeEnabled','requestVisibility(env, managerClass, manager, true)','requestVisibility(env, cls, manager, false)','pollFrames','jni::isMainThread']:
        test(token in floating,'Missing safe overlay recovery: '+token)
    binary=so.read_bytes()
    for icon in ['chest_minecart_bfr.png','chest_minecart_aft.png']:
        test((root/'resources/buttons'/icon).read_bytes() in binary,'Original embedded icon missing: '+icon)
    dyn=subprocess.check_output(['readelf','-W','-d',str(so)],text=True)
    sym=subprocess.check_output(['readelf','-W','--dyn-syms',str(so)],text=True)
    test('libpreloader.so' in dyn and 'PLGetModRegistration' in sym,'Native registration or preloader link missing')
    test('AArch64' in subprocess.check_output(['readelf','-h',str(so)],text=True),'Wrong binary architecture')
    # Android's loader rejects GCC outline atomic helpers that are not exported by Bionic.
    # In particular __aarch64_swp4_acq_rel / __aarch64_swp1_acq_rel caused v1.5.3 to fail to load.
    undefined = set()
    for line in sym.splitlines():
        parts=line.split()
        if len(parts)>=8 and parts[6]=='UND':
            undefined.add(parts[7].split('@')[0])
    atomics=sorted(x for x in undefined if x.startswith('__aarch64_'))
    test(not atomics, 'Unsupported ARM64 runtime atomic imports: '+repr(atomics))
    test('-mno-outline-atomics' in (root/'CMakeLists.txt').read_text(),'Atomic inline compilation flag missing')
    test(undefined <= {'__android_log_print','GlossInit','GlossOpen','GlossSymbol','GlossSymbolEx','GlossHook','GlossHookDelete','GlossClose'},
         'Unexpected unresolved ELF symbols: '+repr(sorted(undefined)))
    print('PASS: source configuration, native keybind lifecycle, old UI regression guards, ELF registration, no ARM64 helper imports')
if __name__=='__main__':
    assert len(sys.argv)==2,'usage: static-qa.py /path/to/libchunkbase_ui.so'
    check(pathlib.Path(sys.argv[1]))
