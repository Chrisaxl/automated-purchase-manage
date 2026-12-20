from pathlib import Path
import os,sys,datetime,traceback,ctypes
base=Path(__file__).resolve().parent
os.chdir(base.parent)
def erro(exc,valor,tb):
    msg=''.join(traceback.format_exception(exc,valor,tb))
    try:
        with open('inicializacao.log','a',encoding='utf8') as f:
            print(datetime.datetime.now(),msg,file=f)
    except OSError:pass
    ctypes.windll.user32.MessageBoxW(0,f'Falha ao abrir o gestor.\n{valor}\n\nConsulte inicializacao.log na pasta do sistema.', 'Automated Purchase Manager',0x40010)
sys.excepthook=erro
from preparar import iniciar
iniciar()
import painel
painel.main()


