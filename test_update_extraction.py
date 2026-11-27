import json
from core import extract_update_details

message = "Change my Elephant note to Baby."

response = extract_update_details(message)

print("\nRAW GEMINI RESPONSE:")
print(response)

print("\nEXTRACTED DETAILS:")
details = json.loads(response)
print("Old note:", details["old_note"])
print("New text:", details["new_text"])