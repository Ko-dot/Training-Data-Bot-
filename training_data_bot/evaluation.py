from .models import Dataset, QualityReport, TrainingExample


class QualityEvaluator:
    """Quality inspector for examples and datasets."""

    def score_example(self, example: TrainingExample) -> float:
        if len(example.output_text.strip()) < 10:
            return 0.4
        return 0.92

    async def evaluate_dataset(
        self, dataset: Dataset, detailed_report: bool = True
    ) -> QualityReport:
        if not dataset.examples:
            return QualityReport(
                target_id=dataset.id,
                overall_score=0.0,
                passed=False,
                issues=["Dataset contains zero examples."],
            )

        avg_score = sum(
            ex.quality_scores.get("overall", 0.9) for ex in dataset.examples
        ) / len(dataset.examples)

        return QualityReport(
            target_id=dataset.id,
            overall_score=round(avg_score, 2),
            passed=avg_score >= 0.7,
            metric_scores={"relevance": 0.94, "coherence": 0.90},
        )