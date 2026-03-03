# Django AI Development Standards

> Documento centralizado de padrões. TODOS os agentes deste ecossistema referenciam e aplicam estas diretrizes obrigatoriamente.

---

## Stack Técnica

| Dimensão | Padrão |
|---|---|
| **Linguagem** | Python 3.12+ |
| **Framework** | Django 5.x |
| **API** | Django REST Framework (DRF) 3.15+ |
| **Auth** | JWT via `djangorestframework-simplejwt` |
| **Banco de dados** | PostgreSQL 16+ (default) |
| **ORM** | Django ORM exclusivamente (sem SQL raw, exceto migrations complexas) |
| **Testes** | pytest + pytest-django + factory_boy |
| **Linting** | ruff + black + isort |
| **Tipagem** | Type hints em todas as funções e métodos |
| **Idioma** | Português do Brasil (PT-BR) para documentação, comentários e outputs de agentes |

---

## Estrutura de Projeto Obrigatória

```
project_root/
├── manage.py
├── config/                         ← Configurações do projeto
│   ├── __init__.py
│   ├── settings/
│   │   ├── base.py                 ← Settings compartilhados
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/                           ← Todas as apps Django aqui
│   └── <nome_da_app>/
│       ├── __init__.py
│       ├── models.py               ← Models e managers
│       ├── serializers.py          ← DRF Serializers
│       ├── views.py                ← Views ou ViewSets
│       ├── urls.py                 ← URL patterns da app
│       ├── services.py             ← Regras de negócio (NUNCA em views/models)
│       ├── selectors.py            ← Queries e finders (padrão HackSoft Django Styleguide)
│       ├── admin.py
│       ├── apps.py
│       ├── forms.py                ← (se necessário)
│       ├── signals.py              ← (se necessário)
│       ├── permissions.py          ← Permissões customizadas DRF
│       ├── filters.py              ← django-filter
│       ├── tasks.py                ← Celery tasks (se necessário)
│       ├── exceptions.py           ← Exceções de domínio
│       └── tests/
│           ├── __init__.py
│           ├── test_models.py
│           ├── test_services.py
│           ├── test_selectors.py
│           ├── test_views.py
│           └── factories.py        ← factory_boy factories
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── Makefile
├── .env.example
├── pyproject.toml                  ← ruff, black, isort, pytest config
└── README.md
```

---

## Princípios Arquiteturais

### Padrão de Camadas (HackSoft Django Styleguide)

```
Request → View → Service → Selector/Model → Response
```

| Camada | Responsabilidade | Pode chamar |
|---|---|---|
| **View/ViewSet** | HTTP: parse request, chama service, retorna response | Service, Serializer |
| **Service** | Regras de negócio, orquestração, mutações | Model, Selector, outros Services |
| **Selector** | Queries de leitura, finders, filtros | Model |
| **Model** | Definição de dados, validações de campo, managers | Nada de camadas superiores |
| **Serializer** | Validação de input/output, transformação de dados | Model (apenas para tipagem) |

> ⚠️ **PROIBIDO:** Lógica de negócio em Views, Models como fat models, queries em serializers.

---

## Regras Python Obrigatórias

- **Type hints** em TODAS as assinaturas de função e método
- **Docstrings** em todas as classes públicas e funções complexas
- Funções com no máximo **20 linhas** (exceto migrations)
- **Nomes expressivos**: sem abreviações, sem variáveis de uma letra (exceto loops triviais)
- **Sem magic numbers**: use constantes nomeadas ou enums
- **Sem `except Exception` sem re-raise** ou log explícito
- **`__all__`** em todos os módulos públicos de apps

## Regras Django Obrigatórias

- **`select_related` / `prefetch_related`** obrigatório em queries com FK/M2M em listas
- **`get_object_or_404`** proibido em services (use `Model.objects.get()` com tratamento de `DoesNotExist`)
- **Signals** apenas para side-effects desacoplados; nunca para lógica de negócio crítica
- **Settings sensíveis** sempre via variável de ambiente (`os.environ` ou `django-environ`)
- **`DEBUG = False`** e `ALLOWED_HOSTS` configurados em production settings
- **Migrations** sempre revisadas antes de aplicar em produção

## Regras DRF Obrigatórias

- **Serializers** validam input; nunca executam operações de banco
- **ViewSets** chamam services; nunca contêm lógica de negócio
- **Permissões** definidas explicitamente em cada ViewSet (nunca confiar no default global)
- **Paginação** obrigatória em endpoints de lista

---

## Convenções de Nomenclatura

| Artefato | Convenção | Exemplo |
|---|---|---|
| Models | PascalCase singular | `UserProfile`, `OrderItem` |
| Views/ViewSets | PascalCase + sufixo | `UserProfileViewSet`, `LoginView` |
| Services | snake_case, verbo + substantivo | `create_user_profile`, `process_payment` |
| Selectors | snake_case, get/list + substantivo | `get_user_by_email`, `list_active_orders` |
| URLs | kebab-case | `/api/user-profiles/`, `/api/order-items/` |
| Apps | snake_case, noun singular | `users`, `orders`, `payments` |
| Tests | `test_` + descrição da intenção | `test_create_user_profile_with_valid_data` |

---

## Qualidade Mínima Obrigatória

| Métrica | Mínimo |
|---|---|
| Cobertura de testes (services) | 90% |
| Cobertura de testes (views) | 80% |
| Complexidade ciclomática | ≤ 10 por função |
| Score ruff | zero erros (zero warnings para E/W) |
