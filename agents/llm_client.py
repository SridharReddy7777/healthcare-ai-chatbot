
import ollama

from config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    LLM_TEMPERATURE,
    LLM_CONTEXT_SIZE,
    LLM_TIMEOUT
)


class LLMClient:

    def __init__(self):
        self.client = ollama.Client(
            host=OLLAMA_HOST,
            timeout=LLM_TIMEOUT
        )

        self.model = OLLAMA_MODEL

    def generate(self, prompt):

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            stream=False,
            options={
                "temperature": LLM_TEMPERATURE,
                "num_ctx": LLM_CONTEXT_SIZE,
                "num_predict": 256
            }
        )

        return response.response.strip()

    def check_connection(self):

        models = self.client.list()

        return any(
            model.model == self.model
            for model in models.models
        )


if __name__ == "__main__":

    llm = LLMClient()

    print("Testing Ollama connection...")
    print("Model available:", llm.check_connection())

    response = llm.generate(
        "Generate a DuckDB SQL query to count "
        "all records in reporting.claim_summary. "
        "Return only SQL."
    )

    print("\nAI Generated Response:")
    print(response)
