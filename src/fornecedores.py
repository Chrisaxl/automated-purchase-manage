"""Regras isoladas por catálogo. Embalagem desconhecida bloqueia a comparação."""
import re
def unidade(pack):
    return 1 if pack in ('UNIDADE','UN','UND','1X1','UN/1','UN/01','01-UND','01-UNID','CR/1') else None
def caixa(pack):
    box=re.fullmatch(r'(?:CX|CAIXA)/(\d+)',pack)
    return int(box[1]) if box else unidade(pack)
from configuracao import sites
adaptadores=dict.fromkeys(sites,caixa)

