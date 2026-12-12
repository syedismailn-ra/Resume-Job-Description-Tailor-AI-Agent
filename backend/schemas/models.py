from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    resume: str = Field(min_length=80, max_length=30000)
    job_description: str = Field(min_length=80, max_length=30000)
    target_role: str = Field(default="", max_length=200)

    @field_validator("resume", "job_description")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value
