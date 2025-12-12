from pydantic import BaseModel, Field

##endpoints org er jonnoo
class OrgCreateIn(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=80)
    email: str
    password: str = Field(..., min_length=6, max_length=72)


class OrgGetIn(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=80)


class OrgUpdateIn(BaseModel):
    """
    Assignment says input:
      - organization_name
      - email ()
      - password 

    interpret as "rename organization to organization_name",
    authenticated by email+password (and JWT)
    """
    organization_name: str = Field(..., min_length=2, max_length=80)
    email: str
    password: str = Field(..., min_length=6, max_length=72)


class OrgDeleteIn(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=80)


class OrganizationOut(BaseModel):
    organization_name: str
    collection_name: str
    admin_email: str
