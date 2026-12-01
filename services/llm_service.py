from ollama import Client

from config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
    LLM_CONTEXT_LENGTH
)

from schemas.invoice_schema import (
    InvoiceExtractionResult
)


client = Client(
    host=OLLAMA_HOST,
    timeout=LLM_TIMEOUT
)


def generate_structured_response(
    system_prompt,
    user_prompt,
    response_schema=InvoiceExtractionResult
):

    response = client.chat(
        model=OLLAMA_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        format=response_schema.model_json_schema(),

        options={
            "temperature": LLM_TEMPERATURE,
            "num_ctx": LLM_CONTEXT_LENGTH
        },

        stream=False
    )

    return response.message.content