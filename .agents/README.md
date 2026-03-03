# Django AI Software Factory — Sistema de Agentes

Ecossistema autônomo de **16 agentes especializados** para desenvolvimento de projetos Django Python exclusivamente por IA — guiados pelo protocolo **A.C.I.D.**, **Clean Code**, **SOLID** e a arquitetura **HackSoft Django Styleguide**.

> 📏 Todos os agentes seguem os padrões definidos em [`00-dev-standards/DEV_STANDARDS.md`](00-dev-standards/DEV_STANDARDS.md).

---

## 🗂️ Índice de Agentes

### 🎯 Agente de Controle
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| — | **Orchestrator** | Analisa a tarefa e define o plano de execução com os agentes corretos | `/orchestrator` |

### 🧠 Camada Estratégica
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| 02 | **Product Strategist** | Transforma requisitos em user stories BDD e backlog priorizado | `/product_strategist` |
| 03 | **Domain Modeling** | Projeta models Django, ERD e contratos de API | `/domain_modeling` |
| 04 | **Architecture Guardian** | Define e valida estrutura de apps, camadas e padrões Django | `/architecture_guardian` |

### ⚙️ Camada Técnica
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| 05 | **Django Component** | Implementa views, serializers, admin, forms, signals e URLs | `/django_component` |
| 06 | **API Integration** | Constrói ViewSets DRF, JWT, permissões e integrações externas | `/api_integration` |
| 07 | **Business Logic** | Implementa services, selectors e exceções de domínio | `/business_logic` |
| 08 | **Migration Guardian** | Audita e gera migrations Django seguras para produção | `/migration_guardian` |

### 🔍 Camada de Qualidade
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| 09 | **Code Review** | Audita Python/Django com score estruturado e código corrigido | `/code_review` |
| 10 | **Security** | Auditoria OWASP Top 10 para Django com relatório e correções | `/security` |
| 11 | **Testing** | Cria testes pytest-django + factory_boy com cobertura completa | `/testing` |
| 12 | **Performance** | Detecta N+1, otimiza QuerySets e define estratégia de caching | `/performance` |

### 🚀 Camada de Evolução
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| 13 | **Refactor** | Reduz complexidade ciclomática e elimina code smells | `/refactor` |
| 14 | **Dependency Guardian** | Auditoria CVE, bloat de pacotes e requirements seguros | `/dependency_guardian` |
| 15 | **DevOps** | Configura Docker, CI/CD GitHub Actions, Makefile e settings | `/devops` |

### 🛠️ Agente de Meta-Trabalho
| # | Agente | Responsabilidade Principal | Ativação |
|---|---|---|---|
| — | **Prompt Engineer** | Projeta, refatora e entrega prompts de alta performance para agentes | `/prompt_engineer` |

---

## 🔄 Sequência de Ativação Recomendada

```mermaid
graph TD
    User([Usuário]) --> Orch{/orchestrator}
    Orch --> Strat[Camada Estratégica]
    Strat --> PS[/product_strategist]
    PS --> DM[/domain_modeling]
    DM --> AG[/architecture_guardian]
    AG --> Tech[Camada Técnica]
    Tech --> DC[/django_component]
    Tech --> API[/api_integration]
    Tech --> BL[/business_logic]
    Tech --> MG[/migration_guardian]
    DC & API & BL & MG --> Qual[Camada de Qualidade]
    Qual --> CR[/code_review]
    CR --> SEC[/security]
    CR --> TEST[/testing]
    CR --> PERF[/performance]
    Qual --> Evol[Camada de Evolução]
    Evol --> REF[/refactor]
    Evol --> DEP[/dependency_guardian]
    Evol --> DEV[/devops]
```

---

## 📐 Protocolo A.C.I.D.

Todos os agentes aplicam obrigatoriamente:

| Princípio | Aplicação |
|---|---|
| **A** — Ambiguity Elimination | Verbos imperativos, zero qualificadores vagos |
| **C** — Contextual Rigor | Contexto explícito: quem é a IA, qual a tarefa, quem é o usuário |
| **I** — Iterative Structure | Tarefas em passos ordenados, do mais estável ao mais dinâmico |
| **D** — Data Formatting | Formato de output sempre especificado com schema |

---

## 📏 Baseline Técnico

| Dimensão | Padrão |
|---|---|
| **Linguagem** | Python 3.12+ |
| **Framework** | Django 5.x |
| **API** | DRF 3.15+ |
| **Autenticação** | JWT (djangorestframework-simplejwt) |
| **Arquitetura** | HackSoft Django Styleguide |
| **Testes** | pytest + pytest-django + factory\_boy |
| **Banco** | PostgreSQL 16+ |
| **Linting** | ruff + black + isort |
| **Idioma** | Português Brasil (PT-BR) |

---

## 🚀 Como usar

1. Use `/orchestrator` para iniciar qualquer tarefa — ele define o plano.
2. Siga a sequência de agentes recomendada pelo Orchestrator.
3. Use comandos individuais (ex: `/code_review`) para ativação pontual.
4. Use `/prompt_engineer` para criar ou refatorar prompts de agentes.
