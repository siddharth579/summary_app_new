import os
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# ---------- PDF READ ----------
def pdf_text(path):
    reader = PdfReader(path)
    text = ""

    for page in reader.pages:
        data = page.extract_text()
        if data:
            text += data + "\n"

    return text


# ---------- ASK GROQ ----------
def ask(prompt, max_tokens=300):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Groq Error: {str(e)}"


# ---------- MAP REDUCE ----------
def map_reduce(text, max_tokens):
    short_text = text[:5000]

    return ask(
        "Summarize this PDF clearly:\n" + short_text,
        max_tokens
    )


# ---------- REFINE ----------
def refine(text, max_tokens):
    short_text = text[:5000]

    return ask(
        "Create refined professional summary:\n" + short_text,
        max_tokens
    )