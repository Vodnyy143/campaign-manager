from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.keitaro.client import KeitaroError
from app.routers import campaigns, offers, streams
from app.services.editor import EditorError

app = FastAPI(title="Keitaro wrapper")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(EditorError)
async def editor_error_handler(request: Request, exc: EditorError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(KeitaroError)
async def keitaro_error_handler(request: Request, exc: KeitaroError):
    return JSONResponse(
        status_code=502,
        content={"detail": f"Keitaro вернул {exc.status_code}", "body": exc.body}
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(campaigns.router)
app.include_router(streams.router)
app.include_router(offers.router)