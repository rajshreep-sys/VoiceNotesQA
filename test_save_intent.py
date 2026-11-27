
from core import classify_intent

message = "I purchased watermelon yesterday."

result = classify_intent(message)

print("\nUSER MESSAGE:", message)
print("DETECTED INTENT:", result)

if result == "SAVE":
    print("PASS: Message will enter the database save workflow.")
else:
    print("FAIL: Message will NOT enter the database save workflow.")
