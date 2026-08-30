# Segurança

## Secrets

Segredos devem ficar em `.env`, no cofre de credenciais do n8n ou no provedor de deploy. Nunca publique tokens em README, workflows, compose real, logs ou backups.

## Arquivos `.env`

`.env` e variantes locais estão no `.gitignore`. Publique apenas `.env.example`, com placeholders claros e sem valores reais.

## Tokens

Rotacione imediatamente qualquer chave que já tenha aparecido em arquivos de produção, backups ou logs. Isso inclui:

- OpenAI API keys.
- Home Assistant Long-Lived Access Tokens.
- Evolution API keys.
- TickTick access tokens.
- Senhas de banco.
- `N8N_ENCRYPTION_KEY`.

## Número Autorizado

Antes de executar ações, o workflow deve validar `AUTHORIZED_WHATSAPP_NUMBER`. Mensagens de números não autorizados devem ser ignoradas ou receber resposta neutra.

## Workflows Exportados

Revise JSONs do n8n antes de publicar. Remova:

- IDs de credenciais.
- Webhook IDs privados.
- Domínios pessoais.
- Telefones reais.
- Instance IDs.
- Dados de execução.
- Metadados que revelem o ambiente.

## Bancos e Volumes

Nunca versionar `data/`, `postgres/`, `sqlserver/`, dumps, `.bak`, SQLite, logs do n8n ou arquivos de crash. Esses arquivos podem conter credenciais, mensagens, histórico de execuções e dados pessoais.

## Exposição do n8n

Use HTTPS, autenticação forte, atualização frequente e, se possível, restrição por VPN, tunnel protegido ou firewall. Não exponha o editor sem autenticação.

## Exposição do Home Assistant

Evite expor diretamente o Home Assistant à internet. Se necessário, use HTTPS, MFA, tokens com rotação e permissões mínimas.

## Princípio de Menor Privilégio

Use tokens específicos por serviço, com o menor escopo possível. Separe credenciais de desenvolvimento e produção.
