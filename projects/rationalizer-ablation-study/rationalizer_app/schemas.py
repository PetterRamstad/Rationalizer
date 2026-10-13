from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    participant_code: str = Field(min_length=1, max_length=64)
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


class SaveResponseRequest(BaseModel):
    participant_code: str = Field(min_length=1, max_length=64)
    condition: str
    item_id: str
    item_text: str
    rating: int = Field(ge=1, le=7)
    self_input: str = ""
    final_text: str = ""
    selected_rationales: list[str] = Field(default_factory=list)
    rejected_rationales: list[str] = Field(default_factory=list)
    ignored_rationales: list[str] = Field(default_factory=list)
    elapsed_ms: int = Field(ge=0)
    reflection_ms: int = Field(ge=0, default=0)


class EventRequest(BaseModel):
    participant_code: str = Field(min_length=1, max_length=64)
    condition: str
    item_id: str = Field(min_length=1, max_length=64)
    event_type: str = Field(min_length=1, max_length=80)
    payload: dict = Field(default_factory=dict)
