# Automated Purchase Manager

**Sistema Automatizado de Pesquisa e Gestão de Compras**

[Instalação](docs/INSTALLATION.md) · [Configuração](docs/CONFIGURATION.md) · [Manual PDF](docs/MANUAL_SISTEMA_AUTOMATIZADO.pdf) · [Planilha modelo](examples/GESTAO_PEDIDOS_MODELO.xlsx)

O Automated Purchase Manager organiza solicitações de compra e compara ofertas por identidade do produto, embalagem, quantidade e custo conhecido. O painel mantém o histórico, destaca alternativas que exigem revisão e recalcula o saldo após cada compra parcial. A demonstração local permite explorar o fluxo com dados fictícios, sem conta ou acesso a fornecedores.

## Vídeo de demonstração

[![Assistir à demonstração do Automated Purchase Manager](assets/capa.png)](https://youtu.be/B0FcvCGxtHQ)

[Assistir no YouTube](https://youtu.be/B0FcvCGxtHQ) · [Baixar o MP4 de 1 minuto](assets/demonstracao.mp4)

Veja o cadastro, a busca em catálogos, a comparação de ofertas e a confirmação de uma decisão. A gravação mostra a integração com o Chrome em uma instalação configurada. Os dados sensíveis foram ocultados e os preços exibidos são fictícios. Para testar sem conexão, use o modo de demonstração abaixo.

## Experimente no Windows

Com Python 3.12 e Tkinter, execute na raiz do repositório em PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/painel.py
```

A primeira abertura cria uma planilha em `dados/demo/pedidos.xlsx`. Não é preciso abrir o Excel, configurar o Chrome ou copiar o modelo.

1. Escolha **Pedidos ativos** e veja a Pasta verde. Das oito unidades solicitadas, três já constam no histórico.
2. Clique em **Pesquisar**. Compare as cinco unidades restantes em **Sugestões de compra**. A oferta exata e a alternativa de outra marca têm finalidades diferentes.
3. Confira o Bloco amarelo em **Pedidos pendentes**. Ele não existe no catálogo simulado.
4. Abra **Encerrados** para localizar os exemplos de compra concluída e cancelamento.

## Objetivo e funcionalidades

Concentrar a conferência antes de uma decisão humana. O sistema valida quantidades, alerta sobre duplicidades, considera preços por faixa, verifica medidas e sinaliza incertezas sobre estoque e frete. Nenhum comando conclui uma compra, emite boleto ou efetua pagamento.

### Pedidos e estados

Use **Novo** para cadastrar produto, quantidade e solicitante. Marca, modelo, referência e GTIN ajudam a distinguir variações. Em **Registrar compra**, informe somente aquisições já realizadas. Não altere a quantidade original para abater uma compra.

| Estado | Como interpretar |
| --- | --- |
| PENDENTE | Cadastro ou consulta requer atenção |
| ENCONTRADO | Há candidato para avaliar |
| AGUARDANDO COMPRA | Há sugestão ou saldo zerado aguardando decisão |
| COMPRA PARCIAL | Só o saldo entra na próxima busca |
| INDISPONÍVEL | Nenhuma oferta elegível após as respostas recebidas |
| COMPRADO | Decisão humana de encerramento integral |
| CANCELADO | Pedido retirado da fila sem apagar o histórico |

Saldo zero sem decisão aparece em **Confirmar compra**. Os encerrados saem das pesquisas. Uma decisão de compra integral pode gerar registro de saldo a completar no histórico.

### Fornecedores e relatórios

Edite a lista de fornecedores em uma cópia local de [config.example.json](config.example.json). O exemplo usa cinco domínios reservados, sem limite fixo de cinco entradas. A integração opcional depende de autorização e de um catálogo compatível. Veja [como configurar](docs/CONFIGURATION.md).

O **Relatório semanal** acompanha ativos, parciais, pendências e fechamentos. A estimativa inclui frete identificado. Outra marca e saldo incerto ficam fora da soma. A economia potencial depende de ofertas comparáveis e não representa economia realizada.

## Estrutura do repositório

| Pasta | Conteúdo |
| --- | --- |
| [assets/](assets/) | Vídeo de demonstração e capa |
| [src/](src/) | Aplicação Python, agendamento e extensão do Chrome |
| [tests/](tests/) | Testes de regressão, interface, demonstração e catálogo |
| [docs/](docs/) | Instalação, arquitetura, manual, segurança e contribuição |
| [examples/](examples/) | Modelo de planilha com pedidos fictícios |
| [prompts/](prompts/) | Instruções de desenvolvimento adaptadas para publicação |

## Tecnologias e arquitetura

Python, Tkinter, openpyxl, zoneinfo com tzdata, JavaScript e Agendador de Tarefas do Windows.

```mermaid
flowchart LR
  A[Painel ou agenda] --> B[Gestor]
  B --> C[Reconciliação]
  C --> D[Catálogo simulado ou Chrome]
  D --> E[Validação e comparação]
  E --> F[Planilha e relatório]
```

[Arquitetura e algoritmos](docs/ARCHITECTURE.md) · [Segurança](docs/SECURITY.md) · [Contribuição](docs/CONTRIBUTING.md)

## Agendamento e testes

A prévia de `./src/Agendar.ps1` em PowerShell 7.2+ mostra os horários sem instalar tarefas. O exemplo pesquisa segunda, quarta e sexta às 10h e gera o relatório no sábado às 8h. [Instalação e execução](docs/INSTALLATION.md) explica a ativação.

Execute `python tests/verificar.py` no ambiente com dependências e, opcionalmente, `node tests/test_catalog.mjs` com Node 22+. As suítes usam dados sintéticos. Mensagens de falha simulada são esperadas nos testes de bloqueio.

## Limitações e próximos passos

O bloqueio de arquivos depende do Windows. O catálogo simulado é pequeno. A extensão lê uma estrutura específica de página e requer Chrome com sessão autorizada. A comparação não confirma frete ausente, estoque ou juros omitidos. Mantenha a planilha fechada durante gravações.

Melhorias futuras incluem testes de interface contra páginas HTML de referência e novos adaptadores para catálogos com estruturas diferentes.

## ORIGEM DO PROJETO

Desenvolvi este sistema como aplicação prática dos conhecimentos adquiridos no curso **Agente de IA para Desenvolvedores**, da **DIO**. Usei IA para apoiar planejamento, automação, implementação, revisão e testes. A engenharia de prompts ajudou a traduzir regras de compra em critérios verificáveis. A classificação das ofertas é feita por código local e dispensa um serviço de IA durante a execução.

O principal aprendizado foi separar uma correspondência provável de uma decisão de compra e testar o que acontece com o saldo depois de cada registro. Os [prompts adaptados](prompts/README.md) mostram esse percurso. A referência ao curso é educacional e não implica aprovação, certificação ou parceria institucional.

## Licença

Este projeto ainda não possui licença de redistribuição.
