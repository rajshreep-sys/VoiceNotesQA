# ==========================================
# VOICE NOTES QA - CORE AI ENGINE
# ==========================================

import time
import json

from google import genai
from google.genai import types

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_BACKUP_MODEL,
    GEMINI_TIMEOUT,
    GEMINI_MAX_RETRIES,
)

from prompts import (
    SYSTEM_PROMPT,
    NOTE_EXTRACTION_PROMPT,
    NOTE_ANSWER_PROMPT,
)

from ledger import (
    find_notes,
    edit_note,
)


# ==========================================
# GEMINI CLIENT INITIALIZATION
# ==========================================

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=GEMINI_TIMEOUT,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)


# ==========================================
# COMMON AI GENERATION FUNCTION
# ==========================================

def is_retryable_error(error):

    error_text = str(error).upper()

    retryable_codes = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "UNAVAILABLE",
        "DEADLINE_EXCEEDED",
        "RESOURCE_EXHAUSTED",
        "INTERNAL",
    ]

    return any(
        code in error_text
        for code in retryable_codes
    )


def generate_ai_response(prompt, max_tokens=300):

    models = [
        GEMINI_MODEL,
        GEMINI_BACKUP_MODEL
    ]

    for model in models:

        print(f"\nTrying Gemini model: {model}")

        for attempt in range(
            1,
            GEMINI_MAX_RETRIES + 1
        ):

            try:

                print(
                    f"Request attempt {attempt}/"
                    f"{GEMINI_MAX_RETRIES}"
                )

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(
                            thinking_level="LOW"
                        ),
                        max_output_tokens=max_tokens,
                        temperature=0.1
                    )
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response.text.strip()

            except Exception as error:

                if not is_retryable_error(error):

                    raise RuntimeError(
                        f"Non-retryable Gemini error: {error}"
                    ) from error

                print(
                    f"Temporary error with {model}: {error}"
                )

                if attempt < GEMINI_MAX_RETRIES:

                    delay = 2 ** attempt

                    print(
                        f"Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)

                else:

                    print(
                        f"{model} failed after "
                        f"{GEMINI_MAX_RETRIES} attempts."
                    )

    raise RuntimeError(
        "All Gemini models are currently unavailable. "
        "Please try again later."
    )


# ==========================================
# 1. LOCAL INTENT CLASSIFICATION
# ==========================================



# ==========================================
# 1. LOCAL INTENT CLASSIFICATION
# ==========================================

def classify_intent(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("User input cannot be empty.")

    text = user_input.lower().strip()

    # DELETE
    if any(word in text for word in [
        "delete", "remove", "erase",
        "forget this note"
    ]):
        return "DELETE"

    # UPDATE
    if any(word in text for word in [
        "update", "edit", "change",
        "modify", "correct"
    ]):
        return "UPDATE"

    # LIST
    if any(phrase in text for phrase in [
        "show all notes",
        "show my notes",
        "list my notes",
        "list all my notes",
        "display all notes",
        "what are my notes"
    ]):
        return "LIST"

    # COUNT
    if any(phrase in text for phrase in [
        "how many notes",
        "total notes",
        "count my notes"
    ]):
        return "COUNT"

    # SAVE
    
    # SAVE
    if any(phrase in text for phrase in [
        "remember",
        "save this",
        "save a note",
        "remind me",
        "note that",
        "keep in mind",
        "don't forget",

        # Purchases and transactions
        "i purchased",
        "i bought",
        "i ordered",
        "i renewed",
        "i subscribed",
        "i paid",
        "i paid for",

        # Activities and events
        "i booked",
        "i completed",
        "i attended",
        "i submitted",
        "i received",
        "i met",
        "i visited",
        "i registered",
        "i applied",
        "i started",
        "i finished",

        # Personal schedules and deadlines
        "my appointment is",
        "my meeting is",
        "my assignment is due",
        "my deadline is",

        # Other personal records
        "my subscription renewed",
        "subscription renewed",
        "my subscription expires",
        "my subscription ends"
    ]):
        return "SAVE"


    # SEARCH
    if any(phrase in text for phrase in [
        "what did i",
        "did i",
        "do i have",
        "have i",
        "when is my",
        "where is my",
        "who is my",
        "what is my",
        "what are my",
        "what was my",
        "when did i",
        "where did i",
        "who did i",
        "find my",
        "look for",
        "search my",
        "check my notes",
        "according to my notes"
    ]):
        return "SEARCH"

    return "GENERAL"



# ==========================================
# 2. NOTE EXTRACTION
# ==========================================

def extract_note(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("User input cannot be empty.")

    prompt = NOTE_EXTRACTION_PROMPT.format(
        user_input=user_input.strip()
    )

    return generate_ai_response(
        prompt,
        max_tokens=150
    )


# ==========================================
# 3. UPDATE REQUEST EXTRACTION
# ==========================================


def extract_update_details(user_input):

    prompt = f"""
Understand the user's request to update an existing note.

Return ONLY valid JSON in this format:
{{
    "search_query": "keywords identifying the original note",
    "change_instruction": "the exact change requested"
}}

Rules:
- search_query must identify the subject or event in the original note.
- change_instruction must describe what should change.
- Do not invent missing information.
- Do not write the complete updated note.

Example:
User: Change my project submission date to 6 December.

Output:
{{
    "search_query": "project submission",
    "change_instruction": "Change the submission date to 6 December"
}}

USER REQUEST:
{user_input}
"""

    response = generate_ai_response(prompt, max_tokens=200)

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.replace(
            "```json", "", 1
        ).replace("```", "").strip()

    try:
        details = json.loads(cleaned_response)
        if not isinstance(details, dict):
            raise ValueError("Invalid update details.")
        return details
    except (json.JSONDecodeError, ValueError):
        raise ValueError("Could not understand the update request.")

# ==========================================
# 4. AUTOMATIC NOTE UPDATE
# ==========================================


def update_existing_note(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("Update request cannot be empty.")

    # Step 1: Understand the requested change.
    try:
        details = extract_update_details(user_input)
    except (RuntimeError, ValueError):
        return "I couldn't understand the update request."

    search_query = details.get("search_query", "").strip()
    change_instruction = details.get("change_instruction", "").strip()

    if not search_query or not change_instruction:
        return "Please provide more details about the note and the change."

    # Step 2: Find possible matching notes.
    matches = find_notes(search_query, limit=5)

    if not matches:
        return "I couldn't find a note matching your request."

    # Step 3: Ask Gemini to identify the correct note
    # and prepare the complete updated text.
    candidates = [
        {
            "id": note.get("id"),
            "text": note.get("text")
        }
        for note in matches
        if note.get("id") and note.get("text")
    ]

    if not candidates:
        return "I couldn't retrieve the matching notes."

    prompt = f"""
You are updating a personal notes database.

USER REQUEST:
{user_input}

REQUESTED CHANGE:
{change_instruction}

POSSIBLE EXISTING NOTES:
{json.dumps(candidates, ensure_ascii=False)}

Your task:
1. Identify the single note that clearly matches the user's request.
2. Update only the requested information.
3. Preserve all other information in the original note.
4. Never invent missing information.
5. If multiple notes could match, do not choose one.
6. If no note clearly matches, do not choose one.

Return ONLY valid JSON:

{{
    "selected_id": "exact ID of selected note",
    "updated_text": "complete updated note",
    "confidence": "high or low"
}}

If the correct note cannot be identified, return:
{{
    "selected_id": "",
    "updated_text": "",
    "confidence": "low"
}}
"""

    try:
        response = generate_ai_response(prompt, max_tokens=300)

        cleaned = response.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.replace(
                "```json", "", 1
            ).replace("```", "").strip()

        result = json.loads(cleaned)

    except (RuntimeError, json.JSONDecodeError):
        return "I couldn't safely process the update."

    if not isinstance(result, dict):
        return "I couldn't safely process the update."

    note_id = result.get("selected_id")
    new_text = result.get("updated_text")
    confidence = result.get("confidence")

    # Step 4: Validate the selected note.
    valid_ids = {note["id"] for note in candidates}

    if (
        confidence != "high"
        or note_id not in valid_ids
        or not isinstance(new_text, str)
        or not new_text.strip()
    ):
        return (
            "I found possible matching notes, but couldn't "
            "identify the correct one confidently. "
            "Please provide more details about the original note."
        )

    # Step 5: Update the database.
    previous_text = next(
        note["text"]
        for note in candidates
        if note["id"] == note_id
    )

    if new_text.strip() == previous_text.strip():
        return "The note already contains the requested information."

    result = edit_note(note_id, new_text.strip())

    if result.get("status") == "updated":
        return (
            "Your note has been updated successfully!\n\n"
            f"Previous note: {previous_text}\n\n"
            f"Updated note: {new_text.strip()}"
        )

    if result.get("status") == "duplicate":
        return "The update was not made because another note already contains this information."

    return "The note could not be updated."

# ==========================================
# SEARCH QUERY EXTRACTION
# ==========================================


# ==========================================
# SEARCH QUERY EXTRACTION
# ==========================================


def extract_search_query(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("Search question cannot be empty.")

    original_query = user_input.strip()

    prompt = f"""
You convert questions into search queries for a personal notes database.

Extract the most important searchable details.

RULES:
- Preserve specific names, subjects, and objects.
- Preserve actions and events.
- Preserve dates and time references.
- Preserve important qualifiers.
- Do not answer the question.
- Do not invent information.
- Return a short search phrase.
- Return only the search phrase.

Examples:

Question: What did I purchase yesterday?
Search query: purchased yesterday

Question: Did I buy watermelon yesterday?
Search query: watermelon purchased yesterday

Question: When is my Python assignment due?
Search query: Python assignment deadline

Question: What did I save about Rahul?
Search query: Rahul

USER QUESTION:
{original_query}

SEARCH QUERY:
"""

    try:
        query = generate_ai_response(
            prompt,
            max_tokens=256
        )

        query = query.strip().strip('"').strip("'")

        if query:
            # Important terms that must not disappear.
            important_terms = [
                word.casefold().strip(".,?!")
                for word in original_query.split()
                if word.casefold().strip(".,?!") not in {
                    "what", "when", "where", "who",
                    "is", "are", "was", "were",
                    "did", "do", "does", "my",
                    "i", "me", "the", "a", "an",
                    "to", "of", "in", "on", "for",
                    "and", "with", "have", "has",
                    "please", "tell", "show"
                }
            ]

            query_words = {
                word.casefold().strip(".,?!")
                for word in query.split()
            }

            # Restore important original terms if Gemini omitted them.
            missing_terms = [
                term for term in important_terms
                if term not in query_words
            ]

            if missing_terms:
                query = query + " " + " ".join(missing_terms)

            return query.strip()

    except RuntimeError as error:
        print(f"Search query extraction failed: {error}")

    return original_query


# ==========================================
# 5. ANSWER QUESTIONS USING NOTES
# ==========================================


def answer_question(user_input, retrieved_notes):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_notes:
        return "I couldn't find any relevant notes."

    # Extract meaningful words from the user's question.
    stop_words = {
        "what", "when", "where", "who", "why", "how",
        "did", "does", "do", "is", "are", "was", "were",
        "i", "my", "me", "the", "a", "an", "to",
        "of", "in", "on", "for", "and", "with",
        "have", "has", "had", "can", "could",
        "please", "tell", "show"
    }

    query_words = {
        word.strip(".,?!").casefold()
        for word in user_input.split()
        if word.strip(".,?!").casefold() not in stop_words
    }

    ranked_notes = []

    for note in retrieved_notes:

        if isinstance(note, dict):
            note_text = note.get("text", "")
        else:
            note_text = str(note)

        if not note_text:
            continue

        note_words = {
            word.strip(".,?!").casefold()
            for word in note_text.split()
        }

        # Give priority to notes containing more query keywords.
        matching_words = query_words.intersection(note_words)

        score = len(matching_words)

        ranked_notes.append({
            "text": note_text,
            "score": score
        })

    # Sort by keyword match count, preserving original order for ties.
    ranked_notes.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    formatted_notes = []

    for index, note in enumerate(ranked_notes, start=1):
        formatted_notes.append(
            f"{index}. {note['text']}"
        )

    if not formatted_notes:
        return "I couldn't find any relevant notes."

    prompt = NOTE_ANSWER_PROMPT.format(
        user_input=user_input.strip(),
        retrieved_notes="\n".join(formatted_notes)
    )

    return generate_ai_response(
        prompt,
        max_tokens=300
    )



# ==========================================
# 6. GENERAL AI RESPONSE
# ==========================================

def general_response(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("User input cannot be empty.")

    prompt = f"""
{SYSTEM_PROMPT}

IMPORTANT RULE:
You cannot save, update, or delete database records
from this general response function.

Never claim that information has been saved,
updated, or deleted.

If the user provides personal information that
they want remembered, respond politely without
claiming it has been saved.


USER MESSAGE:
{user_input.strip()}

Respond naturally and helpfully.
"""

    return generate_ai_response(
        prompt,
        max_tokens=300
    )


print("VoiceNotesQA AI Core Loaded Successfully!")