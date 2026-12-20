"""Usa exclusivamente uma base de demonstração temporária."""
from pathlib import Path
if (Path(__file__).resolve().parents[1]/'config.json').exists():
    raise RuntimeError('Execute python tests/verificar.py para isolar a configuração')
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from contextlib import chdir
import time
import painel as p
from qa_status import pedido,compra,sim
from gestor import *
import tkinter as tk
from tkinter import ttk
with TemporaryDirectory() as td,chdir(td),patch.object(p,'ROOT',Path(td)):
    w=new()
    for i,dec in enumerate(['Aberto','Comprado','Cancelado','Aberto'],5):
        row(w.worksheets[0],i,pedido(str(i)))
        w.worksheets[0].cell(i,14).value=dec
    row(w.worksheets[3],5,compra(6,'5'))
    row(w.worksheets[3],6,compra(10,'8','2'))
    atualizar(w,'manual',sim)
    save(w,FILE,None)
    inicio=time.perf_counter()
    def conferir(root):
        root.withdraw()
        root.update()
        print('Inicialização do painel até primeira atualização (ms)',round((time.perf_counter()-inicio)*1000,1))
        def filhos(w):
            for c in w.winfo_children():
                yield c
                yield from filhos(c)
        combo=next(c for c in filhos(root) if isinstance(c,ttk.Combobox))
        tree=next(c for c in filhos(root) if isinstance(c,ttk.Treeview))
        def aba(i):
            combo.current(i)
            combo.event_generate('<<ComboboxSelected>>')
            root.update()
            return [tree.item(k,'values') for k in tree.get_children()]
        for i in range(11):aba(i)
        assert len(aba(0))==1 and aba(0)[0][17]=='4'
        assert len(aba(9))==2 and len(aba(10))==1
        assert len(aba(3))==3
        assert all(r[0]=='5' for i in [1,2,4,8] for r in aba(i))
        aba(0)
        tree.selection_set('5')
        next(c for c in filhos(root) if isinstance(c,ttk.Button) and c.cget('text')=='Registrar compra').invoke()
        root.update()
        win=next(c for c in root.winfo_children() if isinstance(c,tk.Toplevel))
        assert '5' in [v.get() for v in win.winfo_children() if isinstance(v,ttk.Entry)]
        win.destroy()
        root.destroy()
        print('OK 11 telas, filtro de ativos, saldo 4, vínculo, arquivo e confirmação')
    with patch.object(tk.Tk,'mainloop',conferir),patch.object(tk.Tk,'state',lambda *a:None),patch.object(p.messagebox,'showerror',side_effect=AssertionError):
        p.main()

