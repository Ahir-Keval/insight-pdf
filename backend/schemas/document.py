from pydantic import BaseModel, Field
from typing import Literal,List


class ChatMessage(BaseModel):
    role: Literal["user","assistant"]
    content: str


# -----------------------------
# Base Schema
# -----------------------------
class DocumentBase(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=100,
        examples=["Cleaning SOP"]
    )

    description: str = Field(
        min_length=10,
        max_length=500,
        examples=["Standard operating procedure for cleaning equipment."]
    )

    department: Literal[
        "QA",
        "QC",
        "Production",
        "Warehouse"
    ]

    document_type: Literal[
        "SOP",
        "BMR",
        "Validation",
        "Specification"
    ]

    version: str = Field(
        default="1.0",
        examples=["1.0"]
    )

    status: Literal[
        "Draft",
        "Review",
        "Approved"
    ] = "Draft"

    file_url: str | None = None
    is_processed: bool = False
    chats: List[ChatMessage] = []


# -----------------------------
# Create Schema
# -----------------------------
class DocumentCreate(DocumentBase):
    pass


# -----------------------------
# Update Schema
# -----------------------------
class DocumentUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        min_length=10,
        max_length=500
    )

    department: Literal[
        "QA",
        "QC",
        "Production",
        "Warehouse"
    ] | None = None

    document_type: Literal[
        "SOP",
        "BMR",
        "Validation",
        "Specification"
    ] | None = None

    version: str | None = Field(
        default=None
    )

    status: Literal[
        "Draft",
        "Review",
        "Approved"
    ] | None = None

    is_processed: bool | None = None


# -----------------------------
# Response Schema
# -----------------------------
class DocumentResponse(DocumentBase):
    id: str
    
class QuestionRequest(BaseModel):
    question : str


    