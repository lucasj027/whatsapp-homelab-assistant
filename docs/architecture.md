# Arquitetura

## Visão Geral

O WhatsApp HomeLab Assistant usa uma arquitetura em camadas para separar canal de entrada, orquestração, inteligência, ferramentas e integrações locais.

```mermaid
flowchart TD
    WhatsApp --> Evolution[Evolution API]
    Evolution --> N8N[n8n]
    N8N --> Agent[AI Agent]
    Agent --> OpenAI[OpenAI]
    Agent --> WebSearch[Web Search]
    Agent --> MCPCasa[MCP Casa]
    Agent --> MCPTickTick[MCP TickTick]
    MCPCasa --> HA[Home Assistant]
    MCPTickTick --> TickTick[TickTick]
    HA --> Casa[Dispositivos, TV, Alexa e sensores]
```

## Responsabilidades

WhatsApp é a interface conversacional. A Evolution API traduz eventos do WhatsApp para webhooks HTTP e envia respostas de volta.

n8n é o orquestrador. Ele recebe webhooks, valida o remetente, prepara o contexto, chama o agente, aciona workflows auxiliares e envia a resposta final.

O AI Agent interpreta linguagem natural, decide quando responder diretamente e quando usar ferramentas. Ele não precisa conhecer tokens, URLs internas ou detalhes de autenticação.

MCP Casa expõe ferramentas estáveis para a casa. Ele traduz comandos lógicos, como `quarto/luz_cama/desligar`, para chamadas REST do Home Assistant.

MCP TickTick ou uma integração equivalente gerencia tarefas. O agente pode consultar pendências, criar lembretes e organizar datas sem acoplar o workflow à API do provedor.

Home Assistant executa automações e mantém o estado real de dispositivos, sensores, TV e Alexa.

## Por Que n8n

n8n foi usado porque combina webhooks, integrações prontas, tratamento de erro e montagem visual de fluxos. Isso deixa o projeto fácil de ajustar sem recompilar todos os componentes.

## Por Que MCP

MCP separa as ferramentas da conversa. O agente recebe funções pequenas, documentadas e seguras, enquanto tokens e detalhes de API ficam no servidor da ferramenta.

## Linguagem Natural e Entity IDs

O usuário fala em nomes naturais: "luz da cama", "TV", "bateria". O MCP converte esses nomes para dispositivos lógicos e, só então, para `entity_id` do Home Assistant.

Essa separação reduz risco de alucinação, facilita troca de dispositivos e evita expor a topologia real da casa em prompts e documentação pública.

## Dispositivos Lógicos

O arquivo `mcp-casa/server.py` organiza dispositivos por cômodo e capacidades:

- `categoria`: luz, tomada ou equipamento.
- `desligar_global`: inclui o item em comandos como "desliga tudo".
- `permite_cor`: habilita alteração de cor.
- `permite_brilho`: habilita controle de brilho.
- `aliases`: nomes naturais aceitos.

## Memória

A memória deve ser tratada em n8n ou no provedor do agente. Informações sensíveis, como tokens, números pessoais e estados privados, não devem ser persistidas em logs públicos ou exemplos.

## Tratamento Final para WhatsApp

Depois da execução, o n8n deve transformar resultados técnicos em mensagens curtas e naturais. Erros também devem ser resumidos sem vazar endpoints internos ou tokens.

## Indicador Digitando

O indicador de "digitando..." pode rodar em workflow separado para manter o usuário informado durante chamadas lentas. Ele deve ter timeout para não ficar ativo se o fluxo principal falhar.

## Web Search

Web Search deve ser usado para perguntas sobre informações atuais. O resultado precisa ser resumido antes de voltar ao WhatsApp, evitando mensagens longas ou dados sem fonte.

## Segurança

A arquitetura espera validação do número autorizado antes de qualquer ação sensível. Segredos ficam em `.env` e credenciais do n8n, nunca em workflows exportados.

## Redução de Latência

- Agrupar comandos por domínio no Home Assistant.
- Usar respostas diretas quando nenhuma ferramenta é necessária.
- Manter o MCP Casa leve e local.
- Evitar chamadas redundantes de consulta antes de comandos determinísticos.
- Executar o indicador de "digitando..." em paralelo ao fluxo principal.
