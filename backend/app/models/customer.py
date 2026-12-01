from datetime import date, datetime

from sqlalchemy import BigInteger, CHAR, Column, Date, DateTime, Integer, String

from app.db.base_class import Base


class Customer(Base):
    __tablename__ = "customers"

    cust_id = Column(Integer, primary_key=True, autoincrement=True)
    cust_name = Column(String(120), nullable=False)
    # BigInteger: 10-digit mobile numbers overflow a 32-bit INTEGER (max 2,147,483,647).
    mobile_no = Column(BigInteger, nullable=False, unique=True, index=True)
    cust_profession = Column(CHAR(50), nullable=True)
    cust_salary_range = Column(Integer, nullable=True)
    cust_created_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
