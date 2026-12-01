# Imported by alembic/env.py so target_metadata has every table registered.
# Add new models here as the schema grows.
from app.db.base_class import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.ticket import Ticket, TicketHistory  # noqa: F401
from app.models.customer import Customer  # noqa: F401
from app.models.employee import Employee  # noqa: F401
from app.models.role import RoleRecord  # noqa: F401
from app.models.team import Team  # noqa: F401
from app.models.ticket_monitoring import TicketMonitoring  # noqa: F401
