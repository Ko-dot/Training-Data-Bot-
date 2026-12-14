from ..models import TaskTemplate, TaskType


class QAGenerator:
    task_type = TaskType.QA_GENERATION


class ClassificationGenerator:
    task_type = TaskType.CLASSIFICATION


class SummarizationGenerator:
    task_type = TaskType.SUMMARIZATION


class TaskManager:
    """Organizes task templates and workflows."""

    def __init__(self):
        self.templates = {
            TaskType.QA_GENERATION: TaskTemplate(
                name="Default QA",
                task_type=TaskType.QA_GENERATION,
                description="Creates question-answer pairs",
                prompt_template="Create Q&A from: {text}",
            ),
            TaskType.SUMMARIZATION: TaskTemplate(
                name="Default Summary",
                task_type=TaskType.SUMMARIZATION,
                description="Creates short summaries",
                prompt_template="Summarize: {text}",
            ),
            TaskType.CLASSIFICATION: TaskTemplate(
                name="Default Classification",
                task_type=TaskType.CLASSIFICATION,
                description="Categorizes text",
                prompt_template="Classify: {text}",
            ),
        }