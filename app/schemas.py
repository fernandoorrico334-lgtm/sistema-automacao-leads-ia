from pydantic import BaseModel, Field, field_validator
from typing import Optional


class LeadCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    whatsapp: str = Field(..., min_length=10, max_length=20)
    interesse: str = Field(..., min_length=2, max_length=255)

    @field_validator("nome", "interesse")
    @classmethod
    def clean_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("whatsapp")
    @classmethod
    def validate_whatsapp(cls, value: str) -> str:
        cleaned = "".join(ch for ch in value if ch.isdigit())
        if len(cleaned) < 10 or len(cleaned) > 13:
            raise ValueError("WhatsApp inválido.")
        return cleaned


class LeadResponse(BaseModel):
    id: int
    nome: str
    whatsapp: str
    interesse: str
    status: str
    mensagem_enviada: bool
    lead_score: Optional[str] = None
    resumo_ia: Optional[str] = None
    mensagem_ia: Optional[str] = None
    observacao: Optional[str] = None

    class Config:
        from_attributes = True