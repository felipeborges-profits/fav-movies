# Fav Movies API

Estrutura inicial de backend com FastAPI seguindo separacao por camadas:

- router/controller: recebe request e retorna response
- service: regras de negocio
- repository: acesso ao banco com SQLAlchemy
- unit of work: controle transacional (commit/rollback)
- schema: validacao e serializacao com Pydantic

## Estrutura

```text
app/
  api/
    router.py
    v1/
      movie_router.py
  core/
    config.py
  db/
    base.py
    session.py
    uow.py
  models/
    movie.py
  repositories/
    movie_repository.py
  schemas/
    movie.py
  services/
    movie_service.py
  main.py
```

## Requisitos

- Python 3.11+
- PostgreSQL

## Como executar

1. Criar e ativar virtualenv.
2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Criar arquivo `.env` com base no `.env.example`.
4. Garantir que o banco PostgreSQL exista.
5. Aplicar migracoes de banco com Alembic:

```bash
alembic upgrade head
```

6. Rodar a API:

```bash
uvicorn app.main:app --reload
```

## Testes de unidade

Rodar testes unitarios dos services:

```bash
pytest tests/services -q
```

## Endpoints iniciais

- `GET /health`
- `GET /api/v1/movies?skip=0&limit=20`
- `GET /api/v1/movies/{movie_id}`
- `POST /api/v1/movies`
- `DELETE /api/v1/movies/{movie_id}`

## Regras de negocio atuais

- conflito `409` para filme com mesma combinacao de `title + director + release_year`
- identidade de duplicidade normalizada por `trim` e comparacao case-insensitive para `title` e `director`
- validacoes de dominio no service para:
  - ano entre `1888` e `3000`
  - tamanho maximo de `title` (150) e `director` (120)
