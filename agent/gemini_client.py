"""Gemini API wrapper with graceful fallback."""

from __future__ import annotations

from dataclasses import dataclass

from app.config import settings


@dataclass(frozen=True)
class GeminiResult:
    text: str
    ok: bool
    error: str | None = None


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key if api_key is not None else settings.gemini_api_key
        self.model = model or settings.gemini_model

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        context: str | None = None,
    ) -> GeminiResult:
        if not self.api_key:
            return GeminiResult(
                text="Gemini não configurado. Defina GEMINI_API_KEY no arquivo .env para usar o modelo externo.",
                ok=False,
                error="missing_api_key",
            )

        try:
            from google import genai
            from google.genai import types
        except Exception as exc:
            return GeminiResult(
                text="SDK google-genai não está disponível. Instale as dependências com pip install -r requirements.txt.",
                ok=False,
                error=str(exc),
            )

        try:
            client = genai.Client(api_key=self.api_key)
            full_prompt = f"""
Contexto recuperado:
{context or "Nenhum contexto adicional recuperado."}

Solicitação:
{user_prompt}
""".strip()
            response = client.models.generate_content(
                model=self.model,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.25,
                ),
            )
            text = getattr(response, "text", None) or "Não foi possível obter texto da resposta do Gemini."
            return GeminiResult(text=text, ok=True)
        except Exception as exc:
            return GeminiResult(
                text=f"Falha ao chamar Gemini: {exc}",
                ok=False,
                error=str(exc),
            )


def generate_response(system_prompt: str, user_prompt: str, context: str | None = None) -> GeminiResult:
    return GeminiClient().generate_response(system_prompt, user_prompt, context)

