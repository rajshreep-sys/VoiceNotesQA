from core import classify_intent

test_messages = [
    "Change my Elephant note to Baby.",
    "Update Elephant to Baby.",
    "Edit my meeting note.",
    "Modify my assignment note."
]

for message in test_messages:
    result = classify_intent(message)
    print(f"Message: {message}")
    print(f"Intent: {result}")
    print("-" * 40)