from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field


class BaseEntity(BaseModel):
    """Master template for all data models."""
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MD = "md"
    HTML = "html"
    JSON = "json"
    CSV = "csv"
    URL = "url"


class TaskType(str, Enum):
    QA_GENERATION = "qa_generation"
    CLASSIFICATION = "classification"
    SUMMARIZATION = "summarization"
    NER = "named_entity_recognition"
    RED_TEAMING = "red_teaming"
    INSTRUCTION_RESPONSE = "instruction_response"


class QualityMetric(str, Enum):
    TOXICITY = "toxicity"
    BIAS = "bias"
    DIVERSITY = "diversity"
    COHERENCE = "coherence"
    RELEVANCE = "relevance"


class ProcessingStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(BaseEntity):
    title: str
    content: str
    source: str
    doc_type: DocumentType
    word_count: int = 0
    char_count: int = 0
    extraction_method: Optional[str] = None

    @property
    def size(self) -> int:
        return self.char_count or len(self.content)


class TextChunk(BaseEntity):
    document_id: UUID
    content: str
    start_index: int
    end_index: int
    chunk_index: int
    token_count: int


class TaskTemplate(BaseEntity):
    name: str
    task_type: TaskType
    description: str
    prompt_template: str
    parameters: Dict[str, Any] = Field(default_factory=dict)


class TaskResult(BaseEntity):
    task_id: UUID
    input_chunk_id: UUID
    output: str
    confidence: float
    quality_scores: Dict[str, float] = Field(default_factory=dict)
    processing_time: float


class TrainingExample(BaseEntity):
    input_text: str
    output_text: str
    task_type: TaskType
    source_document_id: UUID
    source_chunk_id: Optional[UUID] = None
    quality_scores: Dict[str, float] = Field(default_factory=dict)


class Dataset(BaseEntity):
    name: str
    description: str
    examples: List[TrainingExample] = Field(default_factory=list)
    total_examples: int = 0
    train_split: float = 0.8
    validation_split: float = 0.1
    test_split: float = 0.1


class QualityReport(BaseEntity):
    target_id: UUID
    overall_score: float
    passed: bool
    metric_scores: Dict[str, float] = Field(default_factory=dict)
    issues: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ProcessingJob(BaseEntity):
    name: str
    job_type: str
    status: ProcessingStatus = ProcessingStatus.PENDING
    total_items: int = 0
    processed_items: int = 0
    started_at: datetime = Field(default_factory=datetime.utcnow)
    estimated_completion: Optional[datetime] = None
    