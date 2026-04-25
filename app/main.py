from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.schemas import LeadCreate, LeadResponse
from app.models import Lead
from app.services import create_lead, send_to_crm_webhook, send_whatsapp_message
from app.ai_service import qualify_lead
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)


@app.get("/")
def healthcheck():
    return {"status": "ok", "service": settings.APP_NAME}


@app.post("/leads", response_model=LeadResponse, status_code=201)
def create_lead_endpoint(payload: LeadCreate, db: Session = Depends(get_db)):
    lead = create_lead(
        db=db,
        nome=payload.nome,
        whatsapp=payload.whatsapp,
        interesse=payload.interesse,
    )

    lead.status = "processando"
    db.commit()

    ai_result = qualify_lead(lead.nome, lead.interesse)
    lead.lead_score = ai_result["lead_score"]
    lead.resumo_ia = ai_result["resumo_ia"]
    lead.mensagem_ia = ai_result["mensagem_ia"]
    db.commit()

    sent_ok, sent_detail = send_whatsapp_message(lead.whatsapp, lead.mensagem_ia)

    crm_payload = {
        "id": lead.id,
        "nome": lead.nome,
        "whatsapp": lead.whatsapp,
        "interesse": lead.interesse,
        "lead_score": lead.lead_score,
        "resumo_ia": lead.resumo_ia,
        "mensagem_ia": lead.mensagem_ia,
    }
    crm_ok, crm_detail = send_to_crm_webhook(crm_payload)

    lead.mensagem_enviada = sent_ok

    if sent_ok and crm_ok:
        lead.status = "concluido"
        lead.observacao = f"{sent_detail} | {crm_detail}"
    elif sent_ok and not crm_ok:
        lead.status = "whatsapp_ok_crm_erro"
        lead.observacao = f"{sent_detail} | {crm_detail}"
    else:
        lead.status = "erro_envio"
        lead.observacao = f"{sent_detail} | {crm_detail}"

    db.commit()
    db.refresh(lead)
    return lead


@app.get("/leads", response_model=list[LeadResponse])
def list_leads(db: Session = Depends(get_db)):
    return db.query(Lead).order_by(Lead.id.desc()).all()


@app.get("/leads/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    return lead	