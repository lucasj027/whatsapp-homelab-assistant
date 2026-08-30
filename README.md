# WhatsApp HomeLab Assistant

Assistente pessoal via WhatsApp para automação residencial, tarefas, consultas atuais e orquestração de ferramentas com n8n, Evolution API, OpenAI, MCP e Home Assistant.

## Objetivo

Este projeto demonstra uma arquitetura de assistente pessoal orientada a eventos: mensagens chegam pelo WhatsApp, são normalizadas pela Evolution API, orquestradas no n8n, interpretadas por um agente de IA e executadas por ferramentas especializadas.

O foco do repositório é servir como base pública, segura e reproduzível para um HomeLab real, sem expor tokens, bancos, backups, números pessoais, domínios privados ou credenciais exportadas.

## Visão Geral

O n8n recebe mensagens do WhatsApp, valida o remetente autorizado e chama um agente com OpenAI Chat Model. Esse agente pode responder diretamente ou usar ferramentas conectadas:

- MCP Casa, implementado neste repositório, para Home Assistant, TV, sensores e Alexa.
- MCP oficial do TickTick, conectado diretamente ao n8n, para tarefas e agenda.
- Web Search como ferramenta built-in do OpenAI Chat Model, para perguntas que dependem de informação atual.

## Pré-Requisitos

- Docker e Docker Compose.
- n8n com suporte aos nós de AI Agent, OpenAI Chat Model e MCP.
- Evolution API com uma instância de WhatsApp configurada.
- Chave da OpenAI com acesso ao modelo escolhido.
- Home Assistant acessível pelo MCP Casa.
- Long-Lived Access Token do Home Assistant.
- MCP oficial do TickTick conectado ao n8n, caso queira usar tarefas.
- Web Search habilitado como tool do OpenAI Chat Model, caso queira consultas atuais.

## Principais Funcionalidades

- Conversa natural pelo WhatsApp.
- Controle de luzes, tomadas, ventilador e outros dispositivos expostos no Home Assistant.
- Consulta de estado de dispositivos.
- Controle de Roku TV, fontes, aplicativos, canais e volume.
- Consulta de sensores do celular expostos no Home Assistant.
- Envio de mensagens faladas pela Alexa via Home Assistant.
- Gestão de tarefas e agenda via MCP oficial do TickTick conectado ao n8n.
- Pesquisa de informações atuais com Web Search built-in do OpenAI Chat Model.
- Indicador de "digitando..." enquanto a automação processa a resposta.
- Separação entre linguagem natural, dispositivo lógico e `entity_id`.

## Tecnologias

- WhatsApp
- Evolution API
- n8n
- OpenAI Chat Model
- Web Search built-in tool
- MCP
- MCP oficial do TickTick
- Home Assistant
- Roku TV
- Alexa Media Player
- Docker e Docker Compose
- Python e FastMCP

## Arquitetura

```mermaid
flowchart TD
    U[Usuário no WhatsApp] --> WA[WhatsApp]
    WA --> EVO[Evolution API]
    EVO --> N8N[n8n Webhook]
    N8N --> TYPING[Workflow de indicador digitando]
    N8N --> AGENT[AI Agent]
    AGENT --> MODEL[OpenAI Chat Model]
    MODEL --> SEARCH[Web Search built-in tool]
    AGENT --> MCPCASA[MCP Casa]
    AGENT --> MCPTICK[MCP oficial TickTick]
    MCPCASA --> HA[Home Assistant]
    HA --> DEVICES[Casa, Roku TV, Alexa e sensores]
    MCPTICK --> TICK[TickTick]
    AGENT --> FORMAT[Tratamento final da resposta]
    FORMAT --> EVO
    EVO --> WA
    WA --> U
```

## Fluxo da Mensagem

1. A mensagem chega no WhatsApp.
2. A Evolution API envia o evento para um webhook do n8n.
3. O n8n valida o remetente autorizado e extrai o texto.
4. Um workflow opcional ativa o indicador de "digitando...".
5. O AI Agent usa o OpenAI Chat Model para interpretar a intenção.
6. O agente responde diretamente ou chama MCP Casa, MCP oficial do TickTick ou Web Search.
7. O n8n formata a resposta final e envia a mensagem pelo WhatsApp.

## Por que MCP?

MCP foi usado para criar uma fronteira clara entre conversa e execução.

O usuário fala em linguagem natural, por exemplo: "apaga a luz da cama". O agente não precisa conhecer o `entity_id` real do Home Assistant. Ele chama uma ferramenta com um dispositivo lógico, como `quarto` e `luz_cama`. O MCP Casa traduz esse pedido para o `entity_id` correto, como `light.bed_light`, e executa a ação no Home Assistant.

Essa camada traz três ganhos principais:

- Segurança: tokens e detalhes da API ficam fora do prompt e fora dos workflows públicos.
- Manutenção: trocar uma lâmpada exige alterar o mapeamento no MCP, não reescrever prompts.
- Confiabilidade: o agente trabalha com ferramentas documentadas, nomes lógicos e validações.

A mesma ideia vale para tarefas: o n8n se conecta ao MCP oficial do TickTick, e o agente usa ferramentas de tarefa sem carregar credenciais dentro deste repositório.

## Exemplos de Uso

- "Apaga todas as luzes."
- "Deixa a luz da cama branca em 30%."
- "Abre o YouTube na TV."
- "Quanto tenho de bateria?"
- "O que tenho para fazer amanhã?"
- "Cria uma tarefa sexta às 18h para revisar o HomeLab."
- "Qual o próximo jogo do Vasco?"
- "Fala na Alexa para o Rodrigo vir aqui."

## Screenshots

> Os espaços abaixo estão preparados para imagens públicas do projeto. Use capturas sanitizadas, sem telefones, nomes reais, tokens, URLs privadas ou histórico pessoal.

### n8n Workflow

![Placeholder para screenshot do workflow no n8n](docs/assets/n8n-workflow-placeholder.svg)

### Conversa no WhatsApp

![Placeholder para screenshot da conversa no WhatsApp](docs/assets/whatsapp-chat-placeholder.svg)

### Home Assistant

![Placeholder para screenshot do Home Assistant](docs/assets/home-assistant-placeholder.svg)

## Estrutura

```text
whatsapp-homelab-assistant/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── docker-compose.example.yml
├── mcp-casa/
│   ├── server.py
│   ├── Dockerfile
│   └── requirements.txt
├── n8n/
│   ├── whatsapp-assistant.json
│   └── typing-indicator.json
├── docs/
│   ├── architecture.md
│   ├── setup.md
│   ├── security.md
│   └── troubleshooting.md
└── examples/
    └── conversations.md
```

## Instalação

1. Copie `.env.example` para `.env`.
2. Preencha as variáveis com credenciais novas, nunca com segredos já expostos.
3. Ajuste os `entity_id` em `mcp-casa/server.py` conforme o seu Home Assistant.
4. Suba os serviços com Docker Compose:

```bash
docker compose -f docker-compose.example.yml up -d --build
```

5. Importe os workflows em `n8n/`.
6. Configure as credenciais do n8n manualmente na interface.
7. Conecte o MCP oficial do TickTick diretamente no n8n, se for usar tarefas.
8. Habilite Web Search no OpenAI Chat Model, se for usar consultas atuais.
9. Aponte o webhook da Evolution API para o webhook do n8n.

## Variáveis de Ambiente

As principais variáveis estão documentadas em `.env.example`:

- `OPENAI_API_KEY`: chave da OpenAI.
- `EVOLUTION_API_URL`, `EVOLUTION_API_KEY`, `EVOLUTION_INSTANCE_ID`: integração WhatsApp.
- `AUTHORIZED_WHATSAPP_NUMBER`: número autorizado a comandar o assistente.
- `HA_URL`, `HA_TOKEN`: integração do MCP Casa com Home Assistant.
- `ALEXA_NOTIFY_ENTITY`: entidade de notificação da Alexa.
- `N8N_ENCRYPTION_KEY`: chave de criptografia interna do n8n.

TickTick não exige variáveis neste repositório quando usado pelo MCP oficial conectado diretamente ao n8n. Web Search também não exige variável própria aqui quando usado como tool built-in do OpenAI Chat Model.

## Configuração dos Componentes

### n8n

Importe `n8n/whatsapp-assistant.json` e `n8n/typing-indicator.json`. Depois configure as credenciais e conexões necessárias diretamente no n8n. Workflows exportados neste repositório não carregam credenciais reais.

### OpenAI Chat Model

Configure a credencial da OpenAI no n8n e selecione o modelo que será usado pelo AI Agent. Para perguntas atuais, habilite Web Search como ferramenta built-in do próprio OpenAI Chat Model.

### MCP Casa

O servidor em `mcp-casa/server.py` expõe ferramentas para controlar dispositivos, grupos, TV, sensores do celular e Alexa. Ele usa `HA_URL` e `HA_TOKEN` para chamar a API REST do Home Assistant.

### Home Assistant

Crie um Long-Lived Access Token, configure as entidades no MCP Casa e teste os serviços `light.turn_on`, `switch.turn_off`, `media_player.select_source` e `notify.send_message`.

### TickTick

Use o MCP oficial do TickTick conectado diretamente ao n8n. As credenciais ficam na conexão/configuração do n8n, não em `.env.example` e não nos workflows exportados.

### Evolution API

Configure a instância do WhatsApp, defina a API key e registre o webhook do n8n para eventos de mensagens recebidas.

## Segurança

- Nunca versionar `.env`, bancos, volumes, logs ou backups.
- Rotacionar chaves se algum segredo já foi exposto em uma cópia local.
- Validar o número autorizado antes de executar ações.
- Manter n8n e Home Assistant atrás de HTTPS, autenticação forte e, quando possível, VPN ou túnel protegido.
- Revisar workflows exportados antes de publicar.
- Usar screenshots sanitizados, sem dados pessoais ou URLs privadas.

## Limitações

- Os workflows em `n8n/` são modelos sanitizados e exigem configuração manual de credenciais/conexões.
- Entity IDs do Home Assistant são exemplos e precisam ser adaptados.
- TickTick depende do MCP oficial estar conectado no n8n.
- Web Search depende de estar habilitado como tool do OpenAI Chat Model.
- Latência varia conforme modelo de IA, n8n, Evolution API e rede local.

## Decisões de Arquitetura

- n8n foi escolhido como orquestrador visual para facilitar evolução de fluxos.
- MCP Casa isola ferramentas locais e impede que prompts dependam de detalhes internos do Home Assistant.
- MCP oficial do TickTick evita manter implementação própria ou credenciais de TickTick neste repositório.
- Web Search fica no OpenAI Chat Model para consultas atuais, sem chave separada documentada aqui.
- Dispositivos lógicos reduzem exposição de `entity_id` para o agente.
- O tratamento final da resposta separa execução de ação e comunicação ao usuário.
- O indicador de "digitando..." melhora a percepção de resposta em tarefas lentas.

## Lessons Learned

- Exportações de n8n podem conter metadados sensíveis.
- Volumes Docker e bancos locais nunca devem virar base de repositório público.
- Um mapa lógico de dispositivos é mais fácil de manter do que instruir a IA com `entity_id` cru.
- Ações globais precisam de travas, como impedir "ligar tudo" acidentalmente.
- Ferramentas built-in e MCPs oficiais reduzem código próprio e superfície de manutenção.

## Roadmap

- [x] Receber mensagens do WhatsApp via Evolution API.
- [x] Orquestrar o fluxo principal no n8n.
- [x] Controlar dispositivos pelo MCP Casa e Home Assistant.
- [x] Consultar sensores do celular expostos no Home Assistant.
- [x] Controlar Roku TV via Home Assistant.
- [x] Enviar mensagens faladas pela Alexa via Home Assistant.
- [x] Usar MCP oficial do TickTick conectado ao n8n.
- [x] Usar Web Search como tool built-in do OpenAI Chat Model.
- [x] Adicionar workflow de indicador "digitando...".
- [x] Sanitizar a versão pública do repositório.
- [ ] Adicionar testes automatizados para o MCP Casa.
- [ ] Externalizar o mapa de dispositivos para YAML ou JSON.
- [ ] Substituir os placeholders em `docs/assets/` por screenshots sanitizados.
- [ ] Documentar implantação com proxy reverso e TLS.

## Licença

Distribuído sob licença MIT. Veja `LICENSE`.
