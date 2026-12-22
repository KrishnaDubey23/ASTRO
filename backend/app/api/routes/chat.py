"""Questions about one stored chart."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.chat.answer import answer_chart
from app.houses import build_houses
from app.models.schemas import ChatReply, ChatRequest, KundliResponse
from app.relations import build_relations
from app.services.chart_store import ChartStore
from app.yogas import build_yogas

router = APIRouter()


@router.post("/kundli/{chart_id}/ask", response_model=ChatReply)
def ask_chart(chart_id: str, request: ChatRequest) -> ChatReply:
    try:
        stored = ChartStore().get(chart_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Chart id is not valid.") from exc
    if stored is None:
        raise HTTPException(status_code=404, detail="No stored chart has this id.")
    chart = KundliResponse.model_validate(stored)
    chart.relations = build_relations(chart)
    chart.houses = build_houses(chart)
    chart.yogas = build_yogas(chart)
    return answer_chart(chart, request.question, request.language)
