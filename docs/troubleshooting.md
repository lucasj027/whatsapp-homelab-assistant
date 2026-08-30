# Troubleshooting

## MCP Não Conecta

Verifique se `mcp-casa` está rodando, se a porta `8001` está acessível e se o n8n usa a URL correta. Refaça o build se alterou dependências.

## Home Assistant Retorna Erro

Confirme `HA_URL`, `HA_TOKEN` e `entity_id`. Teste a entidade diretamente no painel Developer Tools do Home Assistant.

## Evolution API Retorna 401

Confira `EVOLUTION_API_KEY`, instância ativa e cabeçalhos configurados no n8n. Gere uma chave nova se houver dúvida.

## Webhook Não Registrado

Republique ou reative o workflow no n8n e atualize a URL de webhook na Evolution API.

## "No Prompt Specified"

O campo de texto do usuário provavelmente não chegou ao nó do agente. Revise o mapeamento do payload recebido pela Evolution API.

## Resposta Vazia

Verifique se o agente está retornando texto final e se o nó de envio para WhatsApp usa o campo correto.

## "Text Is Required"

O nó de envio da Evolution API recebeu texto vazio. Adicione fallback no n8n para erros e respostas sem conteúdo.

## Indicador "Digitando..." Não Para

Configure timeout no workflow do indicador e garanta que falhas do fluxo principal também chamem a etapa de parada.

## Resposta Lenta

Reduza chamadas de ferramentas, escolha um modelo mais rápido, agrupe ações no Home Assistant e mantenha MCP/n8n próximos da rede local.

## TickTick Não Autentica

Renove o token, revise callback/OAuth e confirme se as credenciais não foram removidas ao importar o workflow sanitizado.

## Web Search Retorna Dados Desatualizados

Use um provedor com recência, peça fontes ao agente e deixe claro no prompt quando a pergunta depende de data atual.

## Alexa Repetindo Mensagens

Verifique se o workflow não está recebendo eventos duplicados da Evolution API e se não há retentativa automática no n8n após sucesso parcial.
