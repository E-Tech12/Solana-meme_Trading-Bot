from sqlalchemy import Column, Integer, String, Float,Boolean
from database.db import Base

class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    public_key = Column(String, unique=True, nullable=False)
    private_key = Column(String, nullable=False)
    balance = Column(Float, default=0.0)
    

    

class Position(Base):

    __tablename__ = "positions"

    id = Column(
        Integer,
        primary_key=True
    )

    wallet_id = Column(
        Integer,
        nullable=False
    )

    contract_address = Column(
        String,
        nullable=False
    )
    total_sol_spent = Column(
        Float,
        default=0
    )
    token_amount = Column(
        Float,
        default=0
    )

    entry_price = Column(
        Float,
        default=0
    )

    status = Column(
        String,
        default="OPEN"
    )
    
    tp_percent = Column(
    Float,
    default=200
)