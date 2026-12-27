"""Local, project-contained runtime setup for PHOEBE 2.5.4 on Windows.

The wheel in this job was built with MinGW because PHOEBE has no Windows wheel.
Its two C++ extensions need libgcc_s_seh-1.dll, libstdc++-6.dll and python312.dll.
PHOEBE also assumes an old-style virtualenv unless sys.real_prefix exists.
Nothing here writes outside teams/deepseek3/.
"""
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parent
MINGW_BIN = Path(r"C:\msys64\ucrt64\bin")
PY_DIR = ROOT / ".python" / "cpython-3.12.13-windows-x86_64-none"
for directory in (MINGW_BIN, PY_DIR):
    if directory.exists():
        os.add_dll_directory(str(directory))
# PHOEBE's passbands.py checks this old attribute to choose sys.prefix.
sys.real_prefix = sys.prefix
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))
# Speed up imports after passbands are installed. Set TRUE before downloading.
os.environ.setdefault("PHOEBE_ENABLE_ONLINE_PASSBANDS", "FALSE")
