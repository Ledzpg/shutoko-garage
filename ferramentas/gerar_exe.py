"""Gera dist/Shutoko Garage.exe: um arquivo só, sem instalação.

Uso:  python ferramentas/gerar_exe.py        (precisa de: pip install pyinstaller customtkinter pillow reportlab fonttools)

O bin/uesave.exe não fica no repositório; baixe a versão 0.6.2 em https://github.com/trumank/uesave/releases/tag/v0.6.2
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
from ui.app import VERSION  # noqa: E402

DATA = [("app.ico", "."), ("bin/uesave.exe", "bin"), ("LICENSE", "licencas"), ("licencas/*.txt", "licencas"), ("utils/*.json", "utils"),
        ("img/logos.webp", "img"), ("img/brands.webp", "img"), ("img/vinyls.webp", "img"), ("img/planes/*", "img/planes"), ("img/cars/*", "img/cars"), ("img/views/*", "img/views"), ("img/auras/*.webp", "img/auras"), ("img/makers/*", "img/makers"), ("img/wheels/*.webp", "img/wheels"), ("img/paint/*", "img/paint")]
# pacotes que podem estar instalados na máquina e que o programa não usa
SKIP = ["numpy", "scipy", "pandas", "matplotlib", "torch", "IPython", "pytest", "setuptools", "PyQt5", "PyQt6", "PySide6", "unittest", "pydoc_data", "test"]

if not os.path.exists("bin/uesave.exe"):
    sys.exit("Falta bin/uesave.exe (veja o começo deste arquivo).")
os.makedirs("build", exist_ok=True)
numbers = ", ".join((VERSION.split(".") + ["0"] * 4)[:4])
with open("build/versao.txt", "w", encoding="utf-8") as f:
    f.write(f"""VSVersionInfo(ffi=FixedFileInfo(filevers=({numbers}), prodvers=({numbers})), kids=[
StringFileInfo([StringTable('040904B0', [StringStruct('FileDescription', 'Shutoko Garage'), StringStruct('ProductName', 'Shutoko Garage'),
StringStruct('FileVersion', '{VERSION}'), StringStruct('ProductVersion', '{VERSION}'), StringStruct('OriginalFilename', 'Shutoko Garage.exe'),
StringStruct('Comments', 'Unofficial garage and tuning tool for Tokyo Xtreme Racer (2025)')])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])""")
command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed", "--noupx", "--name", "Shutoko Garage",
           "--icon", os.path.join(ROOT, "app.ico"), "--version-file", os.path.join(ROOT, "build", "versao.txt"), "--specpath", "build",
           "--workpath", "build/obra", "--distpath", "dist", "--collect-data", "customtkinter", "--hidden-import", "utils.lang.pt_BR"]
for source, target in DATA:
    command += ["--add-data", os.path.join(ROOT, source) + os.pathsep + target]
for name in SKIP:
    command += ["--exclude-module", name]
subprocess.run(command + ["gui.py"], check=True)
exe = os.path.join("dist", "Shutoko Garage.exe")
print(f"{exe}: {os.path.getsize(exe) / 1e6:.1f} MB")
