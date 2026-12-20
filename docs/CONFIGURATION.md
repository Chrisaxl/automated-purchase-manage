# Configuração

## Ajustes locais

Copie o exemplo com `Copy-Item config.example.json config.json` apenas se ainda não existir uma configuração própria. Reinicie o painel após editar. O arquivo deve ser JSON válido em UTF-8.

- empresa identifica o painel e os novos arquivos. categorias fornece opções editáveis no campo Observações do pedido.
- trabalho aponta para uma pasta absoluta ou relativa à instalação. Os modos usam subpastas demo e local. excel e relatorios são caminhos relativos dentro do modo. Use uma base distinta por instalação.
- agenda aceita segunda, terca, quarta, quinta, sexta, sabado e domingo. Informe horas em HH:mm, um dia de relatório em dia_relatorio e pelo menos um dia de pesquisa. fuso usa um identificador IANA.
- preferencias.pagamento e preferencias.parcelas definem a condição a procurar no texto. Um pagamento sem confirmação permanece sinalizado. O custo tem precedência sobre essa preferência.
- linhas_de_marca associa um prefixo de linha ao fabricante. Remova o exemplo se não se aplicar. limite_por_site limita ofertas exibidas por consulta. espera limita segundos sem comunicação.

## Cadastro de fornecedores

Em fornecedores, adicione um objeto por catálogo com nome único e url HTTPS da página inicial, incluindo o subdomínio correto. Não use caminhos, portas, parâmetros nem credenciais. A aba Distribuidoras reflete essa lista no próximo salvamento. Preserve os nomes usados no histórico. Para mudar de carteira, arquive a base anterior e use uma pasta nova.

Com demo ativo, use somente domínios reservados. Os cinco fornecedores de exemplo são fictícios. Mais entradas usam o mesmo catálogo simulado. Nenhum domínio é consultado em demonstração.

## Integração opcional com Chrome

Use somente catálogos autorizados. Confira previamente o caminho /busca?s=, os seletores .product-card de src/extensao/catalog.mjs e a detecção de sessão em src/extensao/gestor.mjs. Adapte e teste em ambiente controlado se o formato for diferente.

1. Na configuração local, troque todos os exemplos por domínios autorizados, ajuste perfil para o diretório do perfil do Chrome e defina demo como false. Nunca informe senha ou cookie.
2. Execute `python src/preparar.py` para gerar a base vazia e o manifesto local restrito aos domínios cadastrados e ao endereço de loopback.
3. Em chrome://extensions, ative o modo desenvolvedor e carregue a pasta src/extensao sem compactação. Copie o ID gerado em extensao no JSON local. Ao mudar domínios, gere novamente o manifesto e recarregue a extensão.
4. Use o Chrome instalado para o usuário em LOCALAPPDATA. Abra a página inicial ou a busca em cada guia, com a sessão já autorizada. Inicie o painel e teste um pedido conhecido antes de agendar.

Se houver redirecionamento, bloqueio ou sessão expirada, verifique a guia manualmente. O aplicativo não resolve desafios de autenticação.
