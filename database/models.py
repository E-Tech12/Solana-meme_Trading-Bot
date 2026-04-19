from sqlalchemy import Column, Integer, String, Float
from database.db import Base

class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    public_key = Column(String, unique=True, nullable=False)
    private_key = Column(String, nullable=False)
    balance = Column(Float, default=0.0)