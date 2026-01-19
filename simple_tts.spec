# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Simple-TTS Desktop Application
This bundles the Streamlit app into a standalone Windows executable
"""

import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

block_cipher = None

# Collect all data files from packages
streamlit_datas = collect_data_files('streamlit', include_py_files=True)
altair_datas = collect_data_files('altair')
dashscope_datas = collect_data_files('dashscope', include_py_files=True)

# Collect package metadata (required for importlib.metadata)
streamlit_metadata = copy_metadata('streamlit')
altair_metadata = copy_metadata('altair')
click_metadata = copy_metadata('click')
tornado_metadata = copy_metadata('tornado')

# Collect all submodules
streamlit_hiddenimports = collect_submodules('streamlit')
openai_hiddenimports = collect_submodules('openai')

# Define all data files to include
datas = [
    ('web', 'web'),
    ('demo', 'demo'),
] + streamlit_datas + altair_datas + dashscope_datas + streamlit_metadata + altair_metadata + click_metadata + tornado_metadata

# Define all hidden imports (packages not automatically detected)
hiddenimports = [
    'streamlit',
    'streamlit.web.cli',
    'streamlit.runtime.scriptrunner.magic_funcs',
    'openai',
    'openai.types',
    'openai.types.chat',
    'dashscope',
    'http.client',
    'pydub',
    'pydub.utils',
    'docx',
    'python-docx',
    'lxml',
    'lxml.etree',
    'PIL',
    'PIL.Image',
    'dotenv',
    'numpy',
    'pandas',
    'altair',
    'click',
    'tornado',
    'pyarrow',
    'validators',
    'watchdog',
    'packaging',
    'typing_extensions',
] + streamlit_hiddenimports + openai_hiddenimports

a = Analysis(
    ['streamlit_launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'PyQt5',
        'PyQt6',
        'tkinter',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SimpleTTS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Set to True to see debug output, False for production
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add 'icon.ico' here if you have an icon
)
