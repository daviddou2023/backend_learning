from pydantic import BaseModel, Field

class TaskRequest(BaseModel):
    task_name: str = Field(min_length=1, max_length=100)

class TaskResponse(BaseModel):
    message: str
    entered: bool