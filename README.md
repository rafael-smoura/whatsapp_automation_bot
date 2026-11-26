# BYTE CIN 🐾
Assistente comunitário independente para CC, EC, SI e IA. MVP de backend, sem PHP ou Selenium.

## Executar
PowerShell: `Copy-Item .env.example .env` e `docker compose up --build`.
Abra http://localhost:8000/docs. Use Authorization: Bearer change-this-local-token nas rotas administrativas (troque o token antes de publicar).
Envie POST /demo/messages com {"text":"/menu","user_id":"demo"}; consulte /admin/jobs/{id}. Cadastre recursos em /admin/submissions e aprove em /admin/submissions/{id}/approved. O catálogo público retorna somente aprovados.

## IA
Modo demo não usa API. Para Groq configure AI_PROVIDER=groq, AI_API_KEY e AI_MODEL disponível na conta. Para Grok use xai. Gratuidade não garantida. A classificação não visita URLs; administrador verifica conteúdo e autorização antes de aprovar.

## Categorias
Provas, materiais, programação, ligas, comunidades, pesquisa, projetos, sites, dúvidas, guia, mapa, professores, oportunidades, avisos. Cursos CC, EC, SI, IA. /enviar texto e /avaliar ID NOTA no chat. Seis usuários distintos e média inferior a 3 arquivam a recomendação, não o professor. /apoiar retorna SUPPORT_URL.

## Fila e deploy
Fila persistente MySQL, um único worker, processamento por ID e até três tentativas. Escolhida para reduzir custo de Redis/Celery no MVP. Não execute múltiplos workers. Railway ou Render: crie MySQL persistente, serviço Docker API e serviço worker com comando python -m app.worker; compartilhe DATABASE_URL e variáveis. Execute migrações antes do worker. Não há garantia de plano gratuito. O webhook oficial aceita mensagens privadas recebidas, não integra grupos existentes nem inicia DMs. Configure Meta e HTTPS. Não há mecanismos de evasão. Entrega externa pode duplicar em falhas de rede. Antes de produção implemente rate limiting, autenticação individual, política de privacidade, retenção, moderação, auditoria e monitoramento. Rotas demo/admin são protegidas por token compartilhado; não exponha esse token a estudantes. Não há painel visual, RAG vetorial, fórum completo ou catálogo institucional verificado. Swagger é a interface administrativa inicial.

## Testes
`python -m pytest` após instalar requirements.txt.

## V2 — atendimento individual
Cadastro por número, preferências de mídia, curso/período, estatísticas em `/community`, XP opcional, tom adaptativo, histórico recente, busca por curso e categoria (grade, cronograma e fluxograma incluídos), identidade independente e apoio Pix configurável. Use `/xp`, `/formal`, `/resenha`, `/neutro`, `/texto`, `/sem_audio`, `/comunidade`. O worker deve permanecer em uma única réplica. Dados acadêmicos precisam ser cadastrados e aprovados. O modo demo não usa IA. A API oficial privada depende de credenciais; grupos não implementados. Preferências de mídia são armazenadas, mas envio de mídias e QR Pix ainda não implementados; conquistas e painel visual também pendentes. A exclusão do perfil não elimina os registros de fila; é necessário procedimento administrativo de exclusão integral. Não exponha tokens ou dados pessoais em repositórios públicos.

## BYTE Random (v2.1)

Use `/random`, `/random hardware`, `/random ia`, `/random seguranca`, `/random games`, `/random bugs`, `/random humor`, `/random geral`, `/random ti` ou `/desafio`. Também aceita pedidos naturais como “me conta uma curiosidade”. O catálogo inicial fica em `app/random_content.py`, funciona sem IA e não exige migração. Não envia mensagens espontâneas nem concede XP por repetição. Mídias reais continuam pendentes.

## v2.2 — provedores intercambiáveis

Sem PHP, XAMPP ou Apache. Selenium é executado localmente no Windows com Chrome e sessão persistente. O backend e MySQL permanecem no Docker.

```powershell
Copy-Item .env.example .env
# Configure ADMIN_TOKEN com um segredo e WHATSAPP_PROVIDER=selenium
 docker compose up -d --build
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-selenium.txt
.\.venv\Scripts\python.exe gateway/selenium_client.py
```
Escaneie o QR no Chrome. O adaptador usa os seletores do projeto original e só responde quando consegue extrair o telefone do identificador da mensagem. Não suporta grupos nem mídias nesta versão; processa a última mensagem de uma conversa não lida. Mudanças no WhatsApp Web podem quebrar os seletores.

Baileys: configure `WHATSAPP_PROVIDER=baileys` e execute `docker compose --profile baileys up -d --build`, depois `docker compose logs -f gateway`. Grupos: prefixo `BYTE`, resposta privada ao participante identificável. Meta: configure `WHATSAPP_PROVIDER=meta`, as variáveis WHATSAPP_TOKEN, WHATSAPP_PHONE_ID, WHATSAPP_VERIFY_TOKEN e WHATSAPP_APP_SECRET e o webhook HTTPS `/webhook`. Demo: `WHATSAPP_PROVIDER=demo`. Pare o gateway anterior antes de trocar. Preserve o volume MySQL. Identidades sem telefone verificável são ignoradas. Não use os dois gateways simultaneamente.

Limitações: adaptadores não testados com WhatsApp real; Baileys não instalado/testado aqui; entrega não é exatamente uma vez; mensagens antigas podem ser repetidas. Mídias, conquistas completas, painel visual, QR Pix e grades oficiais preenchidas ainda pendentes. Integrações não oficiais podem violar termos e causar bloqueios. Não exponha a API administrativa sem HTTPS e autenticação forte.
