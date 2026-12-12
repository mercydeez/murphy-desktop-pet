from pathlib import Path
from PyInstaller.utils.hooks import copy_metadata

root = Path(SPECPATH).parent
data = [(str(root / 'LICENSE'), '.'), (str(root / 'THIRD_PARTY_NOTICES.md'), '.')]
for dependency in ('PySide6', 'PySide6_Essentials', 'shiboken6'):
    data += copy_metadata(dependency)

a = Analysis([str(root / 'packaging' / 'macos_entry.py')], pathex=[str(root)],
             binaries=[], datas=data, hiddenimports=[], hookspath=[],
             hooksconfig={}, runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='CatPet',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, target_arch='universal2')
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='CatPet')
app = BUNDLE(coll, name='Cat Pet.app', icon=None,
             bundle_identifier='local.desktop-pet.cat',
             info_plist={'LSUIElement': True, 'NSHighResolutionCapable': True,
                         'LSMinimumSystemVersion': '12.0'})
