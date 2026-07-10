import os
import time
from dotenv import load_dotenv
from google import genai

# =====================================================
# LOAD API KEY
# =====================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found in .env file."
    )

# =====================================================
# GEMINI CLIENT
# =====================================================

client = genai.Client(
    api_key=api_key
)

# Model is defined once here so it's easy to change in one place.
# NOTE: "gemini-2.5-flash-lite" is NOT available to newer API keys/
# accounts (Google restricts it to existing users only) and will
# 404. Stick with "gemini-2.5-flash" unless you've confirmed a
# specific alternative (e.g. "gemini-3.1-flash-lite") works with
# your own API key first.
MODEL_NAME = "gemini-2.5-flash"


# =====================================================
# GENERATE RESPONSE
# =====================================================

def generate_response(prompt, retries=2, backoff_seconds=4):
    """
    Calls Gemini API and returns the text response.

    - Retries automatically on quota/rate-limit errors (HTTP 429),
      waiting a bit longer each time.
    - Returns a friendly, non-technical message on failure instead
      of crashing the app or showing raw JSON errors.
    """

    last_error = None

    for attempt in range(retries + 1):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

            return response.text

        except Exception as e:

            last_error = e
            error_text = str(e)

            # Detect quota / rate-limit errors (HTTP 429) without
            # depending on a specific exception class, since the
            # google-genai SDK's exception types can vary by version.
            is_quota_error = (
                "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
                or "quota" in error_text.lower()
            )

            # Detect transient server-side overload errors (HTTP 503),
            # which Google explicitly says are usually temporary and
            # worth retrying — same treatment as quota errors below.
            is_overload_error = (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "overloaded" in error_text.lower()
                or "high demand" in error_text.lower()
            )

            is_retryable = is_quota_error or is_overload_error

            # Detect "model not found / not available" errors (HTTP 404).
            # These are NOT worth retrying (the model name is simply
            # wrong or unavailable for this API key), so we fail fast
            # with a clear message instead of burning retries on it.
            is_model_error = (
                "404" in error_text
                or "NOT_FOUND" in error_text
                or "is no longer available" in error_text.lower()
            )

            if is_retryable and attempt < retries:
                # Wait a bit longer each retry, then try again.
                time.sleep(backoff_seconds * (attempt + 1))
                continue

            if is_model_error:
                return (
                    f"⚠️ **The AI model `{MODEL_NAME}` isn't available for this API key.**\n\n"
                    "This usually means the model name is outdated or restricted "
                    "for new accounts. Please check the current model list at "
                    "[ai.google.dev/gemini-api/docs/models]"
                    "(https://ai.google.dev/gemini-api/docs/models) and update "
                    "`MODEL_NAME` in `utils.py`."
                )

            if is_quota_error:
                return (
                    "⏳ **Daily free quota is used up for now.**\n\n"
                    "The Gemini free plan allows a limited number of "
                    "requests per day. Please wait a while and try "
                    "again, or ask your developer to enable billing "
                    "for higher limits.\n\n"
                    "[More info on Gemini API rate limits]"
                    "(https://ai.google.dev/gemini-api/docs/rate-limits)"
                )

            if is_overload_error:
                return (
                    "🚦 **Gemini's servers are busy right now.**\n\n"
                    "This is a temporary issue on Google's side, not "
                    "something wrong with the app. Please wait a few "
                    "seconds and try again."
                )

            # Any other (non-quota, non-overload) error
            return (
                "⚠️ Something went wrong while generating the response. "
                "Please try again in a moment.\n\n"
                f"_Technical detail: {error_text}_"
            )

    # Should not normally reach here, but just in case:
    return f"⚠️ Error: {last_error}"


# =====================================================
# DOWNLOAD FILE NAME
# =====================================================

def get_download_filename(topic, activity):

    topic = topic.replace(" ", "_")

    activity = activity.replace(" ", "_")

    return f"{topic}_{activity}.txt"


# =====================================================
# LEARNING TIPS
# =====================================================

def get_learning_tips():

    return [

        "📖 Learn one concept every day.",

        "💻 Practice coding regularly.",

        "📝 Make your own notes.",

        "🎯 Understand before memorizing.",

        "🚀 Build small projects.",

        "📚 Revise weekly.",

        "💡 Ask questions whenever you're confused.",

        "⭐ Learn with real-life examples.",

        "😊 Don't fear mistakes. They help you learn.",

        "🔥 Consistency is the key to success."

    ]


# =====================================================
# ABOUT APP
# =====================================================

APP_INFO = """
## 🤖 AI Learning Buddy

Learn anything with AI.

### Features

✅ Beginner Friendly

✅ Step-by-Step Learning

✅ ChatGPT Style Conversation

✅ Python Code

✅ Notes

✅ Quiz

✅ Interview Questions

✅ Practice Questions

✅ Download Notes

---

👩‍💻 Developer

**Harshitha**
"""