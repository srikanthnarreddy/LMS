# Imported by alembic/env.py so target_metadata has every table registered.
# Add new models here as the schema grows.
from app.db.base_class import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.ticket import Ticket, TicketHistory  # noqa: F401
from app.models.customer import Customer  # noqa: F401
