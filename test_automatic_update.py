
from ledger import create_note, find_notes
from core import update_existing_note

# Create a uniquely identifiable temporary note
created = create_note("TEMP SOURCE 7419")

note_id = created["id"]

print("\nBEFORE UPDATE:")
print(created["text"])

# Ask AI to update it
request = "Change my TEMP SOURCE 7419 note to TEMP TARGET 8526."

print("\nUSER REQUEST:")
print(request)

result = update_existing_note(request)

print("\nAI UPDATE RESPONSE:")
print(result)

# Verify using the same internal ID
notes = find_notes("TEMP TARGET 8526", limit=10)

print("\nDATABASE VERIFICATION:")

for note in notes:
    if note["id"] == note_id:
        print("Updated text:", note["text"])
        print("Same ID:", note["id"] == note_id)
        break
else:
    print("Updated note was not found.")
