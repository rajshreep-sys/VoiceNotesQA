from ledger import (
    create_note,
    get_all_notes,
    edit_note,
    remove_note,
    count_notes
)

print("\n========== CRUD TESTING ==========\n")

# 1. CREATE
print("TEST 1: CREATE NOTE")

result = create_note(
    "CRUD TEST: My project review is scheduled for 30 November."
)

print("Result:", result)

if result["status"] != "saved":
    raise Exception("CREATE TEST FAILED")

note_id = result["id"]

# 2. READ
print("\nTEST 2: READ NOTE")

notes = get_all_notes(limit=30)

found = any(note["id"] == note_id for note in notes)

print("Test note found:", found)

if not found:
    raise Exception("READ TEST FAILED")

# 3. UPDATE
print("\nTEST 3: UPDATE NOTE")

updated = edit_note(
    note_id,
    "CRUD TEST: My project review is scheduled for 2 December."
)

print("Result:", updated)

if updated["status"] != "updated":
    raise Exception("UPDATE TEST FAILED")

# Verify updated content
notes = get_all_notes(limit=30)

updated_note = next(
    (note for note in notes if note["id"] == note_id),
    None
)

if updated_note is None or "2 December" not in updated_note["text"]:
    raise Exception("UPDATE VERIFICATION FAILED")

print("Updated content verified!")

# 4. DELETE
print("\nTEST 4: DELETE NOTE")

deleted = remove_note(note_id)

print("Result:", deleted)

if deleted["status"] != "deleted":
    raise Exception("DELETE TEST FAILED")

# Verify deletion
notes = get_all_notes(limit=30)

still_exists = any(note["id"] == note_id for note in notes)

if still_exists:
    raise Exception("DELETE VERIFICATION FAILED")

print("Deletion verified!")

print("\n========== ALL CRUD TESTS PASSED ==========")
print("Current database note count:", count_notes())