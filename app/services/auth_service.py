from fastapi import HTTPException, status
from pymongo.errors import PyMongoError

from app.database import get_master_db, Collections
from app.utils.security import verify_password
from app.utils.jwt import create_access_token


def admin_login(email: str, password: str) -> str:
    db = get_master_db()
    try:
        admin = db[Collections.admins].find_one({"email": email})
    except PyMongoError as e:
      print("Mongo error:", repr(e))
      raise HTTPException(status_code=500, detail="Database error")


    if not admin:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not verify_password(password, admin["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(
        {
            "admin_id": str(admin["_id"]),
            "email": admin["email"],
            "organization_name": admin["organization_name"],
        }
        
    )
    
    return token
 ### daal kore nie we must allow access