from crewai import LLM


llm = LLM(
    model="qwen2.5:1.5b",
    custom_openai=True,
    base_url="http://127.0.0.1:11434/v1",
    api_key="ollama",
    temperature=0.1,
    max_tokens=400,
    timeout=180
)


if __name__ == "__main__":

    response = llm.call(
        "Say hello in one sentence."
    )

    print(response)