from fastapi import APIRouter, HTTPException, Depends
from schemas.auth import UserSignup, UserLogin, UserResponse
from services.user_store import UserStore

router = APIRouter()

@router.post("/signup", response_model=UserResponse)
async def signup(user: UserSignup):
    store = UserStore.get_instance()
    success = store.create_user(user.model_dump())
    
    if not success:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    return UserResponse(
        message="Account created successfully",
        email=user.email,
        full_name=f"{user.first_name} {user.last_name}",
        success=True
    )

@router.post("/login", response_model=UserResponse)
async def login(credentials: UserLogin):
    store = UserStore.get_instance()
    user = store.verify_user(credentials.email, credentials.password)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
        
    return UserResponse(
        message="Login successful",
        email=user["email"],
        full_name=f"{user['first_name']} {user['last_name']}",
        success=True,
        token="mock-jwt-token"  # Simple token for now
    )
