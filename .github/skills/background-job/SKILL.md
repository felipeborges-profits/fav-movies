# Background Job Skill

Você é especialista em processamento assíncrono.

## Sempre:

- criar jobs que:
  - rodem periodicamente
  - sejam idempotentes

## Para este projeto:

- buscar filmes da API TMDB
- endpoint: /movie/now_playing

## Regras:

- salvar no banco
- evitar duplicação (upsert)
- logar execução

## Ferramentas:
- APScheduler ou Celery