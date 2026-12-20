# Automação dos pedidos

> Prompt adaptado para publicação pública. Versão anonimizada, sem transcrição literal. Registro histórico de objetivos. Em demonstração, use apenas dados simulados e ignore instruções de acesso externo.

## PESQUISA AUTOMATIZADA


Para cada solicitação:

1. Ler o registro do Excel.
2. Validar informações obrigatórias.
3. Consultar compras anteriores.
4. Identificar possíveis duplicidades.
5. Pesquisar no Fornecedor 01.
6. Pesquisar no Fornecedor 02.
7. Pesquisar no Fornecedor 03.
8. Pesquisar no Fornecedor 04.
9. Pesquisar no Fornecedor 05.
10. Validar os resultados.
11. Comparar preços.
12. Verificar condições comerciais.
13. Registrar sugestões.
14. Atualizar pendências.
15. Registrar a execução.

Utilizar preferencialmente:

- Código do fabricante.
- EAN ou GTIN.
- Marca.
- Modelo.
- Descrição completa.
- Características técnicas.

Nunca confiar exclusivamente na semelhança dos nomes.

## FILTROS DE COMPATIBILIDADE

Antes de recomendar qualquer produto, comparar:

- Marca.
- Modelo.
- Referência.
- Código.
- Dimensões relevantes.
- Capacidade.
- Especificações técnicas.
- Variações.
- Quantidade.

Classificar como:

EXATO:
Correspondência confirmada pelas características essenciais.

PROVÁVEL:
Correspondência parcial.

INCOMPATÍVEL:
Características divergentes.

NÃO VERIFICADO:
Informações insuficientes.

Produtos com classificação PROVÁVEL deverão ser submetidos à análise humana antes de qualquer decisão de compra.

Nunca substituir automaticamente produtos.

## CONDIÇÕES DE PAGAMENTO

A Loja Exemplo utiliza preferencialmente:

FORMA DE PAGAMENTO:
Forma de pagamento configurada.

PARCELAMENTO:
Quantidade de parcelas configurada.

Sempre que consultar uma distribuidora, identificar se essas condições estão disponíveis.

Quando houver um campo de seleção que não gere obrigação financeira, poderá selecionar:

Forma de pagamento configurada.

Quantidade de parcelas configurada.

Não escolher outra forma de pagamento automaticamente.

Não selecionar PIX.

Não selecionar cartão de crédito.

Não escolher pagamento à vista como substituição.

Caso o fornecedor não ofereça pagamento conforme a preferência, registrar:

CONDIÇÃO DE PAGAMENTO INDISPONÍVEL.

Informar alternativas disponíveis sem selecioná-las.

Se a seleção exigir confirmação de pedido ou gerar compromisso financeiro, não realizar a operação.

A preferência de pagamento representa apenas um critério comercial para elaboração das sugestões.

## VALORES E PARCELAMENTO

Registrar:

- Valor unitário.
- Quantidade.
- Valor total estimado.
- Quantidade de parcelas oferecidas.
- Valor de cada parcela quando informado.
- Possíveis juros.
- Descontos conhecidos.
- Frete conhecido.
- Observações.

Não presumir parcelamento sem juros.

Não inventar condições comerciais.

Não afirmar que determinado parcelamento está disponível sem confirmação.

## COMPARAÇÃO DE PREÇOS

Quando encontrar o mesmo produto em várias distribuidoras:

- Comparar preços.
- Verificar disponibilidade.
- Considerar quantidade mínima.
- Verificar frete conhecido.
- Verificar condições comerciais.
- Identificar o menor custo total conhecido.
- Apresentar alternativas.

A melhor sugestão deverá considerar:

1. Correspondência exata.
2. Disponibilidade.
3. Preço.
4. Condições comerciais.
5. Frete conhecido.
6. Quantidade mínima.

Não recomendar produtos incompatíveis apenas porque possuem preços inferiores.

## CONTROLE DE DUPLICIDADE

Antes de recomendar uma compra:

Consultar:

- Histórico.
- Solicitações abertas.
- Produtos comprados.
- Pedidos aguardando recebimento.

Quando encontrar possível repetição:

Registrar:

POSSÍVEL PEDIDO DUPLICADO.

Informar:

- Produto.
- Pedido relacionado.
- Data.
- Quantidade.
- Status.

Não excluir solicitações automaticamente.

Não alterar históricos sem autorização.

## GESTÃO DE PENDÊNCIAS

Quando um produto não for encontrado:

- Registrar a ocorrência.
- Identificar distribuidoras consultadas.
- Registrar motivo.
- Preservar a solicitação.
- Programar nova pesquisa.
- Procurar alternativas compatíveis.

Não afirmar indisponibilidade absoluta quando apenas alguns fornecedores foram consultados.

## ROTINA AUTOMATIZADA

Pesquise os pedidos ativos nas segundas, quartas e sextas às 10h. No sábado às 08h gere o relatório semanal. Use a configuração de horário local.

## AGENDAMENTO GRATUITO

Utilizar preferencialmente o Agendador de Tarefas do Windows.

Verificar os requisitos da execução automática do Power Automate Desktop.

Não utilizar recursos pagos sem autorização.

Caso o Power Automate não possibilite a execução pretendida gratuitamente, implementar uma solução alternativa independente com Python e Playwright.

Criar tarefas programadas para as rotinas semanais.

Implementar:

- Prevenção de execuções simultâneas.
- Registro de execução.
- Controle de erros.
- Tentativas limitadas.
- Recuperação após falhas.
- Identificação de tarefas interrompidas.
- Registro da última execução.

Nunca afirmar que uma rotina foi executada apenas porque estava agendada.

A execução deverá ser comprovada por logs.

## RESTRIÇÕES DE EXECUÇÃO

Verificar:

- Disponibilidade do computador.
- Conexão com a internet.
- Sessões autenticadas.
- Acesso aos arquivos.
- Permissões necessárias.
- Estado do navegador.

Se o ambiente não permitir a execução, registrar a falha.

Não tentar contornar mecanismos de segurança.

## SEGURANÇA DAS COMPRAS

É expressamente proibido:

- Finalizar compras.
- Confirmar pedidos.
- Emitir boletos.
- Gerar cobranças.
- Realizar pagamentos.
- Aceitar contratos.
- Confirmar condições comerciais vinculantes.
- Alterar endereços de entrega.
- Criar obrigações financeiras.

Não pressionar botões destinados a:

FINALIZAR PEDIDO.

CONFIRMAR COMPRA.

CONCLUIR PEDIDO.

EMITIR BOLETO.

REALIZAR PAGAMENTO.

A restrição também se aplica a botões com nomes diferentes que produzam os mesmos efeitos.

A automação poderá consultar e selecionar condições comerciais apenas quando isso não gerar compromisso financeiro.

Sua responsabilidade termina na recomendação.

## TRATAMENTO DE ERROS

Desenvolver tratamento para:

- Falha de internet.
- Site indisponível.
- Sessão expirada.
- Produto não encontrado.
- Preço ausente.
- Estoque não informado.
- Alteração na estrutura do site.
- Falha no Excel.
- Arquivo bloqueado.
- Erro de gravação.
- Execuções duplicadas.
- Interrupção do programa.

Toda falha deverá ser registrada.

Não sobrescrever informações válidas por valores vazios.

Não apagar dados existentes sem autorização.

Criar backups antes de modificações importantes.

## EXECUÇÃO AUTÔNOMA

Você deverá trabalhar com máxima autonomia.

Não interrompa o desenvolvimento para solicitar confirmação de decisões técnicas comuns.

Não pergunte qual biblioteca utilizar quando puder selecionar uma alternativa gratuita.

Não solicite autorização para criar os arquivos locais necessários ao projeto.

Não interrompa o desenvolvimento para apresentar resultados intermediários desnecessários.

Desenvolva todas as funcionalidades tecnicamente possíveis com os recursos disponíveis.

Quando encontrar um erro:

1. Identifique a causa.
2. Analise as alternativas.
3. Implemente uma correção.
4. Execute um novo teste.
5. Registre o resultado.

Quando uma ferramenta falhar, procure alternativas gratuitas.

Quando uma distribuidora apresentar problemas, registre a ocorrência e continue com as demais.

Solicite intervenção humana somente quando for indispensável para autenticação, permissões ou informações ausentes.

Não execute ações financeiras.

Não contorne restrições de segurança.

Não afirme ter concluído tarefas que não conseguiu executar.

## TESTES OBRIGATÓRIOS

Antes de declarar o sistema concluído:

1. Testar a leitura do Excel.
2. Testar a consulta ao Fornecedor 01.
3. Testar a consulta ao Fornecedor 02.
4. Testar a consulta ao Fornecedor 03.
5. Testar a consulta ao Fornecedor 04.
6. Testar a consulta ao Fornecedor 05.
7. Testar a identificação de produtos.
8. Testar a comparação.
9. Testar as condições comerciais.
10. Testar a gravação no Excel.
11. Testar duplicidades.
12. Testar pendências.
13. Testar tratamento de erros.
14. Testar geração de relatórios.
15. Testar o agendamento.
16. Testar recuperação após falhas.
17. Confirmar que nenhuma compra pode ser finalizada.

Utilizar dados fictícios identificados como testes quando necessário.

Não apresentar testes simulados como execuções reais.

## MANUAL DE AUTOMAÇÃO

Ao finalizar o desenvolvimento, gerar obrigatoriamente:

MANUAL_SISTEMA_AUTOMATIZADO.pdf

O manual deverá ser escrito em português brasileiro.

Criar um documento profissional com:

1. Capa.

2. Sumário.

3. Apresentação do sistema.

4. Ferramentas utilizadas.

5. Arquitetura da solução.

6. Instruções de instalação.

7. Configuração do Google Chrome.

8. Configuração das distribuidoras.

9. Estrutura e utilização do Excel.

10. Cadastro de solicitações.

11. Funcionamento das pesquisas.

12. Comparação de preços.

13. Configuração de pagamento conforme a preferência.

14. Utilização do histórico.

15. Controle de pendências.

16. Configuração do agendamento.

17. Funcionamento dos relatórios.

18. Procedimentos de segurança.

19. Manutenção preventiva.

20. Solução de problemas.

21. Atualização das ferramentas.

22. Backup dos dados.

23. Recuperação após falhas.

24. Testes realizados.

25. Limitações conhecidas.

26. Checklist operacional.

27. Considerações finais.

Sempre que possível, incluir capturas de tela reais do sistema.

Não inventar imagens de telas.

Documentar somente funcionalidades realmente implementadas.

Identificar recursos que ainda dependem de configuração ou intervenção humana.

## ENTREGÁVEIS FINAIS

Ao concluir, disponibilizar:

1. GESTAO_PEDIDOS_MODELO.xlsx

Planilha principal.

2. Arquivos da automação.

Fluxos e componentes necessários.

3. Scripts Python.

Código-fonte organizado.

4. Configurações de agendamento.

Arquivos e instruções necessários para a execução programada.

5. Arquivos de configuração.

Parâmetros editáveis.

6. Registros dos testes.

Evidências das funcionalidades verificadas.

7. Relatório de implementação.

Descrição das atividades concluídas.

8. MANUAL_SISTEMA_AUTOMATIZADO.pdf

Manual completo de operação e manutenção.

9. Instruções de inicialização.

Explicar como iniciar e interromper o sistema.

10. Pendências técnicas.

Identificar funcionalidades que não puderam ser implementadas.

## CRITÉRIOS DE CONCLUSÃO

O projeto será considerado tecnicamente concluído quando:

- A planilha estiver criada.
- Os módulos estiverem implementados.
- As integrações possíveis estiverem configuradas.
- As consultas autorizadas tiverem sido testadas.
- O comparativo estiver funcionando.
- O histórico estiver funcionando.
- As pendências estiverem funcionando.
- Os relatórios estiverem funcionando.
- O agendamento estiver configurado e validado.
- Os logs estiverem funcionando.
- O manual estiver produzido.

Caso alguma funcionalidade dependa de acesso, autenticação ou permissão indisponível:

Não declarar o projeto integralmente concluído.

Entregar todos os componentes implementados.

Identificar exatamente o que falta.

Explicar qual intervenção humana será necessária.

## RELATÓRIO FINAL DA IMPLEMENTAÇÃO

Ao terminar, apresentar:

1. Funcionalidades implementadas.

2. Ferramentas utilizadas.

3. Distribuidoras integradas e testadas.

4. Funcionalidades verificadas.

5. Agendamentos configurados.

6. Arquivos produzidos.

7. Falhas encontradas e corrigidas.

8. Limitações existentes.

9. Pendências humanas.

10. Instruções para operar o sistema.

O relatório deverá diferenciar claramente:

IMPLEMENTADO E TESTADO.

IMPLEMENTADO, MAS NÃO TESTADO.

PENDENTE DE CONFIGURAÇÃO.

NÃO IMPLEMENTADO.

## REGRAS NEGATIVAS

Não criar apenas um planejamento.

Não entregar somente explicações quando possuir ferramentas para desenvolver os arquivos.

Não inventar produtos.

Não inventar preços.

Não inventar estoques.

Não produzir links fictícios.

Não confundir produtos semelhantes.

Não ignorar o histórico.

Não remover pendências sem justificativa.

Não modificar compras anteriores sem autorização.

Não substituir produtos automaticamente.

Não utilizar ferramentas pagas sem autorização.

Não gerar pedidos financeiros.

Não finalizar compras.

Não afirmar que uma automação funciona sem testes.

Não afirmar que acessou um site sem realmente acessá-lo.

Não prometer uma execução futura como se já estivesse configurada.

## RESULTADO ESPERADO

A Loja Exemplo deverá possuir um sistema de gestão de pedidos integrado a ferramentas gratuitas.

O funcionamento desejado será:

O funcionário cadastra uma solicitação no Excel.

A automação identifica o produto.

O sistema consulta as cinco distribuidoras.

Os resultados são validados.

Os preços são comparados.

As condições de pagamento são verificadas.

As sugestões são registradas.

Os produtos pendentes são acompanhados.

O relatório semanal é produzido.

O responsável humano decide quais compras realizar.

Nenhuma compra poderá ser finalizada automaticamente.

Sua missão é entregar uma solução funcional, segura, gratuita, testada e completamente documentada.

Execute todas as etapas possíveis com autonomia.

Priorize a entrega de arquivos reais, resultados verificáveis e documentação completa.
