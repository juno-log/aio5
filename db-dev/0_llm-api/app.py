"""LLM 호출을 FastAPI로 감싸기.

노트북 05에서 셀 단위로 만들어본 것을, 여기에 하나의 파일로 옮겨 담는다.
DB도 인증도 대화 이력도 없다 — 그건 이후 실습에서 차례로 붙인다.

실행:
    uv run uvicorn app:app --reload  // 가상환경에서는 uvicorn app:app
    브라우저에서 http://127.0.0.1:8000/docs
"""

import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field

# override=True: 서버가 이미 떠 있으면 os.environ의 옛 키가 남아 있고,
# 기본값(False)으로는 .env가 그걸 덮어쓰지 못해 키를 고쳐도 인증 오류가 계속 난다.
load_dotenv(override=True)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.1-flash-lite"

app = FastAPI(title="llm-api-basic", version="0.1.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_output_tokens: int = Field(default=256, ge=1, le=2048)
    system_instruction: str | None = None


class Usage(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int


class AskResponse(BaseModel):
    answer: str
    model: str
    usage: Usage


@app.get("/health")
def health():
    """서버가 살아있는지 확인. 키 값 자체는 절대 돌려주지 않는다."""
    return {"status": "ok", "model": MODEL, "key_loaded": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    """질문 하나를 받아 Gemini 응답과 토큰 사용량을 함께 돌려준다."""
    config = types.GenerateContentConfig(
        temperature=req.temperature,
        max_output_tokens=req.max_output_tokens,
        system_instruction=req.system_instruction
    )
    try:
        r = client.models.generate_content(model=MODEL, contents=req.question, config=config)
    except Exception as e:
        #codex
        # status_code = 503 if isinstance(e, errors.APIError) and e.code in (429, 503) else 502
        # raise HTTPException(status_code=status_code, detail=f"{type(e).__name__}: {str(e)[:200]}") from e
        if any(k in str(e) for k in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE")):
            raise HTTPException(status_code=503, detail="지금은 응답할 수 없습니다.") from e        
        raise HTTPException(status_code=502, detail=f"{type(e).__name__}: {str(e)[:200]}") from e

    u = r.usage_metadata
    return AskResponse(
        answer=r.text or "",
        model=r.model_version,
        usage=Usage(
            input_tokens=u.prompt_token_count,
            output_tokens=u.candidates_token_count,
            total_tokens=u.total_token_count,
        ),
    )
