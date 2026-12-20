from gestor import *
from tkinter import ttk,messagebox
import tkinter as tk
import subprocess,uuid
from decimal import Decimal
from urllib.parse import urlsplit,unquote
from configuracao import cfg,BASE,ROTULO
import re

def link_produto(sh,i):
    if sh.title not in (names[1],names[2]) or not i:return None
    host=sites.get(sh.cell(i,4 if sh.title==names[1] else 2).value)
    link=sh.cell(i,13).hyperlink
    if not host or not link or not link.target:return None
    url=link.target
    try:u=urlsplit(url)
    except ValueError:return None
    if u.scheme!='https' or u.netloc not in (host,'www.'+host) or u.query or u.fragment:return None
    path=unquote(u.path).lower()
    if not path.strip('/') or '\\' in url or any(ord(c)<32 for c in url):return None
    if re.search('carrinho|checkout|pagamento|finalizar|boleto|pedido|comprar|adicionar|/busca|/cart/',path):return None
    return url

def abrir_produto(url):
    if cfg['demo'] or not url:return
    chrome=Path(os.environ['LOCALAPPDATA'])/'Google/Chrome/Application/chrome.exe'
    try:
        subprocess.Popen([str(chrome),'--profile-directory='+cfg['perfil'],'--new-tab',url],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except OSError as e:messagebox.showerror('Abrir produto',str(e))

def abrir():
    old=FILE.read_bytes()
    w=load_workbook(BytesIO(old))
    preparar(w)
    return old,w
def registrar(index,i,values,original):
    old,w=abrir()
    if old!=original:raise ValueError('A planilha mudou. Atualize a tela antes de editar.')
    if Path('em_execucao').exists():raise ValueError('Aguarde o fim da pesquisa.')
    s=w.worksheets[index]
    if index not in (0,3):raise ValueError()
    if index==3 and i:
        conciliar(w,agora())
        if i>s.max_row:raise ValueError('Atualize o histórico antes de editar.')
    if not i:i=max([4]+[k for k,_ in records(s)])+1
    vals=[c.value for c in s[i]]
    anterior=vals.copy()
    if index==0 and str(vals[13]).upper() in ('COMPRADO','CANCELADO'):raise ValueError('Pedido encerrado. Consulte o arquivo.')
    if index==3 and vals[0] and not str(vals[0]).startswith('REG-') and any(str(vals[j] or '')!=str(v).strip() for j,v in values.items() if j in (5,12)):
        raise ValueError('Não altere a quantidade ou o vínculo de uma compra confirmada.')
    for j,v in values.items():
        if v.startswith('='):raise ValueError('Use apenas texto ou números.')
        vals[j]=v.strip() or None
    qty=7 if index==0 else 5
    if not str(vals[qty]).isdigit() or int(vals[qty])<1:raise ValueError('Quantidade inteira positiva obrigatória.')
    vals[qty]=int(vals[qty])
    if index==0:
        if validar(vals):raise ValueError(validar(vals))
        vals[0]=vals[0] or 'P-'+uuid.uuid4().hex[:12].upper()
        vals[1]=vals[1] or agora()
        vals[10]=vals[10] or 'PENDENTE'
    else:
        if not vals[12] and not anterior[0]:raise ValueError('Informe o ID do pedido para vincular a compra.')
        if anterior[0] and str(anterior[0]).startswith('REG-') and (vals[5]!=anterior[5] or vals[12]!=anterior[12]):
            raise ValueError('Preserve o saldo e o ID do registro de fechamento.')
        if not all(vals[j] for j in (1,6,7,8,9,10,11)):raise ValueError('Informe produto, distribuidora, data, valor, número, responsável e recebimento.')
        vals[0]=vals[0] or 'C-'+uuid.uuid4().hex[:12].upper()
        vals[7]=datetime.strptime(str(vals[7]),'%d/%m/%Y')
        vals[8]=Decimal(str(vals[8]).replace(',','.'))
        if not vals[8].is_finite() or vals[8]<=0:raise ValueError('Valor inválido.')
    row(s,i,vals)
    conciliar(w,agora(),('Demonstração' if cfg['demo'] else 'Painel local') if index==0 else vals[10])
    semanal(w,agora())
    save(w,FILE,old)

def main():
    os.chdir(ROOT)
    root=tk.Tk()
    root.title(ROTULO+' | Automated Purchase Manager')
    root.geometry('1140x650')
    root.minsize(980,470)
    root.configure(bg='#eff4f8')
    style=ttk.Style()
    style.theme_use('clam')
    style.configure('Treeview',rowheight=35,font=('Segoe UI',10),foreground='#173650')
    style.configure('Treeview.Heading',background='#087480',foreground='white',font=('Segoe UI',10,'bold'),padding=8)
    style.configure('TButton',padding=8,font=('Segoe UI',10))
    head=tk.Frame(root,bg='#102d49')
    head.pack(fill='x')
    tk.Label(head,text=ROTULO+'     /     COMPRAS',fg='#68e0cd',bg='#102d49',font=('Segoe UI',11,'bold')).pack(anchor='w',padx=22,pady=(14,0))
    tk.Label(head,text='Gestor de pedidos',fg='white',bg='#102d49',font=('Segoe UI',21,'bold')).pack(anchor='w',padx=20,pady=(0,14))
    bar=tk.Frame(root,bg='#eff4f8')
    bar.pack(fill='x',padx=18,pady=15)
    combo=ttk.Combobox(bar,values=["Pedidos ativos"]+names[1:]+["Produtos encontrados","Encerrados","Confirmar compra"],state='readonly',width=30,font=('Segoe UI',11))
    combo.current(0)
    combo.pack(side='left',padx=4)
    tip=tk.StringVar()
    info=tk.Frame(root,bg='#eff4f8')
    info.pack(fill='x',padx=20,pady=(0,10))
    tk.Label(info,textvariable=tip,bg='#eff4f8',fg='#184661',font=('Segoe UI',10)).pack(side='left',padx=4)
    box=ttk.Frame(root)
    box.pack(fill='both',expand=True,padx=20,pady=(0,18))
    tree=ttk.Treeview(box,show='headings',selectmode='browse')
    x=ttk.Scrollbar(box,orient='horizontal',command=tree.xview)
    y=ttk.Scrollbar(box,command=tree.yview)
    tree.configure(xscrollcommand=x.set,yscrollcommand=y.set)
    x.pack(side='bottom',fill='x')
    y.pack(side='right',fill='y')
    tree.pack(fill='both',expand=True)
    state={}
    def selecionado():
        sel=tree.selection()
        if not sel or state.get('index')!=combo.current():return None
        return link_produto(state['sheet'],int(sel[0]))
    botao=ttk.Button(info,text='Abrir produto',command=lambda:abrir_produto(selecionado()))
    def habilitar(*args):
        botao.configure(state='normal' if selecionado() else 'disabled')
    tree.bind('<<TreeviewSelect>>',habilitar)
    def refresh(*args):
        try:
            if state.get('old')==FILE.read_bytes() and state.get('dia')==agora().date():
                old,w=state['old'],state['book']
            else:
                old,w=abrir()
                conciliar(w,agora())
                semanal(w,agora())
                state.update(book=w,dia=agora().date())
        except Exception as e:
            state.clear()
            tree.delete(*tree.get_children())
            return messagebox.showerror('Leitura',str(e))
        idx=combo.current()
        achados=idx==len(names)
        sh=w.worksheets[2 if achados else 0 if idx in (9,10) else idx]
        produtos={p[0]:p[2] for _,p in records(w.worksheets[0]) if p[13] not in ('Comprado','Cancelado')}
        state.update(old=old,sheet=sh,index=idx)
        tree.delete(*tree.get_children())
        cols=list(range(1,sh.max_column+1))
        tree['displaycolumns']='#all'
        tree['columns']=cols+(['pedido'] if achados else [])
        if achados:
            tree.heading('pedido',text='Produto solicitado')
            tree.column('pedido',width=195,stretch=False)
            tree['displaycolumns']=['pedido',4,2,3,16,5,22,14,8,6,7,10,19,1,17,18,11,12,13,9,15,20,21]
            tree.tag_configure('alternativa',background='#fff0c2')
            tree.tag_configure('exato',background='#d2efde')
        for j in cols:
            label=sh.cell(4,j).value
            tree.heading(j,text=label)
            tree.column(j,width=max(140,9*len(label)+30,300 if label.startswith(('Produto','Status','Motivo')) else 0),stretch=False)
        if idx in (0,9,10):
            tree['displaycolumns']=[1,3,18,11,17,8,4,5,6,7,9,10,12,13,14,15,16,2,19,20]
            tree.heading(8,text='Total solicitado')
        for k,vals in records(sh):
            if idx in (0,9,10):
                encerrado=vals[10] in ('COMPRADO','CANCELADO')
                aba=9 if encerrado else 10 if vals[17]==0 else 0
                if idx!=aba:continue
            if achados and (vals[3] not in ('EXATO','PROVÁVEL','OUTRA MARCA') or vals[0] not in produtos):continue
            if idx in (1,2) or achados:
                u,q,total,fr=(7,8,9,20) if idx==1 else (4,5,6,8)
                if vals[total]:vals[total]=f'{vals[u]*vals[q]+(vals[fr] or 0):.2f}'
            if achados:
                vals.append(produtos[vals[0]])
                for j in (4,6,8,19,21):
                    if vals[j] is not None:vals[j]=('R$ %.2f'%float(vals[j])).replace('.',',')
            tree.tag_configure('par',background='#e6f2f6')
            tree.insert('','end',iid=str(k),values=['' if v is None else str(v) for v in vals],tags=('alternativa',) if achados and vals[3]=='OUTRA MARCA' else ('exato',) if achados and vals[3]=='EXATO' else ('par',) if k%2==0 else ())
        tip.set(str(len(tree.get_children()))+' registros    •    '+('Use Novo para cadastrar ou selecione uma linha para editar.' if idx in (0,3) else 'Clique duas vezes na linha para ver os detalhes e o endereço do produto.'))
        if achados:tip.set(f'{len(tree.get_children())} opções • Amarelo indica outra marca. Confira as especificações e os preços com dois cliques.')
        botao.pack_forget()
        if idx==0:tip.set('Selecione um pedido para registrar a quantidade comprada. Restantes mostra o saldo em aberto.')
        if idx==10:tip.set('Saldo zero. Edite o pedido e confirme Comprado se a aquisição foi concluída.')
        if idx==9:tip.set('Arquivo de solicitações encerradas. Consulte o histórico para os detalhes das compras.')
        if idx in (1,2) or achados:
            if cfg['demo']:
                tip.set('Simulação local • produtos e preços fictícios • links desativados.')
                return
            botao.pack(side='right',before=info.winfo_children()[0])
            habilitar()
            tip.set(f'{len(tree.get_children())} registros • Selecione uma oferta para abrir no Chrome. Dois cliques mostram os detalhes.')
    def mostrar():
        combo.current(len(names))
        refresh()
    def vincular():
        if combo.current()!=0 or not tree.selection():
            return messagebox.showinfo('Registro','Selecione um pedido ativo primeiro.')
        i=int(tree.selection()[0])
        pedido=[c.value for c in state['sheet'][i]]
        if not pedido[0]:return messagebox.showinfo('Pedido','Salve o pedido antes de registrar uma compra.')
        combo.current(3)
        refresh()
        form(False,pedido)
    def form(edit,pedido=None):
        if not state or state['index']!=combo.current():return
        idx=state['index']
        sh=state['sheet']
        sel=tree.selection()
        if edit and not sel:return messagebox.showinfo('Seleção','Selecione uma linha.')
        i=int(sel[0]) if edit else None
        if idx==10 and edit:idx=0
        if idx not in (0,3):
            if not i:return messagebox.showinfo('Cadastro','Selecione Pedidos solicitados ou Histórico de compras.')
            win=tk.Toplevel(root)
            win.title(sh.title)
            url=link_produto(sh,i)
            if url:
                ttk.Button(win,text='Abrir produto',command=lambda:abrir_produto(url)).pack(anchor='w',padx=12,pady=8)
            t=tk.Text(win,width=78,height=29,font=('Segoe UI',11),wrap='word',padx=15,pady=15)
            t.pack(fill='both',expand=True)
            for j,v in enumerate(tree.item(sel[0],'values'),1):
                if j>sh.max_column:
                    t.insert('end','Produto solicitado   •   '+v+'\n')
                    continue
                cell=sh.cell(i,j)
                if v:t.insert('end',str(sh.cell(4,j).value)+'   •   '+(cell.hyperlink.target if cell.hyperlink else v)+'\n')
            t.configure(state='disabled')
            return
        win=tk.Toplevel(root)
        win.title(sh.title)
        win.grab_set()
        fields={}
        choices={9:['Normal','Alta','Urgente'],13:['Aberto','Repetição autorizada','Comprado','Cancelado']} if idx==0 else {6:list(sites),11:['Aguardando','Parcial','Recebido','Cancelado']}
        for n,j in enumerate([2,3,4,5,6,7,8,9,11,12,13] if idx==0 else range(1,14)):
            label=sh.cell(4,j+1).value
            if idx==0 and j in (3,4,5,6):label+=' (opcional)'
            if idx==0 and j==11:label='Observações / categoria'
            if idx==3 and j==7:label+=' (dd/mm/aaaa)'
            if pedido and j==5:label='Comprada (saldo '+str(pedido[17])+')'
            ttk.Label(win,text=label).grid(row=n,column=0,sticky='w',padx=10,pady=4)
            if idx==0 and j==11:f=ttk.Combobox(win,values=cfg['categorias'],width=42)
            else:f=ttk.Combobox(win,state='readonly',values=choices[j],width=42) if j in choices else ttk.Entry(win,width=45)
            val=sh.cell(i,j+1).value if i else None
            if pedido:
                val={1:pedido[2],2:pedido[3],3:pedido[4],4:pedido[5],12:pedido[0],13:pedido[6]}.get(j)

            if j in choices:f.set(val or ('' if idx==3 and j==6 else choices[j][0]))
            else:f.insert(0,val.strftime('%d/%m/%Y') if isinstance(val,datetime) else str(val or ''))
            f.grid(row=n,column=1,padx=10,pady=4)
            fields[j]=f
        def commit():
            try:
                if idx==0 and fields[13].get() in ('Comprado','Cancelado') and not messagebox.askyesno('Encerrar solicitação','Confirma a decisão '+fields[13].get()+'? O registro sairá dos ativos. Comprado confirma a aquisição integral.',parent=win):return
                if idx==3 and not messagebox.askyesno('Registro interno','Você tem autorização para registrar esta compra já realizada?',parent=win):return
                registrar(idx,i,{j:f.get() for j,f in fields.items()},state['old'])
            except Exception as e:return messagebox.showerror('Verifique o cadastro',str(e),parent=win)
            win.destroy()
            refresh()
            tip.set('Salvo. Execute Pesquisar para atualizar as sugestões e pendências.')
        ttk.Button(win,text='Salvar registro',command=commit).grid(row=n+1,column=1,pady=10)
    def stop():
        if Path('em_execucao').exists():
            Path('parar').touch()
            tip.set('Parada solicitada. Aguarde o fim da consulta em andamento.')
        else:tip.set('Nenhuma pesquisa em andamento.')
    def run():
        proc=subprocess.Popen([sys.executable,str(BASE/'src/gestor.py')],creationflags=subprocess.CREATE_NO_WINDOW)
        go.configure(state='disabled')
        tip.set('Simulando a pesquisa local…' if cfg['demo'] else 'Pesquisando no Chrome. Aguarde a conclusão antes de editar.')
        def poll():
            if proc.poll() is None:return root.after(900,poll)
            refresh()
            go.configure(state='normal')
            if proc.returncode==3:tip.set('Pesquisa interrompida sem gravação.')
            elif not proc.returncode:mostrar()
            else:tip.set('Falha ou execução em andamento. Consulte execucoes.log.')
        poll()
    combo.bind('<<ComboboxSelected>>',refresh)
    tree.bind('<Double-1>',lambda e:form(True))
    for title,fn in [('Novo',lambda:form(False)),('Editar ou ver',lambda:form(True)),('Registrar compra',vincular),('Encontrados',mostrar),('Atualizar',refresh),('Parar',stop),('Pesquisar',run)]:
        go=ttk.Button(bar,text=title,command=fn)
        go.pack(side='left',padx=4)
    refresh()
    if '--teste' in sys.argv:
        for idx in range(11):combo.current(idx);refresh();root.update()
        combo.current(0);refresh()
        root.update()
        root.after(1300,root.destroy)
    if '--encontrados' in sys.argv:mostrar()
    if '--teste' not in sys.argv:
        root.state('zoomed')
        root.lift()
        root.attributes('-topmost',True)
        root.after(1100,lambda:root.attributes('-topmost',False))
        root.after(200,root.focus_force)
    root.mainloop()
if __name__=='__main__':
    from preparar import iniciar
    iniciar()
    main()



