from typing import Literal
from pydantic import BaseModel, Field


class MedicalDeviceCreate(BaseModel):
    device_code: str
    device_name: str = Field(..., min_length=3)
    department: str = Field(..., min_length=1)
    status: Literal["ACTIVE", "INACTIVE"] = "ACTIVE"