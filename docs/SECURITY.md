# Segurança operacional

## Limites da automação

O padrão é demonstração local. A simulação usa um catálogo interno e não solicita conexão, perfil ou credenciais. Em modo conectado, a extensão lê conteúdo visível em guias autorizadas e altera a navegação para pesquisar. Não compartilhe o perfil do navegador. A comunicação usa uma porta temporária em 127.0.0.1, uma chave aleatória por execução e conferência da origem da extensão. Não exponha essa porta à rede.

A pesquisa não clica em botões de compra, envia formulários de pagamento ou registra uma decisão comercial por conta própria. Confira o destino antes de navegar e valide os adaptadores em ambiente autorizado. Um filtro de URL não garante o comportamento de páginas de terceiros.

## Dados locais

Restrinja o acesso a config.json, src/extensao/manifest.json e às pastas de trabalho. Planilhas, logs, relatórios e backups podem conter dados pessoais e valores. Esses arquivos não são criptografados pelo aplicativo. Use proteção de acesso no dispositivo e uma política de retenção adequada.

Ao suspeitar de exposição, interrompa a publicação, revogue eventuais credenciais afetadas e revise o histórico completo. Encaminhe ao mantenedor em canal privado uma reprodução com dados sintéticos. Não publique segredos em issues.
