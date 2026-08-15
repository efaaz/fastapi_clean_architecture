import enum
import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy import Enum as sqlEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from ..database.core import Base


class Priority(enum.Enum):
    Normal = 0
    Low = 1
    Medium = 2
    High = 3
    Top = 4


class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    description: Mapped[str] = mapped_column(String, nullable=False)

    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    is_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=lambda: datetime.now(UTC)
    )

    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    priority: Mapped[Priority] = mapped_column(
        sqlEnum(Priority), nullable=False, default=Priority.Medium
    )

    def __repr__(self):
        return (
            f"<Todo(description='{self.description}',"
            f"due_date='{self.due_date}',"
            f"is_completed={self.is_completed})>"
        )
