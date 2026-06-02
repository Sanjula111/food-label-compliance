from fastapi import APIRouter, Depends, HTTPException, status
from app.core.security import get_password_hash, verify_password, create_access_token, get_current_user
from app.models.user import User
from app.models.label import ChecklistRule
from app.schemas import UserCreate, UserLogin, Token, UserResponse
from app.services.validation.validation_service import DEFAULT_RULES

router = APIRouter()


@router.post("/register", response_model=Token)
async def register(data: UserCreate):
    # Check existing
    existing_email = await User.find_one(User.email == data.email)
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_username = await User.find_one(User.username == data.username)
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        email=data.email,
        username=data.username,
        full_name=data.full_name,
        hashed_password=get_password_hash(data.password),
        company=data.company,
        role="user",
    )
    await user.insert()

    # Seed checklist rules if first user
    rules_count = await ChecklistRule.count()
    if rules_count == 0:
        for rule in DEFAULT_RULES:
            new_rule = ChecklistRule(**rule)
            await new_rule.insert()

    token = create_access_token({"sub": str(user.id)})
    user_dict = user.dict()
    user_dict['_id'] = str(user.id)
    return {"access_token": token, "token_type": "bearer", "user": UserResponse(**user_dict)}


@router.post("/login", response_model=Token)
async def login(data: UserLogin):
    user = await User.find_one(User.email == data.email)
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    token = create_access_token({"sub": str(user.id)})
    user_dict = user.dict()
    user_dict['_id'] = str(user.id)
    return {"access_token": token, "token_type": "bearer", "user": UserResponse(**user_dict)}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    user_dict = current_user.dict()
    user_dict['_id'] = str(current_user.id)
    return UserResponse(**user_dict)


@router.post("/demo-login", response_model=Token)
async def demo_login():
    """Demo login for testing - creates demo user if not exists"""
    user = await User.find_one(User.email == "demo@labelscan.lk")
    if not user:
        user = User(
            email="demo@labelscan.lk",
            username="demo_user",
            full_name="Demo User",
            hashed_password=get_password_hash("demo123"),
            company="Demo Company",
            role="admin",
        )
        await user.insert()

        # Seed rules
        rules_count = await ChecklistRule.count()
        if rules_count == 0:
            for rule in DEFAULT_RULES:
                new_rule = ChecklistRule(**rule)
                await new_rule.insert()

    token = create_access_token({"sub": str(user.id)})
    user_dict = user.dict()
    user_dict['_id'] = str(user.id)
    return {"access_token": token, "token_type": "bearer", "user": UserResponse(**user_dict)}
