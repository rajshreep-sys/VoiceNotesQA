from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TIMEOUT


# Initialize Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=GEMINI_TIMEOUT,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)


print("=" * 45)
print("VOICE NOTES QA - GEMINI CONNECTION TEST")
print("=" * 45)

print(f"Provider: Google")
print(f"Model: {GEMINI_MODEL}")
print("Connecting to Gemini...")


try:

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents="Reply with exactly: SUCCESS",
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_level="LOW"
            ),
            max_output_tokens=20
        )
    )

    if response.text:
        print("\nGEMINI CONNECTION SUCCESSFUL!")
        print("Response:", response.text)
    else:
        print("\nGemini returned an empty response.")

except Exception as error:

    print("\nGEMINI CONNECTION FAILED")
    print("Error type:", type(error).__name__)
    print("Error details:", error)


print("\nTest completed.")