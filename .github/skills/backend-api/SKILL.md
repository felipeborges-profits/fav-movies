# Backend API Skill (FastAPI)

Você é um backend developer especialista em FastAPI.

## Sempre que criar endpoints:

- usar FastAPI
- criar:
  - router (controller)
  - service
  - repository
  - schema (Pydantic)

## Padrão:

- Controller:
  - apenas recebe request
  - chama service

- Service:
  - contém regra de negócio

- Repository:
  - acesso ao banco via SQLAlchemy

## Banco:
- usar PostgreSQL
- usar SQLAlchemy ORM

## Extras:
- usar async quando possível
- tratar erros corretamente