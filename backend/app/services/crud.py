from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models import HCPProfile, Interaction
from app.schemas.interaction import InteractionCreate, InteractionUpdate


def get_or_create_hcp_profile(db: Session, hcp_name: str) -> HCPProfile:
    profile = db.scalar(select(HCPProfile).where(HCPProfile.hcp_name == hcp_name))
    if profile:
        return profile

    profile = HCPProfile(hcp_name=hcp_name)
    db.add(profile)
    db.flush()
    return profile


def create_interaction(db: Session, payload: InteractionCreate) -> Interaction:
    profile = get_or_create_hcp_profile(db, payload.hcp_name)
    interaction = Interaction(**payload.model_dump(), hcp_profile_id=profile.id)
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def list_interactions(db: Session) -> list[Interaction]:
    return list(db.scalars(select(Interaction).order_by(desc(Interaction.interaction_datetime))).all())


def get_interaction(db: Session, interaction_id: int) -> Interaction | None:
    return db.get(Interaction, interaction_id)


def update_interaction(db: Session, interaction: Interaction, payload: InteractionUpdate) -> Interaction:
    update_data = payload.model_dump(exclude_unset=True)

    if "hcp_name" in update_data:
        profile = get_or_create_hcp_profile(db, update_data["hcp_name"])
        interaction.hcp_profile_id = profile.id

    for key, value in update_data.items():
        setattr(interaction, key, value)

    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def get_hcp_interactions(db: Session, hcp_name: str, limit: int = 5) -> list[Interaction]:
    stmt = (
        select(Interaction)
        .where(Interaction.hcp_name == hcp_name)
        .order_by(desc(Interaction.interaction_datetime))
        .limit(limit)
    )
    return list(db.scalars(stmt).all())
