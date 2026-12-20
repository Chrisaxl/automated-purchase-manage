# Arquitetura e decisões

## Componentes

| Arquivo | Responsabilidade |
| --- | --- |
| src/painel.py e src/iniciar.pyw | Interface Tkinter, edição e registro humano |
| src/configuracao.py e src/preparar.py | Configuração, separação de modos, inicialização e manifesto |
| src/gestor.py | Fila por pedido, deduplicação de buscas e controle de execução |
| src/estados.py e src/historico.py | Conciliação por ID, decisão e alertas de duplicidade |
| src/pesquisa.py e src/demo.py | Transporte local ao Chrome ou catálogo simulado |
| src/extensao/ | Variações de texto, leitura dos cartões e comunicação local |
| src/validacao.py, src/flexivel.py e src/fornecedores.py | Identidade, dimensões, embalagens, disponibilidade e preço |
| src/excel.py e src/relatorio.py | Oito abas, fórmulas, cópia de segurança e resumo semanal |
| src/Agendar.ps1 | Prévia e registro opcional das tarefas |

## Ciclo dos dados

O painel lê uma fotografia da planilha. O gestor valida as oito abas e concilia o histórico pelo ID de pedido. H guarda o total original, Q o adquirido e R o saldo. Uma compra cancelada não soma ao adquirido. Quantidades inválidas ou maiores que o pedido impedem a gravação. N registra a decisão. O encerramento preserva a linha original oculta.

A pesquisa agrupa consultas idênticas. A extensão tenta código e variações de descrição. A simulação procura código ou trecho do nome no catálogo local. A validação trata divergências de unidade, referência, cor e medida e normaliza preço por unidade. Para ofertas válidas, compara custo da quantidade restante mais frete conhecido. Prioriza exatas e, na ausência delas, prováveis elegíveis. Casos incertos ficam para revisão.

Sugestões, comparativo e pendências são visões recalculadas. Histórico e registro de execuções acumulam eventos. O relatório atualiza uma linha por semana iniciada na segunda. A rotina de relatório arquiva uma cópia completa da base, com dados potencialmente privados.

## Integridade

A execução usa bloqueio local do Windows. Antes de substituir o arquivo, o sistema compara o conteúdo com a versão lida, salva uma cópia temporária, verifica as abas e cria backup da versão anterior. Não há controle transacional para edições simultâneas em máquinas diferentes.
