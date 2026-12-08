# Pedidos API JWT

Desafio prático da formação Python da Rocketseat. A API cadastra usuários, autentica com JWT e permite que cada conta crie e liste os próprios pedidos. O projeto segue a estrutura MVC do módulo 9 e usa Flask, SQLite, PyJWT, bcrypt e pytest.

## Preparar o ambiente e iniciar a API

No **Git Bash do Windows**, abra a pasta `Pedidos-API-JWT`. Com `uv` disponível, execute:

```bash
uv venv --python 3.12 --seed
source .venv/Scripts/activate
python --version
python -m pip install -r requirements-dev.txt
python run.py
```

Se você já tem Python 3.12 disponível no terminal, também pode criar o ambiente com `python -m venv .venv`. No PowerShell, ative com `.\.venv\Scripts\Activate.ps1`. No Linux ou macOS, use `source .venv/bin/activate`.

O Flask escuta em `http://127.0.0.1:3000`. Na primeira execução, `init/schema.sql` cria `storage.db` com as tabelas `users` e `orders`. O banco começa vazio. `DATABASE_PATH` permite escolher outro arquivo SQLite já localizado em um diretório existente.

Para encerrar o servidor, use `Ctrl+C`. Para sair do ambiente, execute `deactivate`.

## Rotas

| Método | Rota | Acesso | Resultado |
| --- | --- | --- | --- |
| `POST` | `/users` | Público | Cadastra usuário e retorna `201`. |
| `POST` | `/login` | Público | Valida a senha e retorna o JWT. |
| `POST` | `/orders` | JWT | Cria um pedido para a conta autenticada e retorna `201`. |
| `GET` | `/orders` | JWT | Lista os pedidos da própria conta, do mais recente para o mais antigo. |

Cadastro e login recebem `username` e `password` com `Content-Type: application/json`. O nome tem de 3 a 40 caracteres e aceita letras ASCII, números, `.`, `-` e `_`. A senha tem pelo menos 8 caracteres e o bcrypt recebe no máximo 72 bytes em UTF-8. O SQLite guarda somente o hash bcrypt da senha.

O login responde com `data.user_id`, `data.username` e `data.token`. Dentro do JWT, o campo `sub` guarda o ID como texto, `username` guarda o nome e `exp` define a expiração após uma hora. O servidor verifica a assinatura HS256, o emissor e a expiração. Envie `Authorization: Bearer <token>` para acessar `/orders`.

Por padrão, a API gera uma chave aleatória ao iniciar. Os tokens da execução anterior deixam de funcionar ao reiniciar. Se precisar de uma chave estável entre execuções, configure `JWT_SECRET` no ambiente com um segredo aleatório de pelo menos 32 bytes. Mantenha esse valor privado. O `.gitignore` exclui `.env`, bancos locais e o ambiente virtual.

O corpo de `POST /orders` aceita apenas `description`, com 1 a 500 caracteres. O usuário do pedido vem sempre do `sub` do token verificado, e o repositório filtra as consultas por esse mesmo ID. O SQLite preenche `created_at` em UTC.

### Exemplo no terminal

Deixe o servidor rodando e abra outro Git Bash:

```bash
curl -i http://127.0.0.1:3000/users \
  -H 'Content-Type: application/json' \
  -d '{"username":"ana","password":"senha-exemplo-ana"}'

curl -i http://127.0.0.1:3000/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"ana","password":"senha-exemplo-ana"}'

TOKEN='cole-aqui-o-valor-de-data.token'

curl -i http://127.0.0.1:3000/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"description":"Dois cadernos e uma caneta"}'

curl -i http://127.0.0.1:3000/orders -H "Authorization: Bearer $TOKEN"
```

### Erros esperados

- `400` quando o JSON está malformado, falta um campo ou a entrada é inválida.
- `401` quando as credenciais são inválidas ou o token está ausente, inválido ou expirado.
- `409` quando o nome de usuário já existe.

As respostas de erro seguem o formato `{"errors": [{"title": "BadRequest", "detail": "..."}]}` estudado no módulo.

## Testar no VS Code sem Postman

Selecione `.venv/Scripts/python.exe` no comando **Python: Select Interpreter** e deixe `python run.py` rodando no terminal integrado. Instale a extensão [REST Client](https://marketplace.visualstudio.com/items?itemName=humao.rest-client), abra `requests.http` e clique em **Send Request** na ordem dos blocos de cada conta. O arquivo reaproveita automaticamente o token do login. Depois de criar um pedido como Ana, faça login como Bruno para conferir que o pedido da Ana fica fora da lista dele.

## Testes automatizados

Com a `.venv` ativa, rode:

```bash
python -m pytest -v
```

Os testes unitários substituem os repositórios e os drivers por mocks. Os testes de integração criam bancos SQLite temporários e cobrem cadastro, login, hash da senha, token expirado, isolamento entre duas contas e persistência dos pedidos ao reabrir o banco.

## Estrutura MVC

- `src/main/routes/` define os endpoints. `src/main/middlewares/` identifica o usuário nas rotas protegidas, e o composer liga as camadas.
- `src/views/` valida a entrada e formata a resposta HTTP.
- `src/controllers/` coordena cadastro, login, criação e listagem.
- `src/models/` configura o SQLite e concentra as consultas parametrizadas nos repositórios.
- `src/drivers/` implementa a integração com bcrypt e PyJWT, e `src/errors/` padroniza as respostas de erro.
