"""Executa os testes em uma cópia temporária, sem ler a configuração local."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, subprocess, sys

if __name__ == '__main__':
    base = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as pasta:
        tmp = Path(pasta)
        (tmp/'src/extensao').mkdir(parents=True)
        shutil.copy(base/'config.example.json', tmp)
        shutil.copy(base/'src/extensao/gestor.mjs', tmp/'src/extensao')
        for arq in [*base.glob('src/*.py'), *base.glob('tests/*.py')]:
            shutil.copy(arq, tmp/'src')
        for teste in ('qa_status.py','testes.py','validar_painel.py','test_demo.py'):
            subprocess.run([sys.executable,'-X','utf8',teste],cwd=tmp/'src',check=True)
