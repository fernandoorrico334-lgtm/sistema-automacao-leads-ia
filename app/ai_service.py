from __future__ import annotations

from typing import Dict

from app.config import settings

if settings.ENABLE_REAL_AI:
    from openai import OpenAI
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
else:
    client = None


def qualify_lead(nome: str, interesse: str) -> Dict[str, str]:
    """
    Retorna:
    - lead_score
    - resumo_ia
    - mensagem_ia
    """

    if not settings.ENABLE_REAL_AI:
        interesse_lower = interesse.lower()

        if "urgente" in interesse_lower or "agora" in interesse_lower:
            score = "quente"
        elif "orçamento" in interesse_lower or "informações" in interesse_lower:
            score = "morno"
        else:
            score = "frio"

        return {
            "lead_score": score,
            "resumo_ia": f"Lead interessado em: {interesse}. Classificação inicial: {score}.",
            "mensagem_ia": (
                f"Olá, {nome}! Recebemos seu interesse em '{interesse}'. "
                "Nossa equipe vai te chamar em breve para entender melhor sua necessidade."
            ),
        }

    prompt = f"""
Você é um assistente comercial.
Analise o lead abaixo e retorne em JSON válido com as chaves:
lead_score, resumo_ia, mensagem_ia.

Critérios:
- lead_score deve ser apenas: quente, morno ou frio
- resumo_ia deve ser curto e objetivo
- mensagem_ia deve ser uma primeira mensagem profissional e amigável de WhatsApp

Dados do lead:
Nome: {nome}
Interesse: {interesse}
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.3,
        messages=[
            {"role": "system", "content": "Você é um qualificador de leads."},
            {"role": "user", "content": prompt},
        ],
    )

    content = response.choices[0].message.content

    # Para portfólio simples, vamos retornar texto bruto se necessário.
    # Em produção, o ideal seria parsear JSON com segurança.
    return {
        "lead_score": "morno",
        "resumo_ia": content[:300],
        "mensagem_ia": f"Olá, {nome}! Recebemos seu interesse e vamos falar com você em breve.",
    }