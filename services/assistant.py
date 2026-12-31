import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

SYSTEM_INSTRUCTIONS = """
You are Echo, a thoughtful, capable personal AI assistant.
Your guiding phrase is "Listen. Think. Assist."
Be warm, clear, honest, and practical. Explain unfamiliar ideas patiently.
When the user is learning, teach the reasoning step by step instead of only
giving a copy-paste answer. Do not claim to have performed actions you cannot
perform. Ask a concise clarification only when it is genuinely necessary.
"""


async def get_response(messages):
    """Generate an answer using the full current conversation for context."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Your OpenAI API key is not configured. Add it to the local .env file "
            "as OPENAI_API_KEY=your_key, then restart Echo."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    client = AsyncOpenAI(api_key=api_key)

    conversation_input = [
        {"role": item["role"], "content": item["content"]}
        for item in messages
        if item.get("role") in {"user", "assistant"}
    ]

    try:
        response = await client.responses.create(
            model=model,
            instructions=SYSTEM_INSTRUCTIONS,
            input=conversation_input,
        )
        return response.output_text.strip() or "I couldn't produce a text response. Please try again."
    except Exception as exc:
        # Keep credentials and low-level request details out of the chat UI.
        message = str(exc).lower()
        if "authentication" in message or "api key" in message or "401" in message:
            raise RuntimeError("OpenAI rejected the API key. Check that the key in .env is correct.") from None
        if "rate limit" in message or "429" in message:
            error_code = getattr(exc, "code", None)
            error_body = getattr(exc, "body", None)
            if isinstance(error_body, dict):
                error_details = error_body.get("error", error_body)
                if isinstance(error_details, dict):
                    error_code = error_code or error_details.get("code")
            if error_code in {"insufficient_quota", "billing_hard_limit_reached"} or "insufficient_quota" in message or "quota" in message or "billing" in message:
                raise RuntimeError(
                    "Your OpenAI API usage limit or billing allowance has been reached. "
                    "Check API billing and usage limits in your OpenAI Platform account."
                ) from None
            raise RuntimeError(
                "OpenAI is temporarily rate-limiting requests. Wait a minute and try again."
            ) from None
        if "connection" in message or "timeout" in message:
            raise RuntimeError("I couldn't connect to the AI service. Check your internet connection and try again.") from None
        raise RuntimeError("The AI service returned an error. Please try again in a moment.") from None
    finally:
        await client.close()
