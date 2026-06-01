from fastapi import APIRouter, Depends, HTTPException
from datetime import timedelta, datetime
from bson import ObjectId
import schemas, auth
from database import users_collection

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/change-password")
async def change_password(
    password_data: schemas.PasswordChange,
    current_user: dict = Depends(auth.get_current_user)
):
    """Change user password"""
    # Verify old password
    if not auth.verify_password(password_data.old_password, current_user["hashed_password"]):
        raise HTTPException(status_code=400, detail="Incorrect current password")
    
    # Update password - convert string _id back to ObjectId
    new_hashed_password = auth.get_password_hash(password_data.new_password)
    result = await users_collection.update_one(
        {"username": current_user["username"]},  # Use username instead of _id
        {"$set": {"hashed_password": new_hashed_password}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to update password")
    
    return {"message": "Password changed successfully"}

@router.post("/register", response_model=schemas.User)
async def register(user_data: schemas.UserRegister):
    """
    Register a new user. 
    - First user automatically becomes admin
    - Subsequent registrations must be admin role and will be rejected
    - Only admin can create doctor/patient accounts via /admin endpoints
    """
    # Check if username or email already exists
    existing_user = await users_collection.find_one({
        "$or": [
            {"username": user_data.username},
            {"email": user_data.email}
        ]
    })
    
    if existing_user:
        raise HTTPException(
            status_code=400, 
            detail="Username or email already exists"
        )
    
    # Count total users in database
    user_count = await users_collection.count_documents({})
    
    # First user must be admin
    if user_count == 0:
        if user_data.role != "admin":
            raise HTTPException(
                status_code=400,
                detail="First user must register as admin"
            )
        role = "admin"
    else:
        # After first user, only admin registration is allowed (but will be rejected)
        raise HTTPException(
            status_code=403,
            detail="Registration is closed. Only admin can create new users. Please contact administrator."
        )
    
    # Create the user
    new_user = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": auth.get_password_hash(user_data.password),
        "role": role,
        "created_at": datetime.utcnow()
    }
    
    result = await users_collection.insert_one(new_user)
    created_user = await users_collection.find_one({"_id": result.inserted_id})
    
    return {
        "id": str(created_user["_id"]),
        "username": created_user["username"],
        "email": created_user["email"],
        "role": created_user["role"],
        "created_at": created_user["created_at"]
    }

@router.post("/login", response_model=schemas.Token)
async def login(username: str, password: str):
    user = await users_collection.find_one({"username": username})
    if not user or not auth.verify_password(password, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user["username"], "role": user["role"]}, 
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.User)
async def get_me(current_user: dict = Depends(auth.get_current_user)):
    # Handle users created before created_at field was added
    created_at = current_user.get("created_at", datetime.utcnow())
    
    # Update user document if created_at is missing
    if "created_at" not in current_user:
        await users_collection.update_one(
            {"username": current_user["username"]},  # Use username instead of _id
            {"$set": {"created_at": created_at}}
        )
    
    return {
        "id": current_user["_id"],
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user["role"],
        "created_at": created_at
    }
