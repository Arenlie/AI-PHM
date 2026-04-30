from fastapi import APIRouter, WebSocket, Query
from ..auth import verify_token

def ws_router(service):
    router=APIRouter()
    @router.websocket('/ws/realtime')
    async def realtime(ws: WebSocket, token: str = Query(...)):
        try: verify_token(token)
        except Exception:
            await ws.close(code=1008); return
        await ws.accept(); service.connections.add(ws)
        try:
            while True: await ws.receive_text()
        except Exception:
            service.connections.discard(ws)
    return router
