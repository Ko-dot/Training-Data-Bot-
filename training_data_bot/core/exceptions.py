class TrainingDataBotError(Exception):
    """Base alarm system for the bot."""
    pass

class ConfigurationError(TrainingDataBotError):
    """Raised when component initialization fails."""
    pass

class DocumentLoadError(TrainingDataBotError):
    """Raised when a file or URL cannot be loaded."""
    def __init__(self, message: str, file_path: str = "", cause: Exception = None):
        super().__init__(message)
        self.file_path = file_path
        self.cause = cause