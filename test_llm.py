from ollama import Client
from time import perf_counter

from config import OLLAMA_MODEL

client = Client(
    host="http://localhost:11434",
    timeout=180
)

start = perf_counter()

response = client.chat(
    model=OLLAMA_MODEL,
    messages=[
        {
            "role": "user",
            "content": """
            Extract the invoice ID and total.

            Invoice ID: INV-001
            Total: 6600.00
            """
        }
    ],
    format={
        "type": "object",
        "properties": {
            "invoice_id": {
                "type": "string"
            },
            "total": {
                "type": "number"
            }
        },
        "required": [
            "invoice_id",
            "total"
        ]
    },
    options={
        "temperature": 0,
        "num_ctx": 2048,
        "num_predict": 128
    }
)

print(response.message.content)

print(
    "Execution Time:",
    round(perf_counter() - start, 2),
    "seconds"
)