import uuid

from sqlalchemy import (
    String,
    DateTime,
    UniqueConstraint,
    ForeignKey,
    Text,
    JSON,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.database import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    filename: Mapped[str] = mapped_column(String(255), nullable=False)

    uploaded_by: Mapped[str | None] = mapped_column(String(100), nullable=True)

    department: Mapped[str | None] = mapped_column(String(100), nullable=True)

    document_type: Mapped[str] = mapped_column(String(50), nullable=False)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    status: Mapped[str] = mapped_column(
        String(50),
        default="uploaded",
        nullable=False
    )

    vector_document_id: Mapped[str] = mapped_column(
        String(36),
        unique = True,
        nullable = True,
        index = True
    )


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key= True, default = uuid.uuid4)
    title: Mapped[str | None] = mapped_column(String(255), nullable = True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone = True), server_default = func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default = func.now() , onupdate=func.now())
    messages: Mapped[list["Message"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True,index=True)
    conversation_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True),ForeignKey("conversations.id", ondelete="CASCADE"),nullable=False,index=True)
    role: Mapped[str] = mapped_column(String(20),nullable=False)
    content: Mapped[str] = mapped_column(Text,nullable=False)
    sources: Mapped[list[dict] | None] = mapped_column( JSON,nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True),server_default=func.now())
    conversation: Mapped["Conversation"] = relationship(back_populates="messages")
