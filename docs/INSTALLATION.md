# Instalação e execução

## Ambiente

Use Windows com Python 3.12, Tkinter e acesso de escrita na pasta de trabalho. No PowerShell, abra a pasta extraída. O Excel é opcional para visualizar a planilha. A instalação das dependências pode exigir internet. A simulação funciona offline depois desse passo.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/painel.py
```

## Comandos

Use o executável do ambiente virtual nos comandos abaixo. Se preferir, ative o ambiente com `.\.venv\Scripts\Activate.ps1`.

- `python src/preparar.py` cria a base ausente e mostra o caminho. O modelo distribuído é apenas uma referência.
- `python src/painel.py` abre a interface. O atalho src/iniciar.pyw depende da associação do Windows com o Python adequado.
- `python src/gestor.py manual` executa a pesquisa.
- `python src/gestor.py relatorio` atualiza o resumo e salva uma cópia da planilha na pasta de relatórios.
- `python tests/verificar.py` executa os testes em diretório temporário com a configuração de exemplo.

## Agendamento

No PowerShell 7.2 ou superior, ative o ambiente virtual. Rode `.\src\Agendar.ps1` para conferir nome, horário e operação. O script exige correspondência entre o fuso do Windows e o configurado. Para instalar, execute `.\src\Agendar.ps1 -Aplicar` na conta que usará o sistema. O Python ativo será usado nas tarefas.

Confira as tarefas APM-Pedidos no Agendador do Windows. Após mudanças, reaplique e remova manualmente tarefas de dias retirados. Para pausar, desabilite as tarefas. O computador precisa estar ligado e a sessão disponível. Uma execução perdida pode iniciar quando o ambiente voltar a estar disponível. Confira o registro do sistema.

## Manutenção e solução de problemas

Feche o Excel antes de salvar. Se a base mudar durante a pesquisa, atualize a tela e repita. Confira execucoes.log na pasta do modo escolhido e inicializacao.log na raiz em caso de falha no atalho. Faça uma cópia antes de restaurar a última versão íntegra de backups. Mantenha a aplicação fechada ao restaurar. Para reiniciar só a demonstração, renomeie a pasta demo e reabra o painel.
