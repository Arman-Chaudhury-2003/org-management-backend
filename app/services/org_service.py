from typing import Any, Dict
##comture large file and also login and all services
###finl
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.errors import PyMongoError

from app.database import get_master_db, Collections, org_collection_name
from app.utils.security import hash_password, verify_password


def _org_meta(db, org_name: str) -> Dict[str, Any] | None:
    return db[Collections.organizations].find_one({"organization_name": org_name})


def create_organization(organization_name: str, email: str, password: str) -> Dict[str, Any]:
    db = get_master_db()

    org_name_norm = organization_name.strip()
    if not org_name_norm:
        raise HTTPException(status_code=400, detail="organization_name is required")

    try:
        if db[Collections.organizations].find_one({"organization_name": org_name_norm}):
            raise HTTPException(status_code=409, detail="Organization already exists")

        if db[Collections.admins].find_one({"email": email}):
            raise HTTPException(status_code=409, detail="Admin email already exists")

        collection_name = org_collection_name(org_name_norm)
        if collection_name not in db.list_collection_names():
            db.create_collection(collection_name)

        admin_doc = {
            "email": email,
            "password_hash": hash_password(password),
            "organization_name": org_name_norm,
        }
        admin_res = db[Collections.admins].insert_one(admin_doc)

        org_doc = {
            "organization_name": org_name_norm,
            "collection_name": collection_name,
            "admin_id": admin_res.inserted_id,
        }
        db[Collections.organizations].insert_one(org_doc)

        return {
            "organization_name": org_doc["organization_name"],
            "collection_name": org_doc["collection_name"],
            "admin_email": email,
        }

    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error")

def get_organization(organization_name: str) -> Dict[str, Any]:
    db = get_master_db()
    try:
        org = _org_meta(db, organization_name)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")

        admin = db[Collections.admins].find_one({"_id": org["admin_id"]})
        admin_email = admin["email"] if admin else "" 
##if not thle
        return {
            "organization_name": org["organization_name"],
            "collection_name": org["collection_name"],
            "admin_email": admin_email,
        }
    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error")


def update_organization(
    *,
    current_org_name: str,
    new_org_name: str,
    email: str,
    password: str,
    token_org_name: str,
) -> Dict[str, Any]:
    """"
  implement "rename org" semantics
    """ ##indintcaion
    db = get_master_db()
    current_org_name = current_org_name.strip()
    new_org_name = new_org_name.strip()

    if token_org_name != current_org_name:
        raise HTTPException(status_code=403, detail="Token org mismatch")

    try:
        org = _org_meta(db, current_org_name)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")

        
        admin = db[Collections.admins].find_one({"email": email, "organization_name": current_org_name})
        if not admin or not verify_password(password, admin["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin credentials")

      
        if new_org_name == current_org_name:
            return {
                "organization_name": org["organization_name"],
                "collection_name": org["collection_name"],
                "admin_email": admin["email"],
            }

        
        if db[Collections.organizations].find_one({"organization_name": new_org_name}):
            raise HTTPException(status_code=409, detail="New organization name already exists")

        old_collection = org["collection_name"]
        new_collection = org_collection_name(new_org_name)

        if new_collection not in db.list_collection_names():
            db.create_collection(new_collection)

        #large
        docs = list(db[old_collection].find({}))
        if docs:
            for d in docs:
                d.pop("_id", None)
            db[new_collection].insert_many(docs)

        # remove
        if old_collection in db.list_collection_names():
            db.drop_collection(old_collection)

        #org name
        db[Collections.admins].update_one(
            {"_id": admin["_id"]},
            {"$set": {"organization_name": new_org_name}},
        )

        # Update org metadata
        db[Collections.organizations].update_one(
            {"_id": org["_id"]},
            {"$set": {"organization_name": new_org_name, "collection_name": new_collection}},
        )

        return {
            "organization_name": new_org_name,
            "collection_name": new_collection,
            "admin_email": email,
        }

    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error")


def delete_organization(
    *,
    organization_name: str,
    token_org_name: str,
    token_admin_email: str,
) -> Dict[str, Any]:
    db = get_master_db()
    organization_name = organization_name.strip()

    if token_org_name != organization_name:
        raise HTTPException(status_code=403, detail="Token org mismatch")

    try:
        org = _org_meta(db, organization_name)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")

        
        admin = db[Collections.admins].find_one({"_id": org["admin_id"]})
        if not admin or admin["email"] != token_admin_email:
            raise HTTPException(status_code=403, detail="Only org admin can delete this organization")

       
        coll_name = org["collection_name"]
        if coll_name in db.list_collection_names():
            db.drop_collection(coll_name)

        # Delete org metadata and admin
        db[Collections.organizations].delete_one({"_id": org["_id"]})
        db[Collections.admins].delete_one({"_id": org["admin_id"]})

        return {"deleted": True, "organization_name": organization_name}

    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error")
