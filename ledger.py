# ==========================================
# VOICE NOTES QA - TRANSACTION MANAGER
# ==========================================

from db import (
    save_note,
    search_notes,
    update_note,
    delete_note,
    list_notes,
    get_note_count,
)


# ==========================================
# SAVE NOTE
# ==========================================

def create_note(text):

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Note cannot be empty.")

    return save_note(text)


# ==========================================
# SEARCH NOTES
# ==========================================

def find_notes(query, limit=5):

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    return search_notes(query, limit)


# ==========================================
# UPDATE NOTE
# ==========================================


def edit_note(note_id, new_text):

    if not isinstance(note_id, str) or not note_id.strip():
        raise ValueError("A valid note ID is required.")

    if not isinstance(new_text, str) or not new_text.strip():
        raise ValueError("Updated note cannot be empty.")

    return update_note(note_id, new_text)
    

# ==========================================
# DELETE NOTE
# ==========================================

def remove_note(note_id):

    if not note_id:
        raise ValueError("Note ID is required.")

    return delete_note(note_id)


# ==========================================
# LIST NOTES
# ==========================================

def get_all_notes(limit=20):

    return list_notes(limit)


# ==========================================
# COUNT NOTES
# ==========================================

def count_notes():

    return get_note_count()


print("VoiceNotesQA Ledger Loaded Successfully!")