from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from .core.config import settings
from .core.exceptions import ConfigurationError, TrainingDataBotError
from .core.logging import get_logger
from .models import (
    Dataset,
    Document,
    DocumentType,
    ProcessingJob,
    ProcessingStatus,
    QualityReport,
    TaskType,
    TrainingExample,
)
from .sources import UnifiedLoader
from .decodo import DecodoClient
from .ai import AIClient
from .tasks import TaskManager
from .preprocessing import TextPreprocessor
from .evaluation import QualityEvaluator
from .storage import DatabaseManager, DatasetExporter, ExportFormat


class TrainingDataBot:
    """Main Training Data Bot class (The Factory Manager)."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = get_logger("training_data_bot")
        self.config = config or {}
        self._init_components()
        self.logger.info("Training Data Bot initialized successfully")

    def _init_components(self):
        """Initialize all bot components."""
        try:
            self.loader = UnifiedLoader()
            self.decodo_client = DecodoClient()
            self.ai_client = AIClient()
            self.task_manager = TaskManager()
            self.preprocessor = TextPreprocessor()
            self.evaluator = QualityEvaluator()
            self.exporter = DatasetExporter()
            self.db_manager = DatabaseManager()

            # State (Memory boxes)
            self.documents: Dict[UUID, Document] = {}
            self.datasets: Dict[UUID, Dataset] = {}
            self.jobs: Dict[UUID, ProcessingJob] = {}
        except Exception as e:
            raise ConfigurationError(f"Failed to initialize bot components: {e}")

    async def load_documents(
        self,
        sources: Union[str, Path, List[Union[str, Path]]],
        doc_types: Optional[List[DocumentType]] = None,
        **kwargs,
    ) -> List[Document]:
        """Superpower #1: Document Loading."""
        if isinstance(sources, (str, Path)):
            sources = [sources]

        documents: List[Document] = []
        for source in sources:
            source_str = str(source)
            if not source_str.startswith(("http://", "https://")) and Path(source_str).is_dir():
                dir_docs = await self.loader.load_directory(Path(source_str))
                documents.extend(dir_docs)
            else:
                doc = await self.loader.load_single(source)
                documents.append(doc)

        for doc in documents:
            self.documents[doc.id] = doc

        return documents

    async def process_documents(
        self,
        documents: Optional[List[Document]] = None,
        task_types: Optional[List[TaskType]] = None,
        quality_filter: bool = True,
        **kwargs,
    ) -> Dataset:
        """Superpower #2: Document Processing."""
        docs_to_process = documents or list(self.documents.values())
        tasks = task_types or [TaskType.QA_GENERATION]

        job = ProcessingJob(
            name="Dataset Creation Job",
            job_type="process_documents",
            status=ProcessingStatus.RUNNING,
            total_items=len(docs_to_process),
        )
        self.jobs[job.id] = job

        examples: List[TrainingExample] = []
        for doc in docs_to_process:
            chunks = self.preprocessor.chunk_document(
                doc, chunk_size=self.config.get("chunk_size", settings.DEFAULT_CHUNK_SIZE)
            )
            for chunk in chunks:
                for task_type in tasks:
                    inp, out = await self.ai_client.generate(chunk.content, task_type)
                    example = TrainingExample(
                        input_text=inp,
                        output_text=out,
                        task_type=task_type,
                        source_document_id=doc.id,
                        source_chunk_id=chunk.id,
                    )
                    score = self.evaluator.score_example(example)
                    example.quality_scores = {"overall": score}

                    if not quality_filter or score >= 0.7:
                        examples.append(example)
            job.processed_items += 1

        job.status = ProcessingStatus.COMPLETED
        dataset = Dataset(
            name="Generated Training Dataset",
            description="Training data curated by TrainingDataBot",
            examples=examples,
            total_examples=len(examples),
        )
        self.datasets[dataset.id] = dataset
        return dataset

    async def evaluate_dataset(
        self, dataset: Dataset, detailed_report: bool = True
    ) -> QualityReport:
        """Superpower #3: Quality Evaluation."""
        return await self.evaluator.evaluate_dataset(dataset, detailed_report)

    async def export_dataset(
        self,
        dataset: Dataset,
        output_path: Union[str, Path],
        format: ExportFormat = ExportFormat.JSONL,
        split_data: bool = True,
        **kwargs,
    ) -> Path:
        """Superpower #4: Export Dataset."""
        return await self.exporter.export(dataset, output_path, format=format)

    def get_statistics(self) -> Dict[str, Any]:
        """The Manager's Dashboard."""
        return {
            "documents": {
                "total": len(self.documents),
                "total_size": sum(doc.size for doc in self.documents.values()),
            },
            "datasets": {
                "total": len(self.datasets),
                "total_examples": sum(len(ds.examples) for ds in self.datasets.values()),
            },
            "jobs": {
                "total": len(self.jobs),
                "active": len(
                    [j for j in self.jobs.values() if j.status == ProcessingStatus.RUNNING]
                ),
            },
        }

    async def quick_process(
        self,
        source: Union[str, Path],
        output_path: Union[str, Path],
        task_types: Optional[List[TaskType]] = None,
        export_format: ExportFormat = ExportFormat.JSONL,
    ) -> Dataset:
        """One-Click Magic Express Lane."""
        documents = await self.load_documents([source])
        dataset = await self.process_documents(documents=documents, task_types=task_types)
        await self.export_dataset(
            dataset=dataset, output_path=output_path, format=export_format
        )
        return dataset

    async def cleanup(self):
        """Cleanup resources and close connections."""
        await self.db_manager.close()
        await self.decodo_client.close()
        await self.ai_client.close()
        self.logger.info("Bot cleanup completed")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.cleanup()