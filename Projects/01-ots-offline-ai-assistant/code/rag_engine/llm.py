from ollama import Client
from backend.config import settings
from langsmith import traceable

client = Client(host="http://host.docker.internal:11434")


@traceable(name="Ollama Qwen Generation")
def ask_llm(prompt):
    result = client.chat(
        model= settings.LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return result["message"]["content"]
