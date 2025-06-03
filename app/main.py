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

# Configuración de seguridad
SECRET_KEY = "super-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60

app = FastAPI()

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Para el frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware para sesiones
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="session_token"
)

models.Base.metadata.create_all(bind=database.engine)

# Dependencia para obtener la DB
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependencia para obtener el usuario actual (ahora con cookies)
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    print(f"Token from cookie: {token}")  # Debug
    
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
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.register_user(db, user)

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
        secure=False,
        samesite="lax",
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
@app.post("/goals/{goal_type}", response_model=schemas.GoalOut)
def set_goal(
    goal_type: str, 
    goal: schemas.GoalBase, 
    current_user: models.Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if goal_type not in ['expense', 'saving', 'investment']:
        raise HTTPException(status_code=400, detail="Tipo de meta no válido")
    return crud.set_financial_goal(db, goal, current_user.id, goal_type)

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