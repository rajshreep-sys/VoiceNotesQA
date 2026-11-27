import uuid
from pathlib import Path
from datetime import datetime, timezone

import chromadb


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# INITIALIZE CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="voice_notes",
    metadata={"hnsw:space": "cosine"}
)
print("\n========== DATABASE DIAGNOSTICS ==========")
print("Database file location:", Path(__file__).resolve())
print("Database folder:", CHROMA_DIR.resolve())
print("Collection name:", collection.name)
print("Current note count:", collection.count())
print("==========================================\n")

# ==========================================
# SAVE A NOTE
# ==========================================


def save_note(text):

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Note cannot be empty.")

    cleaned_text = " ".join(text.split())

    # Normalize text for duplicate comparison
    normalized_text = cleaned_text.casefold()

    # Retrieve existing notes
    existing = collection.get(
        include=["documents", "metadatas"]
    )

    # Check for exact duplicates
    for note_id, old_text, metadata in zip(
        existing["ids"],
        existing["documents"],
        existing["metadatas"]
    ):

        old_normalized = " ".join(
            old_text.split()
        ).casefold()

        if normalized_text == old_normalized:

            print("Duplicate note detected!")

            return {
                "status": "duplicate",
                "id": note_id,
                "text": old_text,
                "saved_at": metadata.get("saved_at")
            }

    # Save only if not a duplicate
    note_id = str(uuid.uuid4())

    saved_at = datetime.now(
        timezone.utc
    ).isoformat()

    collection.add(
        ids=[note_id],
        documents=[cleaned_text],
        metadatas=[{
            "saved_at": saved_at
        }]
    )

    print("New note saved successfully!")

    return {
        "status": "saved",
        "id": note_id,
        "text": cleaned_text,
        "saved_at": saved_at
    }



# ==========================================
# SEARCH NOTES
# ==========================================


def search_notes(query, limit=5):

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    total_notes = collection.count()

    if total_notes == 0:
        return []

    # --------------------------------------
    # 1. Semantic search: retrieve candidates
    # --------------------------------------

    candidate_limit = min(20, total_notes)

    semantic_results = collection.query(
        query_texts=[query],
        n_results=candidate_limit,
        include=["documents", "metadatas", "distances"]
    )

    semantic_distances = {}

    for note_id, distance in zip(
        semantic_results["ids"][0],
        semantic_results["distances"][0]
    ):
        semantic_distances[note_id] = distance

    # --------------------------------------
    # 2. Keyword matching
    # --------------------------------------

    stop_words = {
        "what", "when", "where", "who", "why", "how",
        "did", "does", "do", "is", "are", "was", "were",
        "i", "my", "me", "the", "a", "an", "to",
        "of", "in", "on", "for", "and", "with",
        "have", "has", "had", "can", "could",
        "please", "tell", "show", "about"
    }

    synonyms = {
        "buy": "purchase",
        "bought": "purchase",
        "purchase": "purchase",
        "purchased": "purchase",
        "due": "deadline",
        "deadline": "deadline"
    }

    def normalize_words(text):

        words = {
            word.strip(".,!?;:()[]{}'\"").casefold()
            for word in text.split()
        }

        return {
            synonyms.get(word, word)
            for word in words
            if word and word not in stop_words
        }

    query_words = normalize_words(query)

    # --------------------------------------
    # 3. Read stored notes
    # --------------------------------------

    all_notes = collection.get(
        include=["documents", "metadatas"]
    )

    ranked_notes = []

    for note_id, text, metadata in zip(
        all_notes["ids"],
        all_notes["documents"],
        all_notes["metadatas"]
    ):

        note_words = normalize_words(text)

        matching_words = query_words.intersection(note_words)

        # Keep semantic matches and notes with keyword matches.
        if note_id not in semantic_distances and not matching_words:
            continue

        distance = semantic_distances.get(note_id, 2.0)

        semantic_score = max(
            0.0,
            1.0 - (distance / 2.0)
        )

        keyword_score = (
            len(matching_words) / len(query_words)
            if query_words else 0.0
        )

        # Combine semantic and keyword relevance.
        final_score = (
            0.50 * semantic_score
            + 0.50 * keyword_score
        )

        ranked_notes.append({
            "id": note_id,
            "text": text,
            "saved_at": metadata.get("saved_at"),
            "distance": distance,
            "relevance_score": final_score
        })

    # --------------------------------------
    # 4. Rank and return top results
    # --------------------------------------

    ranked_notes.sort(
        key=lambda note: note["relevance_score"],
        reverse=True
    )

    return ranked_notes[:limit]

# ==========================================
# COUNT SAVED NOTES
# ==========================================

def get_note_count():

    return collection.count()


# ==========================================
# LIST SAVED NOTES
# ==========================================

def list_notes(limit=20):

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    results = collection.get(
        include=["documents", "metadatas"]
    )

    notes = []

    for note_id, text, metadata in zip(
        results["ids"],
        results["documents"],
        results["metadatas"]
    ):

        notes.append({
            "id": note_id,
            "text": text,
            "saved_at": metadata.get("saved_at")
        })

    # Show newest notes first
    notes.sort(
        key=lambda note: note["saved_at"] or "",
        reverse=True
    )

    return notes[:limit]


# ==========================================
# DELETE A SAVED NOTE
# ==========================================

def delete_note(note_id):

    if not isinstance(note_id, str) or not note_id.strip():
        raise ValueError("A valid note ID is required.")

    result = collection.get(
        ids=[note_id],
        include=["documents"]
    )

    if not result["ids"]:
        return {
            "status": "not_found",
            "message": "Note does not exist."
        }

    collection.delete(
        ids=[note_id]
    )

    return {
        "status": "deleted",
        "id": note_id,
        "message": "Note deleted successfully."
    }


# ==========================================
# UPDATE AN EXISTING NOTE
# ==========================================

def update_note(note_id, new_text):

    if not isinstance(note_id, str) or not note_id.strip():
        raise ValueError("A valid note ID is required.")

    if not isinstance(new_text, str) or not new_text.strip():
        raise ValueError("Updated note cannot be empty.")

    cleaned_text = " ".join(new_text.split())

    # Find the existing note
    existing = collection.get(
        ids=[note_id],
        include=["documents", "metadatas"]
    )

    if not existing["ids"]:
        return {
            "status": "not_found",
            "message": "Note does not exist."
        }

    # Check whether another note already has this content
    all_notes = collection.get(
        include=["documents"]
    )

    normalized_text = cleaned_text.casefold()

    for other_id, old_text in zip(
        all_notes["ids"],
        all_notes["documents"]
    ):

        if other_id == note_id:
            continue

        if " ".join(old_text.split()).casefold() == normalized_text:
            return {
                "status": "duplicate",
                "message": "Another note already contains this information."
            }

    # Preserve original metadata
    metadata = existing["metadatas"][0].copy()

    metadata["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    # Update the existing record
    collection.update(
        ids=[note_id],
        documents=[cleaned_text],
        metadatas=[metadata]
    )

    return {
        "status": "updated",
        "id": note_id,
        "text": cleaned_text,
        "saved_at": metadata.get("saved_at"),
        "updated_at": metadata["updated_at"]
    }