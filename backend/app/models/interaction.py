from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    hcp_profile_id: Mapped[int | None] = mapped_column(ForeignKey("hcp_profiles.id"), nullable=True, index=True)
    hcp_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    interaction_type: Mapped[str] = mapped_column(String(100), nullable=False)
    interaction_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    attendees: Mapped[str | None] = mapped_column(Text, nullable=True)
    topics_discussed: Mapped[str | None] = mapped_column(Text, nullable=True)
    materials_shared: Mapped[str | None] = mapped_column(Text, nullable=True)
    samples_distributed: Mapped[str | None] = mapped_column(Text, nullable=True)
    sentiment: Mapped[str] = mapped_column(String(50), nullable=False, default="Neutral")
    outcomes: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_actions: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    hcp_profile = relationship("HCPProfile", back_populates="interactions")
