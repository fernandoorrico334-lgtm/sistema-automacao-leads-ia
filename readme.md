# Sistema de Automacao de Leads com IA

API em FastAPI para capturar leads, qualificar com IA e acionar canais externos como WhatsApp e CRM.

## Funcionalidades

- Cadastro e consulta de leads.
- Qualificacao automatica com IA opcional.
- Integracao preparada para WhatsApp.
- Webhook preparado para CRM.
- Worker separado para rotinas assincronas.

## Tecnologias

- Python
- FastAPI
- SQLAlchemy
- Redis
- OpenAI API opcional

## Como rodar

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

Por padrao, as integracoes reais ficam desligadas. Preencha o `.env` e altere as flags `ENABLE_REAL_*` apenas quando for usar servicos reais.
