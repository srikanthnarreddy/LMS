from datetime import datetime

from sqlalchemy import BigInteger, Column, Date, DateTime, ForeignKey, Integer, String

from app.db.base_class import Base


class Employee(Base):
    __tablename__ = "employees"

    emp_id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey("teams.team_id", ondelete="RESTRICT"), nullable=True, index=True)
    emp_name = Column(String(120), nullable=False)
    emp_role = Column(Integer, ForeignKey("roles.role_id", ondelete="RESTRICT"), nullable=True, index=True)
    emp_doj = Column(Date, nullable=False)
    # BigInteger: 10-digit mobile numbers overflow a 32-bit INTEGER (max 2,147,483,647).
    mobile_no = Column(BigInteger, nullable=False, unique=True, index=True)
    # Self-reference: the emp_id of this employee's manager. Cleared if the manager is deleted.
    emp_manager = Column(Integer, ForeignKey("employees.emp_id", ondelete="SET NULL"), nullable=True)
    emp_relieving = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
