# Build on the target OS with: python -m PyInstaller --noconfirm Murphy.spec
import sys
from PyInstaller.utils.hooks import copy_metadata

data = [('sprites', 'sprites'), ('LICENSE', '.'), ('THIRD_PARTY_NOTICES.md', '.')]
for dependency in ('PySide6', 'PySide6_Essentials', 'shiboken6'):
    data += copy_metadata(dependency)

a = Analysis(['main.py'], pathex=[], binaries=[], datas=data,
             hiddenimports=[], hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='Murphy',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='Murphy')
if sys.platform == 'darwin':
    app = BUNDLE(coll, name='Murphy.app', icon=None,
                 bundle_identifier='local.murphy.desktop-pet',
                 info_plist={'LSUIElement': True, 'NSHighResolutionCapable': True})
