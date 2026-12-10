# code-smells-project

API de e-commerce em Python/Flask organizada em camadas, com SQLite.

## Estrutura

```text
code-smells-project/
├── app.py             # composição da aplicação e configuração
├── routes.py          # registro dos caminhos HTTP
├── controllers.py     # tradução HTTP e respostas
├── services.py        # validação e fluxos de domínio
├── models.py          # consultas e persistência SQLite parametrizadas
├── database.py        # conexões por requisição, schema e dados demo
├── requirements.txt
└── README.md
```

## Requisitos e execução

Python 3.10 ou superior e dependências listadas em `requirements.txt`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Por padrão, o servidor escuta em `127.0.0.1:5000`, com banco em `loja.db` no diretório do projeto. Para escolher porta alternativa e arquivo de banco:

```bash
PORT=5050 DATABASE_PATH=/tmp/loja-dev.db python app.py
```

## Configuração

| Variável | Padrão | Uso |
|---|---|---|
| `SECRET_KEY` | `local-development-key-change-me` (desenvolvimento) | Chave Flask; obrigatória quando `APP_ENV=production`. Configure um valor aleatório fora do código em produção. |
| `DATABASE_PATH` | `loja.db` junto a `app.py` | Caminho para o arquivo SQLite. |
| `ADMIN_TOKEN` | não definido | Token necessário para operações administrativas. Envie no cabeçalho `X-Admin-Token`. Sem token, elas respondem 401. |
| `DEMO_ADMIN_PASSWORD` | `admin123` | Senha inicial da conta demo admin apenas em banco novo; é salva com hash. Troque em qualquer ambiente compartilhado. |
| `APP_ENV` | `development` | Use `production` para exigir `SECRET_KEY`. |
| `HOST` | `127.0.0.1` | Endereço de bind do servidor de desenvolvimento. |
| `PORT` | `5000` | Porta do servidor de desenvolvimento. |

O endpoint `POST /admin/query` permanece registrado para compatibilidade de caminho, mas está desativado e retorna 410. Reset do banco, listagem ampla de usuários/pedidos, alteração de status e relatório de vendas exigem `ADMIN_TOKEN`. A consulta de pedidos por usuário exige login do próprio usuário ou token admin. Senhas não são retornadas pelas rotas de usuários.

## Verificação de runtime

A validação foi executada com as dependências locais já disponíveis, usando o `test_client()` do Flask e SQLite em diretório temporário. Nenhuma porta foi aberta; o diretório, o banco e os dados temporários foram removidos ao final.

Interpretador usado: `../.venv/bin/python` (script de validação executado em linha, sem artefato permanente).

Resultado: **23 verificações passaram, 0 falharam**. Foram exercitados `/`, `/health`, rotas de produtos, criação/detalhe de usuário, login, criação e consulta autenticada de pedidos. Listagem administrativa, alteração de status, relatório e reset retornaram 401 sem token e 200 com token válido; `/admin/query` retornou 410. Os detalhes dos status observados estão em `../reports/audit-project-1.md`.
