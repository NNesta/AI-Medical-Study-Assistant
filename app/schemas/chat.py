from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="The student's message / question.",
        examples=["What is the difference between Type 1 and Type 2 diabetes?"],
    )
    session_id: str | None = Field(
        default=None,
        description=(
            "ID of an existing conversation. Leave empty to start a new "
            "conversation - a new session_id will be generated and returned."
        ),
    )


class ChatResponse(BaseModel):
    session_id: str = Field(
        ..., description="Use this ID to continue the conversation."
    )
    reply: str = Field(..., description="The assistant's reply.")
    turn_count: int = Field(
        ..., description="Number of user messages sent so far in this session."
    )
