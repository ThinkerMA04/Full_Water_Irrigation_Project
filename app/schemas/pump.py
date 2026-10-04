from pydantic import BaseModel

class PumpResponse(BaseModel):
    pump: str