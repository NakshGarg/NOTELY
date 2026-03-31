import os
import tempfile
from pathlib import Path

from google import genai


MODEL_NAME = "gemini-2.0-flash"
MAX_TEXT_LENGTH = 12000


PROMPTS = {
    "summary": """
You are helping a student study.
Read the {source_label} and create a short, clear summary.

Rules:
- Use simple language
- Keep the answer structured with bullet points
- Focus on key ideas only
- If the document contains handwritten notes, read them carefully before responding
- Do not add information that is not supported by the notes
""".strip(),
    "story_explanation": """
You are helping a beginner understand study material.
Explain the {source_label} like a short story or easy real-life walkthrough.

Rules:
- Use simple English
- Make it engaging and easy to remember
- Keep the explanation natural and connected
- If the document contains handwritten notes, interpret them carefully before explaining
- Stay faithful to the original notes
""".strip(),
    "important_questions": """
You are helping a student prepare for exams.
Read the {source_label} and create a list of important questions.

Rules:
- Write 8 to 10 useful exam questions
- Mix short-answer and long-answer questions
- Keep the questions clear
- If the document contains handwritten notes, read them carefully before generating questions
- Base every question on the notes only
""".strip(),
    "quiz": """
You are helping a student revise notes with a quiz.
Create 5 multiple-choice questions from the {source_label}.

Rules:
- Each question must have 4 options
- Clearly mark the correct answer
- Keep the MCQs beginner-friendly
- If the document contains handwritten notes, read them carefully before creating the quiz
- Base everything on the notes only
""".strip(),
}


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")
    return genai.Client(api_key=api_key)


def trim_text(text: str) -> str:
    return text.strip()[:MAX_TEXT_LENGTH]


def get_prompt(task: str, source_label: str) -> str:
    return PROMPTS[task].format(source_label=source_label)


def get_response_text(response) -> str:
    text = getattr(response, "text", "") or ""
    text = text.strip()

    if not text:
        raise ValueError("Gemini returned an empty response.")

    return text


def generate_from_text(task: str, text: str) -> str:
    client = get_client()
    prompt = f"{get_prompt(task, 'notes')}\n\nNotes:\n{trim_text(text)}"

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    return get_response_text(response)


def generate_from_pdf(task: str, pdf_bytes: bytes, filename: str) -> str:
    client = get_client()
    suffix = Path(filename).suffix or ".pdf"
    uploaded_file = None

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(pdf_bytes)
        temp_path = temp_file.name

    try:
        uploaded_file = client.files.upload(file=temp_path)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                get_prompt(task, "PDF notes"),
                uploaded_file,
            ],
        )

        return get_response_text(response)
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass

        if uploaded_file is not None:
            try:
                client.files.delete(name=uploaded_file.name)
            except Exception:
                pass


def generate_summary(text: str) -> str:
    return generate_from_text("summary", text)


def generate_story_explanation(text: str) -> str:
    return generate_from_text("story_explanation", text)


def generate_important_questions(text: str) -> str:
    return generate_from_text("important_questions", text)


def generate_mcq_quiz(text: str) -> str:
    return generate_from_text("quiz", text)


def generate_summary_from_pdf(pdf_bytes: bytes, filename: str) -> str:
    return generate_from_pdf("summary", pdf_bytes, filename)


def generate_story_explanation_from_pdf(pdf_bytes: bytes, filename: str) -> str:
    return generate_from_pdf("story_explanation", pdf_bytes, filename)


def generate_important_questions_from_pdf(pdf_bytes: bytes, filename: str) -> str:
    return generate_from_pdf("important_questions", pdf_bytes, filename)


def generate_mcq_quiz_from_pdf(pdf_bytes: bytes, filename: str) -> str:
    return generate_from_pdf("quiz", pdf_bytes, filename)
