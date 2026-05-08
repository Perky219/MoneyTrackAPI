from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from . import models, crud, database, schemas
import base64
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware
from .config import settings

# Configuración de seguridad
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

app = FastAPI()

# SessionMiddleware primero (quedará inner) para que CORSMiddleware sea el más externo
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="session_token"
)

# CORSMiddleware al último = más externo = procesa todas las peticiones primero
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=database.engine)

# Dependencia para obtener la DB
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependencia para obtener el usuario actual
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(status_code=401, detail="Cookie no encontrada")
    
    try:
        if token.startswith("Bearer "):
            token = token[7:]
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Token inválido")
            
        user = crud.get_user(db, user_id=int(user_id))
        if not user:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
            
        return user
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Error de token: {str(e)}")

# ===== Rutas de Autenticación =====
@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, response: Response, db: Session = Depends(get_db)):
    new_user = crud.register_user(db, user)
    expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        {"sub": str(new_user.id)},
        expires
    )
    response.set_cookie(
        "access_token",
        f"Bearer {token}",
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        path="/"
    )
    return new_user

@app.post("/login")
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not db_user:
        raise HTTPException(status_code=400, detail="Credenciales incorrectas")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(db_user.id)},
        expires_delta=access_token_expires
    )
    
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        path="/"
    )
    
    return {"message": "Login exitoso", "user": db_user}

@app.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logout exitoso"}

# ===== Rutas de Usuario =====
@app.get("/profile", response_model=schemas.UserOut)
def get_profile(current_user: models.Users = Depends(get_current_user)):
    return current_user

@app.put("/profile", response_model=schemas.UserOut)
def update_profile(
    updated_user: schemas.UserUpdate, 
    current_user: models.Users = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    return crud.update_user_profile(db, current_user, updated_user)

# ===== Rutas de Operaciones Financieras =====
@app.post("/expenses", response_model=schemas.FinancialRecordOut)
def create_expense(
    expense: schemas.ExpenseCreate, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.add_expense(db, expense, current_user.id)

@app.post("/incomes", response_model=schemas.IncomeOut)
def create_income(
    income: schemas.IncomeCreate, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.add_income(db, income, current_user.id)

@app.post("/savings", response_model=schemas.FinancialRecordOut)
def create_saving(
    saving: schemas.SavingCreate, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.add_saving(db, saving, current_user.id)

@app.post("/investments", response_model=schemas.FinancialRecordOut)
def create_investment(
    investment: schemas.InvestmentCreate, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.add_investment(db, investment, current_user.id)

# ===== Rutas de Consultas =====
@app.get("/records/{record_type}", response_model=List[schemas.FinancialRecordOut])
def get_records(
    record_type: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if start_date is None:
        start_date = datetime.utcnow() - timedelta(days=30)
    if end_date is None:
        end_date = datetime.utcnow()
    
    return crud.get_financial_records(
        db,
        user_id=int(current_user.id),
        record_type=record_type,
        start_date=start_date,
        end_date=end_date
    )

@app.get("/monthly-summary/{year}/{month}", response_model=schemas.MonthlySummary)
def complete_monthly_summary(
    year: int, 
    month: int, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_monthly_summary(db, current_user.id, year, month)

@app.post("/historical-data", response_model=schemas.HistoricalDataResponse)
def historical_data(
    request: schemas.HistoricalDataRequest, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_historical_data(db, current_user.id, request)

# ===== Rutas de Metas Financieras =====
@app.post("/goals/{goal_type}", response_model=schemas.GoalOut, status_code=status.HTTP_200_OK)
def set_goal(
    goal_type: str, 
    goal: schemas.GoalBase, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if goal_type not in ['expense', 'saving', 'investment']:
        raise HTTPException(status_code=400, detail="Tipo de meta no válido")
    
    db_goal = crud.set_financial_goal(db, goal, current_user.id, goal_type)
    if db_goal is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return db_goal

@app.delete("/goals/{goal_type}", status_code=204)
def delete_goal_endpoint(
    goal_type: str, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if goal_type not in ["expense", "saving", "investment"]:
        raise HTTPException(status_code=400, detail="Tipo de meta no válido")
    crud.delete_financial_goal(db, current_user.id, goal_type)
    return Response(status_code=204)

@app.get("/goals", response_model=List[schemas.GoalOut])
def get_goals(
    goal_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_goals(
        db,
        user_id=int(current_user.id),
        start_date=start_date,
        end_date=end_date,
        goal_type=goal_type
    )

# ===== Ruta de Importación CSV =====
@app.post("/import-csv")
def import_csv(
    file: UploadFile = File(...), 
    data_type: str = "expenses",
    current_user: models.Users = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    content = file.file.read()
    csv_data = base64.b64encode(content).decode('utf-8')
    return crud.import_csv_data(db, current_user.id, schemas.CSVImportRequest(
        data_type=data_type,
        csv_data=csv_data
    ))

# Función para crear tokens JWT
def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ===== Ruta de otros métodos =====
@app.put("/expenses/{expense_id}", response_model=schemas.FinancialRecordOut)
def edit_expense(
    expense_id: int,
    payload: schemas.ExpenseCreate,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updated = {
        "date":     payload.date,
        "amount":   payload.amount,
        "category": payload.category,
    }
    return crud.update_financial_record(db, 'expenses', expense_id, updated, current_user.id)

@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(
    expense_id: int,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crud.delete_financial_record(db, 'expenses', expense_id, current_user.id)
    return Response(status_code=204)

@app.put("/savings/{saving_id}", response_model=schemas.FinancialRecordOut)
def edit_saving(
    saving_id: int,
    payload: schemas.SavingCreate,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updated = {
        "date":     payload.date,
        "amount":   payload.amount,
        "category": payload.category,
    }
    return crud.update_financial_record(db, 'savings', saving_id, updated, current_user.id)

@app.delete("/savings/{saving_id}", status_code=204)
def delete_saving(
    saving_id: int,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crud.delete_financial_record(db, 'savings', saving_id, current_user.id)
    return Response(status_code=204)

@app.put("/investments/{investment_id}", response_model=schemas.FinancialRecordOut)
def edit_investment(
    investment_id: int,
    payload: schemas.InvestmentCreate,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updated = {
        "date":     payload.date,
        "amount":   payload.amount,
        "category": payload.category,
    }
    return crud.update_financial_record(db, 'investments', investment_id, updated, current_user.id)

@app.delete("/investments/{investment_id}", status_code=204)
def delete_investment(
    investment_id: int,
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crud.delete_financial_record(db, 'investments', investment_id, current_user.id)
    return Response(status_code=204)