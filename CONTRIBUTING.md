# Como contribuir

Para incluir um projeto, abra o [IA Brasil](https://www.gustavocaetano.com/ia-brasil) e use o formulário de cadastro. Confira antes se o projeto já aparece pelo nome, pelo domínio ou por outro nome comercial.

Para correções, abra uma issue com o nome do projeto, o link da ficha, a mudança sugerida e uma fonte pública. Explique a ligação com o Brasil e declare sua relação com a equipe. Para projetos abertos, indique o repositório e a licença aplicável ao código ou aos pesos. Não inclua dados de clientes, chaves ou informações privadas.

## Manutenção

O diretório espelha o catálogo publicado. Corrija a origem antes de atualizar os arquivos derivados. A sincronização lê a página pública, extrai somente campos de apresentação e valida endereços HTTPS e identificadores únicos. Mudanças no formato da página podem exigir ajuste em sync.py.

Use Python 3.11 ou superior. Rode `python sync.py` para atualizar, `python sync.py --check` para comparar README e JSON sem rede e `python -m unittest` para executar os testes.

O GitHub Actions usa a branch main e prepara uma branch de revisão quando detecta mudanças. Habilite a opção de criação de pull requests pelo GitHub Actions nas configurações do repositório se quiser abertura automática. Se ela estiver desativada, use o link no resumo da execução. Antes de aceitar mudanças, confira os domínios, o vínculo com o Brasil, as alegações de licença e as remoções. Não faça merge de uma lista parcial.
