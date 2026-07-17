import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.child import Child
from app.models.homework import Homework, HomeworkAnalysis, HomeworkFile, HomeworkStatus
from app.models.learning_progress import LearningProgress
from app.models.parent import Parent
from app.models.practice import PracticeAttempt, PracticeQuestion
from app.services import storage
from app.services.ai.base import AIProvider
from app.services.ocr.base import OCRProvider


def _get_owned_child(db: Session, parent: Parent, child_id: uuid.UUID) -> Child:
    child = db.get(Child, child_id)
    if child is None or child.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return child


def get_owned_homework(db: Session, parent: Parent, homework_id: uuid.UUID) -> Homework:
    homework = db.get(Homework, homework_id)
    if homework is None or homework.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Homework not found")
    return homework


async def create_homework(
    db: Session, parent: Parent, child_id: uuid.UUID, uploads: list[UploadFile]
) -> Homework:
    _get_owned_child(db, parent, child_id)
    if not uploads:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No files provided")

    homework = Homework(parent_id=parent.id, child_id=child_id, status=HomeworkStatus.UPLOADED)
    db.add(homework)
    db.flush()  # assign homework.id before saving files under it

    for upload in uploads:
        content = await upload.read()
        storage.validate_upload(upload, len(content))
        if not storage.scan_for_viruses(content):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File failed the security scan")
        file_path = storage.save_homework_file(homework.id, upload, content)
        db.add(
            HomeworkFile(
                homework_id=homework.id,
                original_filename=upload.filename or "upload",
                file_path=file_path,
                mime_type=upload.content_type or "application/octet-stream",
                size_bytes=len(content),
                created_at=datetime.now(timezone.utc),
            )
        )

    db.commit()
    db.refresh(homework)
    return homework


def list_homework(db: Session, parent: Parent, child_id: uuid.UUID | None) -> list[Homework]:
    stmt = select(Homework).where(Homework.parent_id == parent.id)
    if child_id is not None:
        stmt = stmt.where(Homework.child_id == child_id)
    return list(db.scalars(stmt.order_by(Homework.created_at.desc())).all())


def delete_homework(db: Session, parent: Parent, homework_id: uuid.UUID) -> None:
    homework = get_owned_homework(db, parent, homework_id)
    db.delete(homework)
    db.commit()


async def run_ocr(db: Session, homework: Homework, ocr_provider: OCRProvider) -> str:
    if not homework.files:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Homework has no files")

    homework.status = HomeworkStatus.PROCESSING
    db.commit()

    try:
        texts = []
        for file in homework.files:
            text = ocr_provider.extract_text(file.file_path, file.mime_type)
            file.ocr_text = text
            texts.append(text)
        db.commit()
    except HTTPException:
        homework.status = HomeworkStatus.FAILED
        db.commit()
        raise

    homework.status = HomeworkStatus.OCR_DONE
    db.commit()
    return "\n\n".join(t for t in texts if t)


async def analyze_homework(db: Session, homework: Homework, ai_provider: AIProvider) -> HomeworkAnalysis:
    ocr_text = "\n\n".join(f.ocr_text for f in homework.files if f.ocr_text)
    if not ocr_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OCR text available - run /ocr/extract first",
        )

    try:
        result = await ai_provider.analyze_homework(ocr_text)
    except HTTPException:
        homework.status = HomeworkStatus.FAILED
        db.commit()
        raise

    analysis = homework.analysis
    if analysis is None:
        analysis = HomeworkAnalysis(homework_id=homework.id)
        db.add(analysis)

    analysis.subject = result["subject"]
    analysis.topic = result["topic"]
    analysis.chapter = result.get("chapter")
    analysis.difficulty = result["difficulty"]
    analysis.estimated_grade = result["estimated_grade"]
    analysis.question_type = result["question_type"]
    analysis.learning_objectives = result.get("learning_objectives", [])
    analysis.summary = result.get("summary")
    analysis.raw_ai_response = result.get("raw")

    homework.status = HomeworkStatus.ANALYZED
    db.commit()
    db.refresh(analysis)
    return analysis


async def generate_practice(
    db: Session, homework: Homework, ai_provider: AIProvider, difficulty: str, count: int
) -> list[PracticeQuestion]:
    if homework.analysis is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Homework must be analyzed first - run /ai/analyze-homework",
        )

    results = await ai_provider.generate_practice(
        {
            "subject": homework.analysis.subject,
            "topic": homework.analysis.topic,
            "chapter": homework.analysis.chapter,
            "difficulty": homework.analysis.difficulty,
            "estimated_grade": homework.analysis.estimated_grade,
            "question_type": homework.analysis.question_type,
            "learning_objectives": homework.analysis.learning_objectives,
            "summary": homework.analysis.summary or "",
            "raw": {},
        },
        difficulty,
        count,
    )

    questions = [
        PracticeQuestion(
            homework_id=homework.id,
            difficulty=item["difficulty"],
            question_text=item["question_text"],
            hints=item.get("hints", []),
        )
        for item in results
    ]
    db.add_all(questions)
    db.commit()
    for question in questions:
        db.refresh(question)
    return questions


def _get_owned_practice_question(db: Session, parent: Parent, question_id: uuid.UUID) -> PracticeQuestion:
    question = db.get(PracticeQuestion, question_id)
    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Practice question not found")
    homework = db.get(Homework, question.homework_id)
    if homework is None or homework.parent_id != parent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Practice question not found")
    return question


def submit_practice_attempt(
    db: Session, parent: Parent, question_id: uuid.UUID, child_id: uuid.UUID, answer_text: str
) -> PracticeAttempt:
    question = _get_owned_practice_question(db, parent, question_id)
    _get_owned_child(db, parent, child_id)

    attempt = PracticeAttempt(
        practice_question_id=question.id,
        child_id=child_id,
        answer_text=answer_text,
        attempted_at=datetime.now(timezone.utc),
    )
    db.add(attempt)

    homework = db.get(Homework, question.homework_id)
    analysis = homework.analysis if homework else None
    if analysis is not None:
        progress = db.scalar(
            select(LearningProgress).where(
                LearningProgress.child_id == child_id,
                LearningProgress.subject == analysis.subject,
                LearningProgress.topic == analysis.topic,
            )
        )
        if progress is None:
            progress = LearningProgress(child_id=child_id, subject=analysis.subject, topic=analysis.topic)
            db.add(progress)
        progress.attempts_count += 1
        progress.last_practiced_at = attempt.attempted_at

    db.commit()
    db.refresh(attempt)
    return attempt


def build_learning_report(db: Session, parent: Parent, child_id: uuid.UUID) -> dict:
    _get_owned_child(db, parent, child_id)

    progress_rows = list(
        db.scalars(select(LearningProgress).where(LearningProgress.child_id == child_id)).all()
    )
    total_homework = db.scalar(
        select(func.count()).select_from(Homework).where(Homework.child_id == child_id)
    ) or 0
    total_attempts = sum(p.attempts_count for p in progress_rows)
    total_correct = sum(p.correct_count for p in progress_rows)

    return {
        "child_id": child_id,
        "total_homework": total_homework,
        "total_practice_attempts": total_attempts,
        "overall_accuracy": (total_correct / total_attempts) if total_attempts else 0.0,
        "progress": progress_rows,
    }
