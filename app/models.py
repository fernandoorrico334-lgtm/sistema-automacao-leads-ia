from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func

from app.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    whatsapp = Column(String(20), nullable=False)
    interesse = Column(String(255), nullable=False)

    status = Column(String(50), nullable=False, default="novo")
    mensagem_enviada = Column(Boolean, default=False)

    lead_score = Column(String(20), nullable=True)   # quente, morno, frio
    resumo_ia = Column(Text, nullable=True)
    mensagem_ia = Column(Text, nullable=True)

    observacao = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())