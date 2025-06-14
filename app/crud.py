from datetime import datetime, timedelta
from fastapi import HTTPException
from sqlalchemy import extract
from sqlalchemy.orm import Session
from . import models, schemas
from passlib.hash import bcrypt
from jose import jwt
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import func
from .config import settings
from sqlalchemy.exc import SQLAlchemyError

# Configuración de seguridad
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

def get_user(db: Session, user_id: int):
    return db.query(models.Users).filter(models.Users.id == user_id).first()

def authenticate_user(db: Session, email: str, password: str):
    user = db.query(models.Users).filter(models.Users.email == email).first()
    if not user or not bcrypt.verify(password, user.password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    return user

# Crear token
def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# Registro de usuario
def register_user(db: Session, user: schemas.UserCreate):
    db_user = db.query(models.Users).filter(models.Users.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email ya registrado")
    
    hashed_password = bcrypt.hash(user.password)
    new_user = models.Users(
        username=user.username,
        email=user.email,
        password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# Inicio de sesion
def login_user(db: Session, user: schemas.UserLogin):
    db_user = db.query(models.Users).filter(models.Users.email == user.email).first()
    
    if not db_user:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    if not bcrypt.verify(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(db_user.id)},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Obtener perfil
def get_user_profile(db: Session, user: models.Users):
    """Obtiene el perfil del usuario directamente desde el objeto"""
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


def update_user_profile(db: Session, user: models.Users, updated_user: schemas.UserUpdate):
    """Versión corregida que maneja correctamente los tipos SQLAlchemy"""
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Actualizar username (con verificación de tipo)
    if updated_user.username is not None:
        if isinstance(updated_user.username, str):
            user.username = updated_user.username
        else:
            raise HTTPException(status_code=400, detail="Username debe ser string")
    
    # Actualizar email (manejo especial para EmailStr)
    if updated_user.email is not None:
        email_str = str(updated_user.email)
        if isinstance(email_str, str) and len(email_str) <= 50:
            user.email = email_str
        else:
            raise HTTPException(status_code=400, detail="Email inválido")
    
    # Actualizar password
    if updated_user.password:
        if isinstance(updated_user.password, str):
            user.password = bcrypt.hash(updated_user.password)
        else:
            raise HTTPException(status_code=400, detail="Password debe ser string")
    
    db.commit()
    db.refresh(user)
    return user

def add_expense(db: Session, expense: schemas.ExpenseCreate, user_id: int):
    if expense.amount < 0:
        raise HTTPException(status_code=400, detail="El monto no puede ser negativo")
    
    db_expense = models.Expenses(
        date=expense.date,
        user_id=user_id,
        amount=expense.amount,
        category=expense.category
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense





# ===== Financial Records Methods =====
def add_income(db: Session, income: schemas.IncomeCreate, user_id: int):
    """Agrega un nuevo registro de ingreso"""
    year, month = income.date.year, income.date.month

    existing = db.query(models.Income).filter(
        models.Income.user_id == user_id,
        extract('year', models.Income.date) == year,
        extract('month', models.Income.date) == month
    ).first()

    if existing:
        existing.date = income.date
        existing.amount = income.amount
        db.commit()
        db.refresh(existing)
        return existing

    db_income = models.Income(
        date=income.date,
        user_id=user_id,
        amount=income.amount
    )
    db.add(db_income)
    db.commit()
    db.refresh(db_income)
    return db_income

def add_saving(db: Session, saving: schemas.SavingCreate, user_id: int):
    """Agrega un nuevo registro de ahorro"""
    db_saving = models.Savings(
        date=saving.date,
        user_id=user_id,
        amount=saving.amount,
        category=saving.category
    )
    db.add(db_saving)
    db.commit()
    db.refresh(db_saving)
    return db_saving

def add_investment(db: Session, investment: schemas.InvestmentCreate, user_id: int):
    """Agrega un nuevo registro de inversión"""
    db_investment = models.Investments(
        date=investment.date,
        user_id=user_id,
        amount=investment.amount,
        category=investment.category
    )
    db.add(db_investment)
    db.commit()
    db.refresh(db_investment)
    return db_investment

def get_financial_records(db: Session, user_id: int, record_type: str, 
                         start_date: datetime, end_date: datetime):
    """Obtiene registros financieros con filtros opcionales por fecha"""
    model_map = {
        'income': models.Income,
        'expenses': models.Expenses,
        'savings': models.Savings,
        'investments': models.Investments
    }
    
    if record_type not in model_map:
        raise HTTPException(status_code=400, detail="Tipo de registro no válido")
    
    query = db.query(model_map[record_type]).filter(
        model_map[record_type].user_id == user_id
    )
    
    if start_date:
        query = query.filter(model_map[record_type].date >= start_date)
    if end_date:
        query = query.filter(model_map[record_type].date <= end_date)
    
    return query.order_by(model_map[record_type].date).all()

# ===== Goals Methods =====
def set_financial_goal(db: Session, goal: schemas.GoalBase, user_id: int, goal_type: str):
    """Establece o actualiza una meta financiera"""
    now = goal.date or datetime.utcnow()
    year, month = now.year, now.month

    existing_goal = db.query(models.Goals).filter(
        models.Goals.user_id == user_id,
        models.Goals.type == goal_type,
        extract('year', models.Goals.date) == year,
        extract('month', models.Goals.date) == month
    ).first()

    if goal.value <= 0:
        if existing_goal:
            db.delete(existing_goal)
            db.commit()
        return None
    
    try:
        if existing_goal:
            existing_goal.date = now
            existing_goal.value = goal.value
            db_goal = existing_goal
        else:
            db_goal = models.Goals(
                user_id=user_id,
                type=goal_type,
                value=goal.value,
                date=now
            )
            db.add(db_goal)
        
        db.commit()
        db.refresh(db_goal)
        return db_goal
    
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error guardando la meta")
    
def delete_financial_goal(db: Session, user_id: int, goal_type: str):
    """Elimina una meta financiera específica"""
    db.query(models.Goals) \
        .filter(models.Goals.user_id == user_id, models.Goals.type == goal_type) \
        .delete(synchronize_session=False)
    db.commit()


def get_goals(db: Session, user_id: int, 
              start_date: Optional[datetime] = None,
              end_date: Optional[datetime] = None,
              goal_type: Optional[str] = None):
    """Obtiene metas financieras con filtros opcionales"""
    query = db.query(models.Goals).filter(models.Goals.user_id == user_id)
    
    if start_date:
        query = query.filter(models.Goals.date >= start_date)
    if end_date:
        query = query.filter(models.Goals.date <= end_date)
    if goal_type:
        query = query.filter(models.Goals.type == goal_type)
    
    return query.order_by(models.Goals.date).all()

# ===== Dashboard Methods =====

def get_monthly_summary(db: Session, user_id: int, year: int, month: int):
    """Obtiene un resumen financiero completo para un mes específico"""
    # Obtener ingresos del mes
    income = db.query(func.sum(models.Income.amount)).filter(
        models.Income.user_id == user_id,
        extract('year', models.Income.date) == year,
        extract('month', models.Income.date) == month
    ).scalar() or 0
    
    # Obtener gastos del mes por categoría
    expenses_query = db.query(
        models.Expenses.category,
        func.sum(models.Expenses.amount).label('total')
    ).filter(
        models.Expenses.user_id == user_id,
        extract('year', models.Expenses.date) == year,
        extract('month', models.Expenses.date) == month
    ).group_by(models.Expenses.category)
    
    expenses_by_category = {e.category: e.total for e in expenses_query}
    total_expenses = sum(expenses_by_category.values()) if expenses_by_category else 0
    
    # Obtener ahorros del mes por categoría
    savings_query = db.query(
        models.Savings.category,
        func.sum(models.Savings.amount).label('total')
    ).filter(
        models.Savings.user_id == user_id,
        extract('year', models.Savings.date) == year,
        extract('month', models.Savings.date) == month
    ).group_by(models.Savings.category)
    
    savings_by_category = {s.category: s.total for s in savings_query}
    total_savings = sum(savings_by_category.values()) if savings_by_category else 0
    
    # Obtener inversiones del mes por categoría
    investments_query = db.query(
        models.Investments.category,
        func.sum(models.Investments.amount).label('total')
    ).filter(
        models.Investments.user_id == user_id,
        extract('year', models.Investments.date) == year,
        extract('month', models.Investments.date) == month
    ).group_by(models.Investments.category)
    
    investments_by_category = {i.category: i.total for i in investments_query}
    total_investments = sum(investments_by_category.values()) if investments_by_category else 0
    
    # Obtener metas actuales
    current_month = datetime(year, month, 1)
    expense_goal = db.query(models.Goals.value).filter(
        models.Goals.user_id == user_id,
        models.Goals.type == 'expense',
        models.Goals.date <= current_month
    ).order_by(models.Goals.date.desc()).first()
    
    saving_goal = db.query(models.Goals.value).filter(
        models.Goals.user_id == user_id,
        models.Goals.type == 'saving',
        models.Goals.date <= current_month
    ).order_by(models.Goals.date.desc()).first()
    
    investment_goal = db.query(models.Goals.value).filter(
        models.Goals.user_id == user_id,
        models.Goals.type == 'investment',
        models.Goals.date <= current_month
    ).order_by(models.Goals.date.desc()).first()
    
    # Calcular porcentajes de cumplimiento
    expense_percentage = (total_expenses / income * 100) if income > 0 else 0
    saving_percentage = (total_savings / income * 100) if income > 0 else 0
    investment_percentage = (total_investments / income * 100) if income > 0 else 0
    
    return schemas.MonthlySummary(
        total_income=income,
        total_expenses=total_expenses,
        total_savings=total_savings,
        total_investments=total_investments,
        expense_goal_percentage=expense_percentage,
        saving_goal_percentage=saving_percentage,
        investment_goal_percentage=investment_percentage,
        expense_by_category=expenses_by_category,
        saving_by_category=savings_by_category,
        investment_by_category=investments_by_category
    )

def get_historical_data(db: Session, user_id: int, request: schemas.HistoricalDataRequest):
    """Obtiene datos históricos según fechas y tipo indicado"""

    # Establecer fechas con valores por defecto si no se proporcionan
    end_date: datetime = request.end_date or datetime.utcnow()
    start_date: datetime = request.start_date or (end_date - timedelta(days=30))  # Por defecto: últimos 30 días

    # Validar que el rango de fechas sea coherente
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="La fecha de inicio no puede ser posterior a la fecha de fin.")

    data_points = []

    try:
        if request.data_type in ['income', 'expenses', 'savings', 'investments']:
            model_map = {
                'income': models.Income,
                'expenses': models.Expenses,
                'savings': models.Savings,
                'investments': models.Investments
            }

            model = model_map[request.data_type]

            records = db.query(
                func.date_trunc('month', model.date).label('month'),
                func.sum(model.amount).label('total')
            ).filter(
                model.user_id == user_id,
                model.date >= start_date,
                model.date <= end_date
            ).group_by('month').order_by('month').all()

            data_points = [
                schemas.HistoricalDataPoint(
                    date=record.month,
                    value=float(record.total) if record.total else 0.0
                ) for record in records
            ]

        elif request.data_type in ['expense_goals', 'saving_goals', 'investment_goals']:
            goal_type = request.data_type.split('_')[0]

            goals = db.query(
                func.date_trunc('month', models.Goals.date).label('month'),
                func.avg(models.Goals.value).label('goal_value')
            ).filter(
                models.Goals.user_id == user_id,
                models.Goals.type == goal_type,
                models.Goals.date >= start_date,
                models.Goals.date <= end_date
            ).group_by('month').order_by('month').all()

            actual_model = {
                'expense': models.Expenses,
                'saving': models.Savings,
                'investment': models.Investments
            }[goal_type]

            actuals = db.query(
                func.date_trunc('month', actual_model.date).label('month'),
                func.sum(actual_model.amount).label('total')
            ).filter(
                actual_model.user_id == user_id,
                actual_model.date >= start_date,
                actual_model.date <= end_date
            ).group_by('month').order_by('month').all()

            actuals_dict = {a.month: float(a.total) if a.total else 0.0 for a in actuals}

            data_points = [
                schemas.HistoricalDataPoint(
                    date=goal.month,
                    value=float(goal.goal_value) if goal.goal_value else 0.0,
                    goal_met=(actuals_dict.get(goal.month, 0.0) >= float(goal.goal_value))
                    if goal.goal_value is not None
                    else None
                ) for goal in goals
            ]

        return schemas.HistoricalDataResponse(data_points=data_points)

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al obtener datos históricos: {str(e)}")

# ===== CSV Import Methods =====
def import_csv_data(db: Session, user_id: int, import_request: schemas.CSVImportRequest):
    """Importa datos desde un archivo CSV"""
    import csv
    from io import StringIO
    import base64

    try:
        csv_data = base64.b64decode(import_request.csv_data).decode('utf-8')
        csv_reader = csv.DictReader(StringIO(csv_data))

        imported = 0
        failed = 0
        errors = []

        for row in csv_reader:
            try:
                date = datetime.strptime(row['date'], '%Y-%m-%d')
                amount = float(row['amount'])

                if import_request.data_type == 'income':
                    income = schemas.IncomeCreate(
                        date=date,
                        amount=amount,
                        user_id=user_id
                    )
                    add_income(db, income, user_id)

                elif import_request.data_type == 'expenses':
                    expense = schemas.ExpenseCreate(
                        date=date,
                        amount=amount,
                        category=row['category'],
                        user_id=user_id
                    )
                    add_expense(db, expense, user_id)

                elif import_request.data_type == 'savings':
                    saving = schemas.SavingCreate(
                        date=date,
                        amount=amount,
                        category=row['category'],
                        user_id=user_id
                    )
                    add_saving(db, saving, user_id)

                elif import_request.data_type == 'investments':
                    investment = schemas.InvestmentCreate(
                        date=date,
                        amount=amount,
                        category=row['category'],
                        user_id=user_id
                    )
                    add_investment(db, investment, user_id)

                elif import_request.data_type == 'expense_goals':
                    goal = schemas.ExpenseGoalCreate(
                        date=date,
                        value=amount 
                    )
                    set_financial_goal(db, goal, user_id, "expense")

                elif import_request.data_type == 'saving_goals':
                    goal = schemas.SavingGoalCreate(
                        date=date,
                        value=amount
                    )
                    set_financial_goal(db, goal, user_id, "saving")

                elif import_request.data_type == 'investment_goals':
                    goal = schemas.InvestmentGoalCreate(
                        date=date,
                        value=amount
                    )
                    set_financial_goal(db, goal, user_id, "investment")

                imported += 1

            except Exception as e:
                failed += 1
                errors.append(f"Error en línea {csv_reader.line_num}: {str(e)}")

        return schemas.CSVImportResponse(
            imported_records=imported,
            failed_records=failed,
            errors=errors
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error procesando CSV: {str(e)}")

# ===== Other Methods =====
def update_financial_record(
    db: Session,
    record_type: str,
    record_id: int,
    data: dict,
    user_id: int
):
    """Actualiza un registro de Gasto/Ahorro/Inversión por su id."""
    model_map = {
        'expenses':   models.Expenses,
        'savings':    models.Savings,
        'investments': models.Investments,
    }
    Model = model_map.get(record_type)
    if not Model:
        raise HTTPException(status_code=400, detail="Tipo no válido")
    obj = db.query(Model).filter_by(id=record_id, user_id=user_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    for key, val in data.items():
        setattr(obj, key, val)
    db.commit()
    db.refresh(obj)
    return obj

def delete_financial_record(
    db: Session,
    record_type: str,
    record_id: int,
    user_id: int
):
    """Elimina un registro de Gasto/Ahorro/Inversión por su id."""
    model_map = {
        'expenses':   models.Expenses,
        'savings':    models.Savings,
        'investments': models.Investments,
    }
    Model = model_map.get(record_type)
    if not Model:
        raise HTTPException(status_code=400, detail="Tipo no válido")
    deleted = db.query(Model).filter_by(id=record_id, user_id=user_id).delete()
    if not deleted:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    db.commit()