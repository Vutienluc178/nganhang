from fastapi import FastAPI, Depends, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from .db import Base, engine, SessionLocal
from .models import Question, QuestionCreate, QuestionUpdate, QuestionOut
from .utils_latex import parse_latex_ex_blocks, generate_latex_from_questions

app = FastAPI(title="Math Question Bank Manager")

app.mount("/web", StaticFiles(directory="web", html=True), name="web")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/questions", response_model=QuestionOut)
def create_question(payload: QuestionCreate, db: Session = Depends(get_db)):
    q = Question(
        grade=payload.grade,
        subject=payload.subject,
        topic=payload.topic,
        difficulty=payload.difficulty,
        tags=payload.tags,
        stem=payload.stem,
        options_json=json.dumps(payload.options, ensure_ascii=False),
        answer=payload.answer,
        explanation=payload.explanation,
        source=payload.source,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    return QuestionOut(
        id=q.id, grade=q.grade, subject=q.subject, topic=q.topic, difficulty=q.difficulty,
        tags=q.tags, stem=q.stem, options=json.loads(q.options_json or "{}"),
        answer=q.answer, explanation=q.explanation, source=q.source
    )

@app.get("/api/questions", response_model=List[QuestionOut])
def list_questions(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(None),
    grade: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    difficulty: Optional[int] = Query(None),
    limit: int = 50,
    offset: int = 0
):
    query = db.query(Question)
    if q:
        like = f"%{q}%"
        query = query.filter((Question.stem.ilike(like)) | (Question.tags.ilike(like)))
    if grade:
        query = query.filter(Question.grade == grade)
    if topic:
        query = query.filter(Question.topic.ilike(f"%{topic}%"))
    if tag:
        query = query.filter(Question.tags.ilike(f"%{tag}%"))
    if difficulty is not None:
        query = query.filter(Question.difficulty == difficulty)
    rows = query.order_by(Question.id.desc()).offset(offset).limit(limit).all()
    out = [
        QuestionOut(
            id=r.id, grade=r.grade, subject=r.subject, topic=r.topic, difficulty=r.difficulty,
            tags=r.tags, stem=r.stem, options=json.loads(r.options_json or "{}"),
            answer=r.answer, explanation=r.explanation, source=r.source
        ) for r in rows
    ]
    return out

@app.get("/api/questions/{qid}", response_model=QuestionOut)
def get_question(qid: int, db: Session = Depends(get_db)):
    r = db.query(Question).get(qid)
    if not r:
        raise HTTPException(404, "Not found")
    return QuestionOut(
        id=r.id, grade=r.grade, subject=r.subject, topic=r.topic, difficulty=r.difficulty,
        tags=r.tags, stem=r.stem, options=json.loads(r.options_json or "{}"),
        answer=r.answer, explanation=r.explanation, source=r.source
    )

@app.put("/api/questions/{qid}", response_model=QuestionOut)
def update_question(qid: int, payload: QuestionUpdate, db: Session = Depends(get_db)):
    r = db.query(Question).get(qid)
    if not r:
        raise HTTPException(404, "Not found")
    data = payload.model_dump(exclude_unset=True)
    if "options" in data and data["options"] is not None:
        r.options_json = json.dumps(data.pop("options"), ensure_ascii=False)
    for k, v in data.items():
        if hasattr(r, k) and v is not None:
            setattr(r, k, v)
    db.commit()
    db.refresh(r)
    return QuestionOut(
        id=r.id, grade=r.grade, subject=r.subject, topic=r.topic, difficulty=r.difficulty,
        tags=r.tags, stem=r.stem, options=json.loads(r.options_json or "{}"),
        answer=r.answer, explanation=r.explanation, source=r.source
    )

@app.delete("/api/questions/{qid}")
def delete_question(qid: int, db: Session = Depends(get_db)):
    r = db.query(Question).get(qid)
    if not r:
        raise HTTPException(404, "Not found")
    db.delete(r)
    db.commit()
    return {"ok": True}

@app.post("/api/import/latex")
def import_latex(content: str = Body(..., media_type="text/plain"), db: Session = Depends(get_db)):
    blocks = parse_latex_ex_blocks(content)
    created_ids = []
    for b in blocks:
        q = Question(
            grade="12",
            subject="Toan",
            topic="",
            difficulty=2,
            tags="import,latex",
            stem=b["stem"],
            options_json=json.dumps(b["choices"], ensure_ascii=False),
            answer="A",
            explanation="",
            source="latex-import"
        )
        db.add(q)
        db.commit()
        db.refresh(q)
        created_ids.append(q.id)
    return {"imported": len(created_ids), "ids": created_ids}

@app.post("/api/export/latex")
def export_latex(ids: List[int] = Body(...)):
    s = SessionLocal()
    qs = s.query(Question).filter(Question.id.in_(ids)).all()
    questions = []
    for r in qs:
        questions.append({
            "stem": r.stem,
            "options": json.loads(r.options_json or "{}")
        })
    tex = generate_latex_from_questions(questions)
    return {"latex": tex}

# Simple glossary-based VI->EN helper (can be replaced with real translator later)
GLOSSARY = {
    "đỉnh parabol": "vertex of the parabola",
    "trục đối xứng": "axis of symmetry",
    "hàm bậc hai": "quadratic function",
    "parabol": "parabola",
    "đồ thị": "graph",
    "tọa độ": "coordinates",
    "đỉnh": "vertex",
    "hệ số": "coefficient",
    "biệt thức": "discriminant",
    "nghiệm": "root",
    "phương trình": "equation",
    "bất phương trình": "inequality",
    "tập xác định": "domain",
    "tập giá trị": "range"
}
G_KEYS = sorted(GLOSSARY.keys(), key=lambda s: len(s), reverse=True)

@app.post("/api/translate")
def translate_simple(vi: str = Body(...)):
    out = vi
    for term in G_KEYS:
        out = out.replace(term, GLOSSARY[term])
    return {"vi": vi, "en": out}
