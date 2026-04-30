from pydantic import BaseModel

class InjectFaultRequest(BaseModel):
    fault_type: str
