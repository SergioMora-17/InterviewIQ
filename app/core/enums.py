from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    recruiter = "recruiter"
    candidate = "candidate"


class QuestionCategory(str, Enum):
    python = "python"
    sql = "sql"
    backend = "backend"
    apis = "apis"
    logic = "logic"


class DifficultyLevel(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class AttemptStatus(str, Enum):
    in_progress = "in_progress"
    completed = "completed"
    expired = "expired"
