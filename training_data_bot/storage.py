from enum import Enum
import json
from pathlib import Path
from typing import Union
from .models import Dataset


class ExportFormat(str, Enum):
    JSONL = "jsonl"
    JSON = "json"


class DatabaseManager:
    """Manages state persistence."""
    async def close(self):
        pass


class DatasetExporter:
    """Packages finished datasets into JSONL or JSON files."""

    async def export(
        self,
        dataset: Dataset,
        output_path: Union[str, Path],
        format: ExportFormat = ExportFormat.JSONL,
    ) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        records = [
            {
                "id": str(ex.id),
                "input": ex.input_text,
                "output": ex.output_text,
                "task_type": ex.task_type.value,
                "quality_scores": ex.quality_scores,
            }
            for ex in dataset.examples
        ]

        if format == ExportFormat.JSON:
            path.write_text(json.dumps(records, indent=2), encoding="utf-8")
        else:
            lines = [json.dumps(r) for r in records]
            path.write_text("\n".join(lines), encoding="utf-8")

        return path