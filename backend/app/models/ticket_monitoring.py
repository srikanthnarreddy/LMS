import datetime as dt

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text

from app.db.base_class import Base


class TicketMonitoring(Base):
    __tablename__ = "ticket_monitoring"

    tm_id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String(50), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.cust_id", ondelete="RESTRICT"), nullable=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.role_id", ondelete="RESTRICT"), nullable=True, index=True)
    cust_mobile_no = Column(String(20), nullable=True)
    team_id = Column(Integer, ForeignKey("teams.team_id", ondelete="RESTRICT"), nullable=True, index=True)
    status = Column(Text, nullable=False)
    handler_id = Column(Integer, ForeignKey("employees.emp_id", ondelete="RESTRICT"), nullable=True, index=True)
    comments = Column(String(500), nullable=True)
    date = Column(Date, nullable=False, default=dt.date.today)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)
