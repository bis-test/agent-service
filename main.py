"""Small FastAPI service that calls Cohere through LangChain."""

import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from langchain_cohere import ChatCohere
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(
    title="Agent Service",
    description="A sample FastAPI service using LangChain and Cohere.",
    version="0.1.0",
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10_000)
    system_prompt: str = Field(
        default="You are a helpful assistant.", min_length=1, max_length=2_000
    )


class ChatResponse(BaseModel):
    response: str
    model: str


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "agent-service", "docs": "/docs"}


@app.get("/health")
async def health() -> dict[str, Literal["ok"]]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Send one user message to a Cohere chat model through LangChain."""
    api_key = os.getenv("COHERE_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="The service is not configured. Set the COHERE_API_KEY environment variable.",
        )

    model_name = os.getenv("COHERE_MODEL", "command-a-03-2025")
    model = ChatCohere(
        cohere_api_key=api_key,
        model=model_name,
        temperature=0.3,
    )

    try:
        result = await model.ainvoke(
            [
                SystemMessage(content=request.system_prompt),
                HumanMessage(content=request.message),
            ]
        )
    except Exception as exc:
        # Avoid returning provider details or secrets in the public API response.
        raise HTTPException(status_code=502, detail="The Cohere request failed.") from exc

    return ChatResponse(response=str(result.content), model=model_name)
