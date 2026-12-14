from .models import TaskType


class AIClient:
    """AI Brain that generates training pairs from text chunks."""

    async def generate(self, text: str, task_type: TaskType) -> tuple[str, str]:
        snippet = text.strip()[:120].replace("\n", " ")
        if task_type == TaskType.QA_GENERATION:
            input_text = f"Generate a question and answer from: {snippet}..."
            output_text = f"Q: What is the main point of this passage?\nA: {snippet}"
        elif task_type == TaskType.SUMMARIZATION:
            input_text = f"Summarize the following text: {snippet}..."
            output_text = f"Summary: {snippet}"
        elif task_type == TaskType.CLASSIFICATION:
            input_text = f"Classify the topic of: {snippet}..."
            output_text = "Category: General Knowledge"
        else:
            input_text = f"Process ({task_type.value}): {snippet}..."
            output_text = f"Processed output for: {snippet}"
        return input_text, output_text

    async def close(self):
        pass