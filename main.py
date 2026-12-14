import asyncio
from pathlib import Path
from training_data_bot import TrainingDataBot, TaskType


async def main():
    # Create a sample text file to test immediately
    sample_file = Path("sample_notes.txt")
    sample_file.write_text(
        "Python is a high-level programming language. "
        "It is widely used for AI, data science, and web automation.",
        encoding="utf-8",
    )

    # Run the bot using the async context manager from Step 2
    async with TrainingDataBot() as bot:
        # You can pass .txt, .pdf, .docx, .csv, .json, folders, or URLs
        documents = await bot.load_documents(["sample_notes.txt"])

        dataset = await bot.process_documents(
            documents=documents,
            task_types=[TaskType.QA_GENERATION, TaskType.SUMMARIZATION],
        )

        report = await bot.evaluate_dataset(dataset)
        if report.passed:
            output_file = await bot.export_dataset(dataset, "output/training_data.jsonl")
            print(f"Saved dataset to: {output_file}")
            print("Stats:", bot.get_statistics())


if __name__ == "__main__":
    asyncio.run(main())