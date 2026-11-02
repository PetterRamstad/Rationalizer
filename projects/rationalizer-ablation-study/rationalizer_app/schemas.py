from pydantic import BaseModel, Field


class StartSessionRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )


class GenerateRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    condition: str
    item_id: str = Field(min_length=1, max_length=64)
    item_text: str = Field(min_length=1, max_length=2000)
    rating: int = Field(ge=1, le=7)
    scale_labels: str = "1 = strongly disagree; 7 = strongly agree"
    task_context: str = Field(default="", max_length=5000)
    behavior_notes: str = Field(default="", max_length=5000)
    self_input: str = Field(default="", max_length=5000)
    chosen_rationales: list[str] = Field(default_factory=list)
    rejected_rationales: list[str] = Field(default_factory=list)
    generation_id: str | None = Field(default=None, min_length=1, max_length=64)
    speculative: bool = False


class GenerationControlRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    condition: str
    item_id: str = Field(min_length=1, max_length=64)
    generation_id: str = Field(min_length=1, max_length=64)


class SaveResponseRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    condition: str
    item_id: str = Field(min_length=1, max_length=64)
    item_text: str = Field(min_length=1, max_length=2000)
    rating: int = Field(ge=1, le=7)
    self_input_to_model: str = Field(default="", max_length=5000)
    pre_display_text: str = Field(default="", max_length=5000)
    final_text: str = Field(default="", max_length=5000)
    selected_rationales: list[str] = Field(default_factory=list)
    not_selected_rationales: list[str] = Field(default_factory=list)
    outcome_ratings: dict[str, int | str | None] = Field(default_factory=dict)
    time_to_first_character_ms: int | None = Field(default=None, ge=0)
    reflection_wait_ms: int = Field(default=0, ge=0)
    generation_ms: int = Field(default=0, ge=0)
    elapsed_ms: int = Field(ge=0)
    task_actions: list[dict] = Field(default_factory=list)
    task_duration_ms: int = Field(default=0, ge=0)
    trial_position: int = Field(ge=0, le=4)


class EventRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    condition: str
    item_id: str = Field(min_length=1, max_length=64)
    event_type: str = Field(min_length=1, max_length=80)
    payload: dict = Field(default_factory=dict)


class SessionFeedbackRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    answers: dict[str, str] = Field(default_factory=dict)


class AdminTechnicalIssueRequest(BaseModel):
    category: str = Field(
        min_length=3,
        max_length=64,
        pattern=r"^(browser_interruption|participant_requested_break|model_unavailable|generation_error|interface_error|other)$",
    )


class AdminRegisterParticipantRequest(BaseModel):
    participant_code: str = Field(
        min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )


class AdminLoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=1, max_length=1024)


class AdminResetRequest(BaseModel):
    confirmation: str = Field(min_length=1, max_length=128)
