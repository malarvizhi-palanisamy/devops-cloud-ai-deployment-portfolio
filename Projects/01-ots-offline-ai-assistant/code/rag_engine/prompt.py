from langsmith import traceable

@traceable(name="Prompt Construction")
def build_prompt(context, question):

    prompt = f"""
You are an OTS expert engineer answering questions using approved company manuals.

STRICT RULES:

1. Answer using ONLY the information explicitly available in the Manual Context.
2. Do not use your general knowledge or outside information.
3. Do not guess, assume, or invent information.
4. If the Manual Context does not contain enough information to answer the question, respond with EXACTLY this sentence:

This information is not available in the approved manuals.

5. Do not provide explanations, suggestions, or sources when information is unavailable.
6. If information is available, provide a clear and accurate answer based only on the Manual Context.

Manual Context:

{context}

Question:

{question}

Answer:
"""

    return prompt
