from datetime import datetime
from typing import Dict, List, Literal, Annotated, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, field_validator, StringConstraints, Field, ValidationInfo
from uuid import UUID

class UserBase(BaseModel):
    username: Annotated[str, StringConstraints(max_length=50)] | None = None
    email: EmailStr

class UserCreate(UserBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 10:
            raise ValueError("Password must be at least 10 characters long")
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if all(c.isalnum() for c in v):
            raise ValueError("Password must contain at least one special character")
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserOut(BaseModel):
    id: UUID  
    username: str | None
    email: EmailStr

    class Config:
        model_config = ConfigDict(from_attributes=True) 

# ===== Financial Data Schemas =====
class FinancialRecordBase(BaseModel):
    date: datetime
    amount: Annotated[float, Field(ge=0)]
    user_id: int

class IncomeOut(BaseModel):
    date: datetime
    user_id: int
    amount: float

    class Config:
        from_attributes = True

class IncomeCreate(FinancialRecordBase):
    pass

class ExpenseCreate(FinancialRecordBase):
    category: Annotated[
        str,
        StringConstraints(pattern=r'^(vivienda|alimentación|transporte|salud|educación|entretenimiento|ropa|otros)$')
    ]

class SavingCreate(FinancialRecordBase):
    category: Annotated[
        str,
        StringConstraints(pattern=r'^(fondo de emergencia|jubilación|vacaciones|mantenimiento|otros)$')
    ]

class InvestmentCreate(FinancialRecordBase):
    category: Annotated[
        str,
        StringConstraints(pattern=r'^(fondo de inversión|acciones|bienes raíces|cripto|negocio|otros)$')
    ]

class FinancialRecordOut(BaseModel):
    date: datetime
    user_id: int
    amount: float
    category: str

    class Config:
        from_attributes = True

# ===== Goal Schemas =====
class GoalBase(BaseModel):
    date: datetime
    value: Annotated[float, Field(ge=0, le=100)]

class ExpenseGoalCreate(GoalBase):
    type: Literal['expense'] = 'expense'

class SavingGoalCreate(GoalBase):
    type: Literal['saving'] = 'saving'

class InvestmentGoalCreate(GoalBase):
    type: Literal['investment'] = 'investment'

class GoalOut(GoalBase):
    type: str
    user_id: int

    class Config:
        from_attributes = True


# ===== Dashboard Schemas =====
class MonthlySummary(BaseModel):
    total_income: float
    total_expenses: float
    total_savings: float
    total_investments: float
    expense_goal_percentage: float
    saving_goal_percentage: float
    investment_goal_percentage: float
    expense_by_category: Dict[str, float]
    saving_by_category: Dict[str, float]
    investment_by_category: Dict[str, float]

class HistoricalDataRequest(BaseModel):
    data_type: Annotated[
        str,
        StringConstraints(pattern=r'^(income|expenses|savings|investments|expense_goals|saving_goals|investment_goals)$')
    ]
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class HistoricalDataPoint(BaseModel):
    date: datetime
    value: float
    goal_met: bool | None = None

class HistoricalDataResponse(BaseModel):
    data_points: List[HistoricalDataPoint]

# ===== CSV Import Schemas =====
class CSVImportRequest(BaseModel):
    data_type: Annotated[
        str,
        StringConstraints(pattern=r'^(income|expenses|savings|investments|expense_goals|saving_goals|investment_goals)$')
    ]
    csv_data: str

class CSVImportResponse(BaseModel):
    imported_records: int
    failed_records: int
    errors: List[str] = []