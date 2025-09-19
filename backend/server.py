from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import bcrypt
import jwt
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'

# Create the main app without a prefix
app = FastAPI(title="Python Test Saytı API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# Enums
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class TestCategory(str, Enum):
    PYTHON_SYNTAX = "python_syntax"
    ALGORITHMS = "algorithms"
    OOP = "oop"
    DATA_STRUCTURES = "data_structures"

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    role: UserRole = UserRole.USER
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Question(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: TestCategory
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str  # A, B, C, or D
    explanation: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class QuestionCreate(BaseModel):
    category: TestCategory
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str
    explanation: Optional[str] = None

class TestResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    category: TestCategory
    questions: List[str]  # question IDs
    user_answers: List[str]  # user's answers
    correct_answers: List[str]  # correct answers
    score: int
    total_questions: int
    completed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TestSubmission(BaseModel):
    category: TestCategory
    answers: List[str]  # List of answers: A, B, C, D

# Auth Helper Functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(data: dict) -> str:
    return jwt.encode(data, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    payload = verify_token(credentials.credentials)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user = await db.users.find_one({"id": user_id})
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return User(**user)

async def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

# Auth Routes
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu email artıq istifadə olunub"
        )
    
    # Create user
    hashed_password = hash_password(user_data.password)
    user = User(
        name=user_data.name,
        email=user_data.email
    )
    
    user_dict = user.dict()
    user_dict['password'] = hashed_password
    
    await db.users.insert_one(user_dict)
    
    # Create token
    token = create_access_token({"user_id": user.id})
    
    return {
        "message": "Uğurla qeydiyyatdan keçdiniz",
        "access_token": token,
        "user": user
    }

@api_router.post("/auth/login")
async def login(login_data: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": login_data.email})
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email və ya şifrə yanlışdır"
        )
    
    # Verify password
    if not verify_password(login_data.password, user_doc['password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email və ya şifrə yanlışdır"
        )
    
    user = User(**user_doc)
    token = create_access_token({"user_id": user.id})
    
    return {
        "message": "Uğurla daxil oldunuz",
        "access_token": token,
        "user": user
    }

@api_router.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# Question Routes
@api_router.post("/questions", dependencies=[Depends(get_admin_user)])
async def create_question(question: QuestionCreate):
    question_obj = Question(**question.dict())
    await db.questions.insert_one(question_obj.dict())
    return {"message": "Sual əlavə edildi", "question": question_obj}

@api_router.get("/questions/category/{category}")
async def get_questions_by_category(category: TestCategory, current_user: User = Depends(get_current_user)):
    questions = await db.questions.find({"category": category}).to_list(length=None)
    return [Question(**q) for q in questions]

@api_router.get("/questions", dependencies=[Depends(get_admin_user)])
async def get_all_questions():
    questions = await db.questions.find().to_list(length=None)
    return [Question(**q) for q in questions]

# Test Routes
@api_router.get("/test/start/{category}")
async def start_test(category: TestCategory, current_user: User = Depends(get_current_user)):
    # Get 8 random questions from category
    questions = await db.questions.find({"category": category}).to_list(length=None)
    if len(questions) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu kateqoriyada kifayət qədər sual yoxdur"
        )
    
    import random
    selected_questions = random.sample(questions, 8)
    
    # Return questions without correct answers
    test_questions = []
    for q in selected_questions:
        test_questions.append({
            "id": q.get("id", str(q.get("_id", ""))),
            "question_text": q["question_text"],
            "option_a": q["option_a"],
            "option_b": q["option_b"],
            "option_c": q["option_c"],
            "option_d": q["option_d"]
        })
    
    return {
        "category": category,
        "questions": test_questions
    }

@api_router.post("/test/submit")
async def submit_test(submission: TestSubmission, current_user: User = Depends(get_current_user)):
    # Get questions for this category (8 questions)
    questions = await db.questions.find({"category": submission.category}).to_list(length=None)
    
    if len(questions) < 8 or len(submission.answers) != 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sual sayı uyğun deyil"
        )
    
    import random
    selected_questions = random.sample(questions, 8)
    
    # Calculate score
    correct_answers = [q["correct_answer"] for q in selected_questions]
    score = sum(1 for user_ans, correct_ans in zip(submission.answers, correct_answers) if user_ans == correct_ans)
    
    # Save result
    result = TestResult(
        user_id=current_user.id,
        category=submission.category,
        questions=[q.get("id", str(q.get("_id", ""))) for q in selected_questions],
        user_answers=submission.answers,
        correct_answers=correct_answers,
        score=score,
        total_questions=8
    )
    
    await db.test_results.insert_one(result.dict())
    
    # Return detailed results
    detailed_results = []
    for i, q in enumerate(selected_questions):
        detailed_results.append({
            "question": q["question_text"],
            "option_a": q["option_a"],
            "option_b": q["option_b"],
            "option_c": q["option_c"],
            "option_d": q["option_d"],
            "user_answer": submission.answers[i],
            "correct_answer": q["correct_answer"],
            "is_correct": submission.answers[i] == q["correct_answer"],
            "explanation": q.get("explanation", "")
        })
    
    return {
        "score": score,
        "total": 8,
        "percentage": round((score / 8) * 100, 1),
        "results": detailed_results
    }

# Admin Routes
@api_router.get("/admin/users", dependencies=[Depends(get_admin_user)])
async def get_all_users():
    users = await db.users.find().to_list(length=None)
    return [User(**user) for user in users]

@api_router.get("/admin/results", dependencies=[Depends(get_admin_user)])
async def get_all_results():
    results = await db.test_results.find().to_list(length=None)
    return [TestResult(**result) for result in results]

@api_router.get("/admin/statistics", dependencies=[Depends(get_admin_user)])
async def get_statistics():
    total_users = await db.users.count_documents({})
    total_tests = await db.test_results.count_documents({})
    total_questions = await db.questions.count_documents({})
    
    # Get average scores by category
    pipeline = [
        {"$group": {
            "_id": "$category",
            "avg_score": {"$avg": "$score"},
            "test_count": {"$sum": 1}
        }}
    ]
    category_stats = await db.test_results.aggregate(pipeline).to_list(length=None)
    
    return {
        "total_users": total_users,
        "total_tests": total_tests,
        "total_questions": total_questions,
        "category_statistics": category_stats
    }

# Initialize admin user
@api_router.post("/init/admin")
async def create_admin():
    # Check if admin exists
    admin_exists = await db.users.find_one({"role": "admin"})
    if admin_exists:
        return {"message": "Admin istifadəçi artıq mövcuddur"}
    
    # Create admin user
    admin_password = hash_password("admin123")
    admin_user = User(
        name="Admin",
        email="admin@pythontest.az",
        role=UserRole.ADMIN
    )
    
    admin_dict = admin_user.dict()
    admin_dict['password'] = admin_password
    
    await db.users.insert_one(admin_dict)
    
    return {
        "message": "Admin istifadəçi yaradıldı",
        "email": "admin@pythontest.az",
        "password": "admin123"
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()