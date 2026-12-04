"""WebSockets /ws/monitoring et /ws/alerts (jeton passé en paramètre ?token=)."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.core.security import resolve_token
from app.services.realtime import manager
from app.services.runtime import get_monitoring

router = APIRouter()


async def _serve(ws: WebSocket, channel: str) -> None:
    if resolve_token(ws.query_params.get("token")) is None:
        await ws.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    await manager.connect(channel, ws)
    try:
        if channel == "monitoring":
            mon = get_monitoring()
            await ws.send_json(monitoring_message(mon))
        while True:
            await ws.receive_text()  # maintien de la connexion (ping client)
    except WebSocketDisconnect:
        manager.disconnect(channel, ws)


def monitoring_message(mon) -> dict:
    return {
        "type": "monitoring_update",
        "timestamp": mon.snapshot["timestamp"],
        "simulated": True,
        "data": mon.snapshot,
        "risk": mon.decision_dict(),
    }


@router.websocket("/ws/monitoring")
async def ws_monitoring(ws: WebSocket):
    await _serve(ws, "monitoring")


@router.websocket("/ws/alerts")
async def ws_alerts(ws: WebSocket):
    await _serve(ws, "alerts")
