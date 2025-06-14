from datetime import datetime
from typing import Optional
from sqlalchemy import VARCHAR, Column, Integer, String, DateTime, ForeignKey, Numeric, CheckConstraint, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column

Base = declarative_base()

class Users(Base):
    __tablename__ = 'Users'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    email: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String, nullable=False)

class Goals(Base):
    __tablename__ = 'Goals'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('Users.id'), nullable=False)
    date: Mapped[datetime] = mapped_column(default=func.now())
    type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False)
    value: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'type', 'date', name='uq_user_goal_type_date'),
        CheckConstraint("type IN ('saving', 'expense', 'investment')", name='check_goal_type'),
    )

class Income(Base):
    __tablename__ = 'Income'
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=func.now(), nullable=False)
    user_id = Column(Integer, ForeignKey('Users.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name='check_income_amount'),
    )

class Expenses(Base):
    __tablename__ = 'Expenses'
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=func.now(), nullable=False)
    user_id = Column(Integer, ForeignKey('Users.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    category = Column(VARCHAR(50), nullable=False)
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name='check_expense_amount'),
        CheckConstraint("category IN ('vivienda', 'alimentación', 'transporte', 'salud', 'educación', 'entretenimiento', 'ropa', 'otros')", 
                       name='check_expense_category'),
    )

class Savings(Base):
    __tablename__ = 'Savings'
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=func.now(), nullable=False)
    user_id = Column(Integer, ForeignKey('Users.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    category = Column(VARCHAR(50), nullable=False)
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name='check_saving_amount'),
        CheckConstraint("category IN ('fondo de emergencia', 'jubilación', 'vacaciones', 'mantenimiento', 'otros')", 
                       name='check_saving_category'),
    )

class Investments(Base):
    __tablename__ = 'Investments'
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=func.now(), nullable=False)
    user_id = Column(Integer, ForeignKey('Users.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    category = Column(VARCHAR(50), nullable=False)
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name='check_investment_amount'),
        CheckConstraint("category IN ('fondo de inversión', 'acciones', 'bienes raíces', 'cripto', 'negocio', 'otros')", 
                       name='check_investment_category'),
    )