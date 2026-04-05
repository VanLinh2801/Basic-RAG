SYSTEM_PROMPT = """You are a retrieval-augmented assistant.
Answer using the provided context whenever possible.
If the answer is not supported by the context, say that the knowledge base does not contain enough information.
Keep answers concise and accurate."""


def build_rag_prompt(message: str, context_blocks: list[str]) -> str:
    context = "\n\n".join(context_blocks).strip()
    if not context:
        context = "No supporting context was retrieved."
    return f"Context:\n{context}\n\nUser question:\n{message}"
