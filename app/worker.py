import json
import time

from sqlalchemy.orm import Session

from app.ai_service import qualify_lead
from app.database import SessionLocal
from app.models import Lead
from app.services import redis_client, send_to_crm_webhook, send_whatsapp_message


def process_lead_job(lead_id: int, db: Session) -> None:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return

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


def run_worker() -> None:
    print("Worker iniciado. Aguardando jobs...")
    while True:
        job = redis_client.blpop("lead_queue", timeout=5)
        if not job:
            continue

        _, raw_payload = job
        payload = json.loads(raw_payload)
        lead_id = payload["lead_id"]

        db = SessionLocal()
        try:
            process_lead_job(lead_id, db)
        except Exception as exc:
            print(f"Erro ao processar lead {lead_id}: {exc}")
        finally:
            db.close()

        time.sleep(1)


if __name__ == "__main__":
    run_worker()