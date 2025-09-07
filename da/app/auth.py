from fastapi import APIRouter, Request, Form, HTTPException, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from .db import SessionLocal
from .models import User
from .config import settings
import hashlib
import secrets
from datetime import datetime, timedelta

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")

def hash_password(password: str) -> str:
    """Simple password hashing using SHA256 with salt"""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}:{hashed}"

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    try:
        salt, hash_value = hashed.split(":")
        return hashlib.sha256((password + salt).encode()).hexdigest() == hash_value
    except:
        return False

def get_current_user(request: Request) -> User | None:
    """Get current authenticated user from session"""
    email = request.cookies.get("user_email")
    if not email:
        return None
    
    with SessionLocal() as db:
        return db.query(User).filter_by(email=email, is_active=True).first()

def require_auth(request: Request) -> User:
    """Dependency to require authentication"""
    user = get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    return user

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    """Show login form"""
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login(request: Request, email: str = Form(...), password: str = Form(...)):
    """Process login"""
    with SessionLocal() as db:
        user = db.query(User).filter_by(email=email.lower().strip()).first()
        
        if not user or not user.password_hash or not verify_password(password, user.password_hash):
            return templates.TemplateResponse("login.html", {
                "request": request,
                "error": "Invalid email or password"
            })
        
        if not user.is_active:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "error": "Account is disabled"
            })
    
    # Set authentication cookie
    response = RedirectResponse("/", status_code=303)
    response.set_cookie(
        "user_email", 
        user.email, 
        max_age=30*24*60*60,  # 30 days
        httponly=True
    )
    return response

@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    """Show signup form"""
    return templates.TemplateResponse("signup.html", {"request": request})

@router.post("/signup")
async def signup(request: Request, email: str = Form(...), password: str = Form(...), confirm_password: str = Form(...)):
    """Process signup"""
    email = email.lower().strip()
    
    # Validation
    if len(password) < 6:
        return templates.TemplateResponse("signup.html", {
            "request": request,
            "error": "Password must be at least 6 characters long"
        })
    
    if password != confirm_password:
        return templates.TemplateResponse("signup.html", {
            "request": request,
            "error": "Passwords do not match"
        })
    
    with SessionLocal() as db:
        # Check if user already exists
        existing_user = db.query(User).filter_by(email=email).first()
        if existing_user:
            return templates.TemplateResponse("signup.html", {
                "request": request,
                "error": "An account with this email already exists"
            })
        
        # Create new user
        user = User(
            email=email,
            password_hash=hash_password(password),
            plan="free",
            is_active=True
        )
        db.add(user)
        db.commit()
    
    # Set authentication cookie and redirect
    response = RedirectResponse("/", status_code=303)
    response.set_cookie(
        "user_email", 
        email, 
        max_age=30*24*60*60,  # 30 days
        httponly=True
    )
    return response

@router.post("/logout")
async def logout():
    """Logout user"""
    response = RedirectResponse("/auth/login", status_code=303)
    response.delete_cookie("user_email")
    response.delete_cookie("email")  # Remove old email cookie too
    return response