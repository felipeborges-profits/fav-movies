# Projeto: Movie Repository (Now Playing)

## Objetivo
Sistema que:
- busca filmes em cartaz de API externa (TMDB)
- salva em banco PostgreSQL
- expõe API para frontend
- permite favoritar filmes

---

## Stack obrigatória

### Backend
- Python
- FastAPI
- SQLAlchemy (ORM)
- PostgreSQL
- Background worker (Celery ou APScheduler)

### Frontend
- React.js
- Axios
- Componentização simples

---

## Regras de arquitetura

### Backend
- seguir padrão:
  - Controller (API)
  - Service (regra de negócio)
  - Repository (acesso a dados)
- nunca colocar lógica no controller
- usar DTOs (Pydantic)
- código em inglês

---

### Banco de dados
- usar PostgreSQL
- tabelas principais:
  - movies
  - favorites

---

### Background job
- deve:
  - rodar periodicamente
  - buscar filmes "now playing"
  - atualizar banco (upsert)

---

### Frontend
- separar:
  - pages
  - components
  - services (API)
- permitir:
  - listar filmes
  - favoritar/desfavoritar

---

## Boas práticas
- código limpo e legível
- evitar duplicação
- criar funções pequenas
- sempre explicar decisões importantes

---

## Comportamento esperado do Copilot
- sempre gerar código completo
- criar arquivos quando necessário
- sugerir melhorias de arquitetura