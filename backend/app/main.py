from __future__ import annotations

import json

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .analyzer.project import analyze_project

from .models import AnalysisResult

app = FastAPI(title="Code Dependency Map API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalysisResult)
async def analyze(
    files: list[UploadFile] = File(...),
    paths: str = Form(...),
) -> AnalysisResult:
    try:
        relative_paths = json.loads(paths)
    except json.JSONDecodeError as exc:
        raise HTTPException(400, "paths must be a JSON array") from exc
    if not isinstance(relative_paths, list) or len(relative_paths) != len(files):
        raise HTTPException(400, "files and paths must have the same length")
    if len(files) > 5000:
        raise HTTPException(413, "A maximum of 5,000 files is supported")

    payload: list[tuple[str, bytes]] = []
    total = 0
    for path, upload in zip(relative_paths, files):
        if not str(path).lower().endswith(".py"):
            continue
        content = await upload.read()
        total += len(content)
        if total > 50 * 1024 * 1024:
            raise HTTPException(413, "Python source files may total up to 50 MB")
        payload.append((str(path), content))
    if not payload:
        raise HTTPException(400, "No Python files were found")
    return analyze_project(payload)

