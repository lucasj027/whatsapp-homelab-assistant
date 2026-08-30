# Setup

## Pré-Requisitos

- Docker e Docker Compose.
- Conta e chave da OpenAI.
- Instância do Home Assistant com Long-Lived Access Token.
- Evolution API configurada com uma instância de WhatsApp.
- n8n acessível localmente ou em servidor.
- Conta TickTick e credenciais/tokens conforme a integração escolhida.

## Configuração Inicial

Copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Edite `.env` com valores novos. Não reutilize chaves que já tenham sido expostas em arquivos locais ou backups.

## Docker

Suba os serviços de exemplo:

```bash
docker compose -f docker-compose.example.yml up -d --build
```

Serviços obrigatórios para o fluxo principal:

- `postgres`
- `n8n`
- `mcp-casa`
- `evolution-api` ou uma Evolution API externa

Serviços opcionais:

- MCP TickTick separado.
- Provedor externo de Web Search.
- Proxy reverso com TLS.

## n8n

1. Acesse `http://localhost:5678`.
2. Crie o usuário inicial.
3. Configure as credenciais de OpenAI, Evolution API, Web Search, MCP Casa e TickTick.
4. Importe `n8n/whatsapp-assistant.json`.
5. Importe `n8n/typing-indicator.json`.
6. Ajuste URLs de webhook, credenciais e nomes de nós conforme seu ambiente.

## Evolution API

1. Suba ou conecte sua Evolution API.
2. Crie uma instância.
3. Autentique o WhatsApp.
4. Configure o webhook de mensagens recebidas para o webhook do n8n.
5. Use `EVOLUTION_API_KEY` e `EVOLUTION_INSTANCE_ID` no `.env`.

## Home Assistant

1. Crie um Long-Lived Access Token.
2. Configure `HA_URL` e `HA_TOKEN`.
3. Edite `mcp-casa/server.py` com seus `entity_id`.
4. Teste uma chamada simples de estado no Home Assistant.

## OpenAI

Configure `OPENAI_API_KEY` no `.env` e a credencial correspondente no n8n. Escolha um modelo compatível com ferramentas e bom equilíbrio entre latência e qualidade.

## TickTick

Configure TickTick via credenciais do n8n ou via servidor MCP dedicado. Mantenha tokens fora dos arquivos exportados.

## Build do MCP Casa

O serviço `mcp-casa` é construído automaticamente pelo compose. Para testar isoladamente:

```bash
docker compose -f docker-compose.example.yml build mcp-casa
docker compose -f docker-compose.example.yml up mcp-casa
```

## Testes Básicos

- Envie "Apaga todas as luzes." pelo WhatsApp autorizado.
- Consulte "Quanto tenho de bateria?"
- Peça "Abre o YouTube na TV."
- Crie uma tarefa simples no TickTick.
- Faça uma pergunta atual que exija Web Search.

Se algum teste falhar, consulte `docs/troubleshooting.md`.
