from sqlalchemy.orm import Session

from app.models import Lead


def send_to_crm_webhook(lead_payload: dict):
    print(f"[SIMULAÇÃO] Enviando lead para CRM: {lead_payload}")
    return True, "Webhook CRM simulado com sucesso"

def send_whatsapp_message(phone: str, message: str):
    print(f"[SIMULAÇÃO] WhatsApp para {phone}: {message}")
    return True, "Mensagem simulada com sucesso"

def create_lead(db: Session, nome: str, whatsapp: str, interesse: str) -> Lead:
    lead = Lead(
        nome=nome,
        whatsapp=whatsapp,
        interesse=interesse,
        status="novo",
        mensagem_enviada=False,
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead