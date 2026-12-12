from pydantic import BaseModel


class Panel(BaseModel):
    username: str
    password: str
    api_key: str | None = None
    domain: str
    token: str | None = None