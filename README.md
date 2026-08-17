# Caderneta

Assistente de emissão de NFS-e para MEI. Não emite nota em nome do usuário, não guarda certificado digital: organiza clientes e serviços recorrentes, calcula o que falta pro teto anual e pra guia do DAS, e gera o rascunho pronto pra colar no Emissor Nacional de NFS-e (nfse.gov.br).

## Problema

Emitir NFS-e todo mês pra MEI é repetitivo: os mesmos clientes, os mesmos serviços, o mesmo código LC116, digitados de novo a cada competência. O Emissor Nacional já resolveu a parte de emitir a nota em si, de graça e sem sistema terceiro. O que falta é eliminar a repetição e dar visibilidade de quanto falta pro teto de faturamento e quando vence a próxima guia.

## O que o sistema faz

- Cadastro de clientes e serviços recorrentes (valor, código de serviço, dia do mês)
- Cálculo do faturamento acumulado no ano e do percentual do teto do MEI (R$ 81.000/ano, configurável por lei)
- Cálculo da próxima data de vencimento do DAS, ajustada pra dia útil
- Geração de rascunho de NFS-e no formato esperado pelo Emissor Nacional, pronto pra copiar e colar
- Lembretes automáticos por email: dia de emissão, proximidade do vencimento do DAS, aproximação do teto anual
- Dashboard com faturamento acumulado, barra de progresso do teto, próxima guia e status de emissão do mês

## O que o sistema não faz

- Não emite nota fiscal em nome do usuário
- Não armazena certificado digital (A1/A3) nem credencial gov.br
- Não substitui o Emissor Nacional, só reduz o trabalho manual de preencher tudo de novo

## Stack

- Backend: Python, FastAPI, SQLAlchemy, Alembic
- Banco: SQLite em desenvolvimento, Postgres em produção
- Agendamento: APScheduler
- Frontend: React, Tailwind

## Rodando localmente

```bash
# backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# frontend
cd frontend
npm install
npm run dev
```

Variáveis de ambiente principais:

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | string de conexão do banco (Postgres em produção) |
| `TETO_MEI_ANUAL` | teto de faturamento anual do MEI vigente |
| `VALOR_DAS_MEI` | valor da guia DAS vigente pra categoria de atividade |
| `SMTP_*` | credenciais do canal de email pros lembretes |

## Estrutura

```
app/
  models/         # Cliente, ServicoRecorrente, Nota, LembreteEnviado
  schemas/        # validação Pydantic
  routers/        # endpoints da API
  services/
    mei_rules.py    # teto, faturamento, data e valor do DAS
    nfse_draft.py    # geração do rascunho de nota
    reminders.py     # job diário de lembretes
frontend/
  src/
```

## Testes

```bash
pytest
```

Cobertura focada em `mei_rules.py`: virada de ano, competência em dezembro, faturamento cruzando 80% e 100% do teto.
