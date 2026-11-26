# BYTE CIN

Assistente acadêmico independente desenvolvido para estudantes do Centro de Informática da Universidade Federal de Pernambuco (CIn-UFPE), abrangendo Ciência da Computação, Engenharia da Computação, Sistemas de Informação e Inteligência Artificial.

O projeto busca centralizar informações acadêmicas e recursos compartilhados pela comunidade estudantil, facilitando o acesso a materiais, oportunidades e serviços pelo WhatsApp.

## Desenvolvimento

A arquitetura foi reformulada devido às dificuldades de portabilidade, manutenção e configuração do ambiente de execução. A estrutura atual utiliza Python, FastAPI e MySQL, com serviços organizados em containers Docker. A separação entre processamento, armazenamento e comunicação facilita a manutenção e futuras implantações.

## Tecnologias

- Python 3.12, FastAPI, SQLAlchemy e Alembic
- MySQL
- Docker e Docker Compose
- Selenium e Baileys
- HTTPX e Groq API
- Pytest

## Arquitetura

| Componente | Responsabilidade |
|---|---|
| API | Recebimento de requisições e gerenciamento dos recursos |
| Worker | Processamento assíncrono das mensagens |
| Database | Persistência dos dados e gerenciamento da fila |
| Gateway | Comunicação com o WhatsApp |

As mensagens são armazenadas em uma fila persistente no MySQL e processadas sequencialmente pelo worker, com até três tentativas. O uso do banco para gerenciamento da fila reduz a quantidade de serviços necessários nesta etapa.

## Funcionalidades

- Cadastro por número de telefone, curso e período.
- Consulta e compartilhamento de recursos acadêmicos.
- Avaliação e moderação de conteúdos.
- Estatísticas da comunidade.
- Preferências individuais e histórico recente de conversas.
- Sistema de experiência (XP) e personalização do tom das respostas.
- Curiosidades e desafios de tecnologia.

Os recursos enviados pelos estudantes passam por aprovação administrativa antes da publicação.

## Instalação

### Requisitos

Python 3.12, Docker Desktop, Docker Compose, Google Chrome e Git.

```bash
git clone https://github.com/rafael-smoura/whatsapp_automation_bot.git
cd whatsapp_automation_bot
```

Crie o arquivo de configuração no PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure as variáveis de ambiente conforme necessário e inicialize os serviços:

```bash
docker compose up -d --build
docker compose ps
```

A documentação da API está disponível em [localhost:8000/docs](http://localhost:8000/docs).

## Integração com o WhatsApp

A comunicação é organizada por adaptadores, permitindo alterar o provedor sem modificar a estrutura principal do backend.

### Selenium

Configure o `.env`:

```dotenv
WHATSAPP_PROVIDER=selenium
BYTE_API_URL=http://localhost:8000
```

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-selenium.txt
.\.venv\Scripts\python.exe gateway/selenium_client.py
```

A autenticação é realizada pelo WhatsApp Web, com sessão armazenada localmente. O adaptador processa a última mensagem de uma conversa não lida quando consegue identificar o telefone. Grupos e mídias não são suportados por este adaptador nesta etapa.

### Baileys

```dotenv
WHATSAPP_PROVIDER=baileys
```

```bash
docker compose --profile baileys up -d --build
docker compose logs -f gateway
```

### WhatsApp Cloud API

```dotenv
WHATSAPP_PROVIDER=meta
WHATSAPP_TOKEN=
WHATSAPP_PHONE_ID=
WHATSAPP_VERIFY_TOKEN=
WHATSAPP_APP_SECRET=
```

Configure o webhook HTTPS `/webhook`. Apenas um provedor deve permanecer ativo por vez. As integrações com o WhatsApp ainda estão em fase de validação.

## Processamento de linguagem natural

Para utilizar o Groq, configure:

```dotenv
AI_PROVIDER=groq
AI_API_KEY=
AI_MODEL=llama-3.3-70b-versatile
```

O modelo deve estar disponível na conta utilizada. O provedor xAI também pode ser selecionado com `AI_PROVIDER=xai`. Para executar sem chamadas externas, utilize `AI_PROVIDER=demo`.

Após modificar as variáveis de ambiente:

```bash
docker compose up -d --force-recreate api worker
```

## Recursos acadêmicos

- Provas e materiais de estudo.
- Grades curriculares, fluxogramas e cronogramas.
- Plataformas de programação.
- Ligas, comunidades, projetos e grupos de pesquisa.
- Sites desenvolvidos por estudantes.
- Recomendações de professores.
- Oportunidades acadêmicas e profissionais.
- Avisos e informações sobre o CIn.

Os conteúdos são moderados antes da publicação. Recomendações com pelo menos seis avaliações de usuários distintos e média inferior a três podem ser arquivadas. Os dados acadêmicos precisam ser cadastrados e verificados.

## Comandos

| Comando | Descrição |
|---|---|
| `/menu` | Menu de funcionalidades |
| `/enviar` | Compartilhar um recurso |
| `/avaliar` | Avaliar um recurso |
| `/xp` | Consultar experiência |
| `/comunidade` | Consultar estatísticas |
| `/formal` | Atendimento formal |
| `/resenha` | Atendimento descontraído |
| `/neutro` | Atendimento padrão |
| `/texto` | Preferência por texto |
| `/sem_audio` | Desativar preferência por áudio |
| `/random` | Consultar uma curiosidade |
| `/desafio` | Consultar um desafio |
| `/apoiar` | Informações de apoio ao projeto |

O módulo de curiosidades utiliza um catálogo local em `app/random_content.py`, sem chamadas ao provedor de linguagem natural.

## Banco de dados

O MySQL armazena perfis, preferências, recursos acadêmicos, avaliações, histórico e registros de processamento. As migrações são gerenciadas pelo Alembic.

| Parâmetro | Valor padrão |
|---|---|
| Host local | 127.0.0.1 |
| Porta | 3306 |
| Database | byte |
| Usuário | byte |

As credenciais são definidas no `.env`.

## Testes

```bash
pip install -r requirements.txt
python -m pytest
```

## Monitoramento

```bash
docker compose logs -f api worker
```

Para interromper a execução preservando os dados:

```bash
docker compose stop
```

## Implantação

A separação dos serviços permite a implantação em ambientes compatíveis com Docker, incluindo Railway e Render. O ambiente deve possuir MySQL persistente, um serviço para a API e outro para o worker. As migrações devem ser executadas antes do processamento das mensagens. Nesta etapa, o worker deve permanecer em uma única réplica.

## Estado do desenvolvimento

- [x] Estrutura do backend
- [x] Persistência com MySQL
- [x] Fila de processamento
- [x] Configuração com Docker
- [x] Integração com provedores de linguagem natural no código
- [x] Estrutura de cadastro e preferências
- [x] Sistema de avaliação de recursos
- [x] Sistema de experiência
- [ ] Validação completa dos gateways e das respostas externas
- [ ] Suporte a mídias
- [ ] Painel administrativo
- [ ] Sistema de conquistas
- [ ] Catálogo acadêmico completo
- [ ] Geração de QR Code Pix
- [ ] Exclusão integral de dados pessoais
- [ ] Segurança e monitoramento para produção

## Segurança e privacidade

Credenciais, chaves de API e sessões de autenticação devem permanecer fora do controle de versão. A API administrativa utiliza autenticação por token compartilhado e deve permanecer restrita durante o desenvolvimento. A implantação pública exige autenticação adequada, HTTPS, controle de requisições e políticas de tratamento de dados.

Os adaptadores não oficiais do WhatsApp estão sujeitos a alterações da plataforma e possíveis restrições de uso. A entrega de mensagens pode apresentar duplicações em caso de falha.

## Autor

**Rafael Silva Moura**

Engenharia da Computação — Universidade Federal de Pernambuco.

[GitHub](https://github.com/rafael-smoura)

---

BYTE CIN é uma iniciativa independente, sem vínculo institucional oficial com a UFPE ou com o Centro de Informática.
