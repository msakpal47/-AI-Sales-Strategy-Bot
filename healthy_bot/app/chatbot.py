import os
import httpx
from dotenv import load_dotenv
from app.medicine_loader import match_condition

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# simple memory (local demo)
sessions = {}

SYSTEM_PROMPT = """
You are a medical information assistant.

Rules:
- Ask questions step-by-step like a real doctor.
- Do NOT diagnose.
- Do NOT prescribe exact dosage.
- Suggest only common OTC medicines.
- Include home remedies.
- Include when to see a doctor.
- Mention NHS / Drugs.com as reference sources.
- Always add a medical disclaimer.
"""

async def call_llm(messages):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 700,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(GROQ_URL, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def chat_with_doctor(session_id: str, user_input: str):
    user_input = user_input.strip()

    if session_id not in sessions:
        sessions[session_id] = {}

    session = sessions[session_id]

    if "name" not in session:
        session["name"] = user_input
        return {"reply": "What is your age?"}

    if "age" not in session:
        session["age"] = user_input
        return {"reply": "What health problem or disease are you facing?"}

    if "problem" not in session:
        session["problem"] = user_input
        # Try matching condition from local database
        matched = match_condition(user_input)
        if matched:
            session["matched_condition"] = matched
        return {"reply": "From how many days are you experiencing this problem?"}

    if "duration" not in session:
        session["duration"] = user_input

        matched = session.get("matched_condition")
        matched_info = ""
        if matched:
            matched_info = f"\nRelevant matched condition from database: {matched['condition']}\n"
            meds_list = matched.get('medicines', [])
            if meds_list:
                if isinstance(meds_list[0], str):
                    meds = ", ".join(meds_list[:10])
                else:
                    meds = ", ".join([m.get('drug', m.get('name', '')) for m in meds_list[:10]])
                matched_info += f"Some known medications for this: {meds}\n"

        prompt = f"""
Patient details:
Name: {session['name']}
Age: {session['age']}
Problem: {session['problem']}
Duration: {session['duration']}
{matched_info}
Explain:
- What the condition generally is
- Common medicines (names only)
- Home remedies
- When to see a doctor
- Add disclaimer
"""

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        reply = await call_llm(messages)

        result = {"reply": reply}
        if matched:
            result["matched_condition"] = matched["condition"]
            result["condition_url"] = matched.get("url") or matched.get("nhs_link")

        # Clear session after flow is complete
        if session_id in sessions:
            del sessions[session_id]
        return result

    return {"reply": "Let’s start again. What is your name?"}
