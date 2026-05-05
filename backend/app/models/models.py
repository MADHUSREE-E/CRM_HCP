from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    specialty = Column(String(100))
    institution = Column(String(200))
    email = Column(String(200))
    phone = Column(String(50))
    territory = Column(String(100))
    npi_number = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=True)
    # Snapshot of the HCP's name at the time of the interaction. We store this
    # separately from the joined HCP record so the user can correct the name
    # via chat (e.g. "Change the name to Dr. Patel") and have the change
    # persist even if no HCP record exists for the new name yet.
    hcp_name = Column(String(200))
    rep_name = Column(String(200))
    interaction_type = Column(String(50))
    interaction_date = Column(DateTime)
    location = Column(String(300))
    attendees = Column(JSON, default=list)
    products_discussed = Column(JSON, default=list)
    topics_discussed = Column(Text)
    materials_shared = Column(JSON, default=list)
    samples_distributed = Column(JSON, default=list)
    objectives = Column(Text)
    notes = Column(Text)
    ai_summary = Column(Text)
    sentiment = Column(String(20))
    follow_up_actions = Column(JSON, default=list)
    next_steps = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
