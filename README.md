# TOTP Generator API

Serviço FastAPI legado para uso com dados de teste. Segredos de contas reais, inclusive de contas corporativas do Microsoft 365, não devem ser enviados ao serviço. O acesso a caixas do Outlook deve usar uma integração autorizada pelo TI com o [Microsoft Graph](https://learn.microsoft.com/graph/auth/auth-concepts).

## Configuração

O serviço exige a variável de ambiente `API_TOKEN` com um token ASCII sem espaços. A inicialização falha se a variável estiver ausente, vazia ou inválida. Configure um valor novo no gerenciador de segredos do ambiente, como o painel do Easypanel.

Use Python 3.12. Para desenvolvimento local, com `API_TOKEN` já carregado no ambiente:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Para executar a imagem localmente, com a variável já disponível no shell:

```bash
docker build -t otp-auth-api .
docker run --rm -p 127.0.0.1:8000:8000 --env API_TOKEN otp-auth-api
```

## Contrato HTTP

| Método e rota | Autenticação | Resposta de sucesso |
| --- | --- | --- |
| `GET /health` | Nenhuma | `200` com `{"status":"ok"}`. Verifica se o processo responde. |
| `GET /totp` | Bearer | `200` com `code` como string de seis dígitos e `timestamp` como inteiro em segundos Unix. A resposta inclui `Cache-Control: no-store`. |

A rota legada `/totp` recebe `secret` como parâmetro obrigatório da URL. Use somente dados sintéticos.

| HTTP | Condição em `/totp` |
| --- | --- |
| `400` | Segredo rejeitado pela validação Base32. |
| `401` | Bearer ausente, inválido ou diferente de `API_TOKEN`. Inclui `WWW-Authenticate: Bearer`. |
| `422` | Parâmetro obrigatório ausente após a autenticação. |

O esquema OpenAPI está em `/openapi.json`, com Swagger UI em `/docs` e ReDoc em `/redoc`. Essas rotas de documentação são públicas no processo FastAPI. Restrinja o acesso ao ambiente de teste no proxy se houver exposição pela rede.

## Antes de publicar

1. Substitua, em todos os consumidores e ambientes, qualquer token que já tenha aparecido no Git. A remoção dos valores dos arquivos atuais não revoga tokens nem os remove de commits anteriores.
2. Mantenha os logs de acesso do Uvicorn desativados. No proxy, no balanceador e na observabilidade, omita a query string e o cabeçalho `Authorization`. A rota legada deve ficar em uma rede de teste restrita.
3. Se uma conta corporativa já tiver usado o serviço, envolva o TI para avaliar os logs históricos, invalidar o método de MFA possivelmente exposto e orientar o recadastro.
