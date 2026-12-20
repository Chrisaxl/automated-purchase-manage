from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment,Protection
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from pesquisa import sites
from pathlib import Path
from datetime import datetime
import os,shutil
from configuracao import cfg,PREF,ROTULO
FILE=Path(cfg['excel'])
headers={
'Pedidos solicitados':'ID pedido|Solicitação|Produto|Marca|Modelo|Cód. fabricante|EAN ou GTIN|Qtd.|Solicitante|Prioridade|Status|Observações|Busca curta|Decisão|Última análise|Alerta',
'Sugestões de compra':'ID pedido|Produto solicitado|Produto encontrado|Distribuidora|Marca|Modelo solicitado|Cód. loja|Preço unitário|Qtd.|Total estimado|Disponibilidade|Compatibilidade|Link direto|Pagamento|Parcelamento|R$ por parcela|Condição comercial|Pesquisa|Observações|Economia potencial|Frete',
'Comparativo de distribuidoras':'ID pedido|Distribuidora|Produto encontrado|Compatibilidade|Preço unitário|Qtd.|Total estimado|Disponibilidade|Frete|Mínimo (un.)|Condição comercial|Parcelamento|Link direto|Embalagem|Cód. loja|Marca|Pesquisa|Resultado|Observações|R$ por parcela|Pagamento|Preço anunciado',
'Histórico de compras':'ID compra|Produto|Marca|Modelo|Cód. fabricante|Qtd.|Distribuidora|Data da compra|Valor pago|Nº pedido|Responsável|Recebimento|ID pedido|GTIN',
'Pedidos pendentes':'ID pedido|Produto|Código|Qtd.|Motivo|Distribuidoras com resposta|Última pesquisa|Rever em|Status|Observações',
'Distribuidoras':'Distribuidora|Catálogo oficial|Pagamento desejado|Consulta',
'Registro de execuções':'Data|Hora|Produto|Distribuidora|Resultado|Preço unitário|Status|Erros e alertas|Segundos|ID pedido|Busca',
'Relatório semanal':'Semana iniciada|Analisados|Encontrados|Indisponíveis|Duplicidades|Pendentes|Sugestões|Economia potencial|Total estimado|Atualizado|Recomendação',
}
names=list(headers)
legado=headers.copy()
headers[names[0]]+='|Adquiridas|Restantes|Alteração detectada|Responsável pela alteração|Decisão registrada|Controle'
headers[names[7]]+='|Comprados na semana|Parciais ativos|Cancelados na semana|A confirmar|Ativos'
def atualizar_sites(w):
    from openpyxl.workbook.defined_name import DefinedName
    s=w[names[5]]
    if s.max_row>4:s.delete_rows(5,s.max_row-4)
    for i,(site,host) in enumerate(sites.items(),5):
        row(s,i,[site,'https://'+host+'/',f"{PREF['pagamento']} {PREF['parcelas']}x",'Simulação' if cfg['demo'] else 'Somente leitura'])
    w.defined_names['Fornecedores']=DefinedName('Fornecedores',attr_text=f"'{s.title}'!$A$5:$A${4+len(sites)}")

def preparar(w):
    if w.sheetnames!=names:raise ValueError('Abas inesperadas')
    from copy import copy
    for s in w:
        atual=[c.value for c in s[4]]
        esperado=headers[s.title].split('|')
        if atual==legado[s.title].split('|'):
            for j,h in enumerate(esperado[len(atual):],len(atual)+1):
                c=s.cell(4,j,h)
                c._style=copy(s.cell(4,1)._style)
                s.column_dimensions[col(j)].width=max(20,len(h)+7)
        elif atual!=esperado:raise ValueError('Confira as colunas de '+s.title)
    w.worksheets[0].column_dimensions['U'].hidden=True
    w.worksheets[0].column_dimensions['V'].hidden=True
    w.worksheets[7]['A3']='Posição dos ativos e encerramentos detectados na semana. A confirmar indica saldo zero sem decisão.'
    w.worksheets[0]['A3']='H é o total original. R é o saldo. Use N para encerrar e o histórico para registrar parcelas da compra.'
    w.worksheets[1]['A3']='Confira marca e saldo. Linhas de consulta ficam fora do total semanal.'
    atualizar_sites(w)
    return w
notes=['Preencha C a J a partir da linha 5. Use L para notas e M para a busca. Salve e feche antes de pesquisar.',
'Somente correspondências exatas. Confira o frete, a quantidade e o pagamento antes de decidir.',
'Valores por unidade. O total inclui apenas frete conhecido. Confira a embalagem e os limites.',
'Registro manual por funcionário autorizado. Vincule o ID do pedido em M e confirme a decisão na aba Pedidos.',
'Corrija os dados ou confira o catálogo. A próxima pesquisa revisa os pedidos abertos.',
'Somente os catálogos autorizados. A preferência comercial não confirma a oferta.',
'Uma linha por consulta e pedido. O registro técnico completo fica em execucoes.log.',
'Posição dos pedidos analisados na semana. Consulte Sugestões e Comparativo para ver as ofertas.']
colors={'Encontrado':'B7E6C8','Aguardando validação':'FFE598','Pendente':'FFC1BC','Sugestão disponível':'B7DBFF','POSSÍVEL PEDIDO DUPLICADO':'DCC8FA','Comprado':'DADFE6','Menor custo conhecido':'B7E6C8','EXATO':'B7E6C8','PROVÁVEL':'FFE598'}
def fill(c):return PatternFill('solid',fgColor=c)
# Reutilizar objetos de estilo sem alterar o conteúdo das células.
from functools import lru_cache
fill=lru_cache(maxsize=40)(fill)
@lru_cache(maxsize=2)
def fonte(entrada):
    return Font(name='Calibri',size=11,color='1458AB' if entrada else '16344B')
alinhamento=Alignment(vertical='center',wrap_text=True)
def row(s,i,values,formulas=()):
    for j,v in enumerate(values,1):
        c=s.cell(i,j)
        c.value=v
        if isinstance(v,str) and j not in formulas:c.data_type='s'
        field=s.cell(4,j).value
        c.fill=fill(colors.get(str(v),'EDF4FA' if i%2==0 else 'FAFCFE'))
        c.font=fonte(s.title in (names[0],names[3]))
        c.alignment=alinhamento
        if field in ('Preço anunciado','Preço unitário','Total estimado','Valor pago','Frete','R$ por parcela','Economia potencial'):c.number_format='"R$" #,##0.00'
        if field in ('EAN ou GTIN','GTIN','Cód. fabricante','Modelo','Nº pedido','ID pedido'):c.number_format='@'
        if isinstance(v,datetime):c.number_format='dd/mm/yyyy hh:mm'
        if field in ('Link direto','Catálogo oficial') and v and not cfg['demo']:
            c.hyperlink=v
            c.value='Abrir catálogo' if field.startswith('Cat') else 'Ver produto'
            c.font=Font(color='006DC1',underline='single')
    s.row_dimensions[i].height=49 if s.title!=names[0] else 36
def validate(s,letter,options=None):
    v=DataValidation(type='list',formula1='"'+options+'"' ,allow_blank=True) if options else DataValidation(type='whole',operator='greaterThan',formula1='0')
    v.showErrorMessage=True
    v.error='Selecione uma opção da lista.' if options else 'Use uma quantidade inteira positiva.'
    s.add_data_validation(v)
    v.add(letter+'5:'+letter+'10004')
def new():
    w=Workbook()
    w.remove(w.active)
    for n,(title,h) in enumerate(headers.items()):
        s=w.create_sheet(title)
        s.sheet_view.showGridLines=False
        s.sheet_view.zoomScale=85
        s.freeze_panes='C5' if n!=5 else 'A5'
        s.sheet_properties.tabColor=['087F89','1976BA','1976BA','087F89','D75B49','58728E','58728E','0E3456'][n]
        fields=h.split('|')
        for i,t in enumerate([ROTULO+'     /     COMPRAS                                     '+str(n+1).zfill(2),title,notes[n]],1):
            s.merge_cells(start_row=i,start_column=1,end_row=i,end_column=min(len(fields),7))
            c=s.cell(i,1,t)
            c.font=Font(name='Calibri',size=[11,18,11][i-1],bold=i!=3,color=['6FE6D3','FFFFFF','183951'][i-1])
            c.fill=fill('102D49' if i<3 else 'DBEEF3')
            c.alignment=Alignment(vertical='center',indent=1,wrap_text=True)
            s.row_dimensions[i].height=[24,36,33][i-1]
        for j,f in enumerate(fields,1):
            c=s.cell(4,j,f)
            c.font=Font(bold=True,color='FFFFFF')
            c.fill=fill('087480')
            c.alignment=Alignment(vertical='center',wrap_text=True,indent=1)
            s.column_dimensions[col(j)].width=44 if f.startswith(('Produto','Observ','Motivo','Recom','Erros','Alerta','Condição','Status','Decisão')) else max(17,len(f)+6)
        s.row_dimensions[4].height=35
        if n in (0,3):
            for i in range(5,105):row(s,i,[None]*len(fields))
            validate(s,'H' if n==0 else 'F')
        else:
            s.protection.sheet=True
            s.protection.autoFilter=False
            s.protection.selectLockedCells=False
        s.auto_filter.ref='A4:'+col(len(fields))+str(max(5,s.max_row))
    validate(w[names[0]],'J','Normal,Alta,Urgente')
    validate(w[names[0]],'N','Aberto,Repetição autorizada,Comprado,Cancelado')
    validate(w[names[3]],'L','Aguardando,Parcial,Recebido,Cancelado')
    # cadastro por intervalo para não limitar a lista a 255 caracteres
    v=DataValidation(type='list',formula1='Fornecedores',allow_blank=True)
    v.showErrorMessage=True
    w[names[3]].add_data_validation(v)
    v.add('G5:G10004')

    for k,v in colors.items():w[names[0]].conditional_formatting.add('K5:K10004',FormulaRule(formula=[f'$K5="{k}"'],fill=fill(v)))
    return preparar(w)
def records(s):
    for i,linha in enumerate(s.iter_rows(min_row=5,values_only=True),5):
        vals=list(linha)
        if any(x is not None for x in vals):yield i,vals
def save(w,path,old):
    import msvcrt
    with path.with_suffix('.gravacao.lock').open('a+b') as trava:
        trava.seek(0)
        msvcrt.locking(trava.fileno(),msvcrt.LK_NBLCK,1)
        try:gravar(w,path,old)
        finally:
            trava.seek(0)
            msvcrt.locking(trava.fileno(),msvcrt.LK_UNLCK,1)
def gravar(w,path,old):
    for s in w:
        s.auto_filter.ref='A4:'+col(s.max_column)+str(max(5,s.max_row))
    import uuid
    tmp=path.with_suffix('.'+uuid.uuid4().hex+'.novo.xlsx')
    if old is not None and path.read_bytes()!=old:raise PermissionError('Base alterada. Atualize o painel.')
    w.save(tmp)
    check=load_workbook(tmp,read_only=True)
    if check.sheetnames!=names:raise ValueError('Falha ao verificar arquivo temporário')
    check.close()
    if old is not None:
        if path.read_bytes()!=old or path.with_name('~$'+path.name).exists():raise PermissionError('Planilha alterada ou aberta')
        Path('backups').mkdir(exist_ok=True)
        shutil.copy2(path,Path('backups')/datetime.now().strftime('%Y%m%d-%H%M%S-%f.xlsx'))
    elif path.exists():raise FileExistsError()
    if old is not None and path.read_bytes()!=old:raise PermissionError('Arquivo alterado durante o backup')
    os.replace(tmp,path)

