# Page Sentinel 🛡️

O **Page Sentinel** é um sistema robusto de monitoramento de mudanças em páginas web e APIs. Ele permite que usuários acompanhem alterações de conteúdo (texto visível) ou respostas brutas de APIs (JSON) com intervalos customizáveis, enviando notificações automáticas sempre que uma mudança é detectada.

## 🚀 Stack Técnica

O projeto segue padrões modernos de desenvolvimento Django, focando em manutenibilidade e escalabilidade.

- **Backend**: Python 3.12+, Django 5.x
- **API**: Django REST Framework (DRF)
- **Banco de Dados**: PostgreSQL 16+
- **Task Queue**: Celery + Redis
- **Infraestrutura**: Docker & Docker Compose
- **Qualidade**: Pytest, Ruff, Black, Isort
- **Frontend**: Django Templates + Vanilla CSS (visual premium)

---

## 🏛️ Arquitetura e Padrões

O projeto adota o **HackSoft Django Styleguide**, separando as responsabilidades em camadas claras:

- **Models**: Definição pura de dados e relações.
- **Services**: Toda a lógica de negócio e mutações de banco (ex: `create_monitor`, `run_check`).
- **Selectors**: Encapsulamento de queries de leitura e filtros complexos.
- **Tasks**: Orquestração assíncrona via Celery para verificações periódicas.
- **Scraper**: Motor baseado em `requests` e `BeautifulSoup` (preparado para expansão).

---

## 🛠️ Instalação e Setup

O desenvolvimento é totalmente baseado em Docker. Certifique-se de ter o **Docker Desktop** (com suporte a WSL2 se estiver no Windows) instalado.

### 1. Clonar e Iniciar

#### **No Linux / macOS / Windows (com Make/WSL2):**
```bash
git clone https://github.com/usuario/page-sentinel.git
cd page-sentinel
make dev
```

#### **No Windows (PowerShell - Sem Make):**
Se você não tem o `make` instalado, use os comandos nativos do Docker Compose:
```powershell
# Copiar o .env (equivalente ao make dev)
if (-not (Test-Path .env)) { Copy-Item .env.example .env }

# Subir os serviços
docker compose up --build
```

### 2. Configuração Inicial

| Tarefa | Comando (Make) | Comando Nativo (Windows/PowerShell) |
|---|---|---|
| **Migrations** | `make migrate` | `docker compose run --rm web python manage.py migrate` |
| **Superusuário** | `make createsuperuser` | `docker compose run --rm web python manage.py createsuperuser` |
| **Testes** | `make test` | `docker compose run --rm web pytest` |
| **Logs** | `make logs` | `docker compose logs -f web` |

---

## 📖 Makefile Cheatsheet (Linux/macOS/WSL2)

O `Makefile` centraliza os principais comandos do dia a dia:

| Comando | Descrição |
|---|---|
| `make dev` | Sobe o ambiente completo (Docker) |
| `make stop` | Para todos os containers |
| `make migrate` | Aplica as migrations |
| `make makemigrations` | Cria novas migrations baseadas nos models |
| `make test` | Roda a suíte de testes com relatório de cobertura |
| `make lint` | Executa ruff e black para garantir o estilo do código |
| `make shell` | Abre o Django Shell (shell_plus) no container |
| `make logs` | Exibe os logs do container web em tempo real |

---

## � Estrutura do Projeto

```text
page-sentinel/
├── apps/
│   ├── core/           # Utilidades base e templates globais
│   ├── monitors/       # Domínio principal (Monitors, Scraper, Changes)
│   ├── notifications/  # Sistema de alertas ao usuário
│   └── users/          # Autenticação e perfis customizados
├── config/             # Configurações do Django (base, dev, prod)
├── requirements/       # Dependências divididas por ambiente
├── static/             # Assets (CSS/JS/Imagens)
├── templates/          # Templates base e componentes
├── Makefile            # Automação de tarefas
└── docker-compose.yml  # Orquestração de serviços
```

---

## 🤖 Padrões de Agentes
Este projeto é desenvolvido com auxílio de agentes de IA seguindo os padrões documentados em:
- [Padrões de Desenvolvimento](.agents/00-dev-standards/DEV_STANDARDS.md)
- [Papel do Orchestrator](.agents/01-orchestrator/AGENT.md)
