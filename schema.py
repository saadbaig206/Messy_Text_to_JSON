from pydantic import BaseModel, ConfigDict


class Extracted(BaseModel):
    # Require the declared types and reject unknown fields.
    model_config = ConfigDict(strict=True, extra="forbid")

    # The default None lets missing facts appear as null in the output.
    job_title: str | None = None
    company: str | None = None
    location: str | None = None
    work_mode: str | None = None
    employment_type: str | None = None
    compensation: str | None = None
    skills: list[str] | None = None
    application_contact: str | None = None
