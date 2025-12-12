from fastapi import APIRouter, Depends, Header, HTTPException, status
from typing import Optional

from app.models.organization import OrgCreateIn, OrgUpdateIn, OrganizationOut
from app.services.org_service import (
    create_organization,
    get_organization,
    update_organization,
    delete_organization,
)
from app.utils.jwt import decode_token
router = APIRouter(prefix="/org", tags=["Organization"])

def require_auth(authorization: Optional[str] = Header(default=None)):
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid Authorization header")

    token = parts[1]
    try:
        payload = decode_token(token)
        return payload
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="nvalid or expired token")


@router.post("/create", response_model=OrganizationOut)
def org_create(payload: OrgCreateIn):
    result = create_organization(payload.organization_name, payload.email, payload.password)
    return OrganizationOut(**result)


@router.get("/get", response_model=OrganizationOut)
def org_get(organization_name: str):
    result = get_organization(organization_name)
    return OrganizationOut(**result)


@router.put("/update", response_model=OrganizationOut)
def org_update(
    current_organization_name: str,
    payload: OrgUpdateIn,
    token=Depends(require_auth),
):
    """
    current_organization_name as query param to indicate what org is being renamed.
    """ ##indication use korbe
    result = update_organization(
        current_org_name=current_organization_name,
        new_org_name=payload.organization_name,
        email=payload.email,
        password=payload.password,
        token_org_name=token.get("organization_name", ""),
    )
    return OrganizationOut(**result)


@router.delete("/delete")
def org_delete(organization_name: str, token=Depends(require_auth)):
    result = delete_organization(
        organization_name=organization_name,
        token_org_name=token.get("organization_name", ""),
        token_admin_email=token.get("email", ""),
    )
    return result
#### finally

def require_auth(authorization: Optional[str] = Header(default=None)):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization token missing"
        )

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization format"
        )

    token = parts[1]
    try:
        return decode_token(token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        ) ##tv rite is on legal level scan cli