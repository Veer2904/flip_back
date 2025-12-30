from ast import BitAnd
from  pydantic import EmailStr,BaseModel

class Registerschema(BaseModel):
    FullName:str
    Email : EmailStr
    MobileNumber : str
    Password : str
    roll : str

class Loginschema(BaseModel):
    Email : EmailStr
    Password : str