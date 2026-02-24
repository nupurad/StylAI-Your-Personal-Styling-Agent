from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    price: str
    image_url: str
    merchant_url: str
    merchant_name: str | None = None
    stylist_note: str = ""


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = Field(default_factory=list)
    image_url: str | None = None


class IntentPlan(BaseModel):
    occasion: str | None = None
    style_signals: list[str] = Field(default_factory=list)
    items: list[str] = Field(default_factory=list)
    queries: list[str] = Field(default_factory=list)


class StyleResult(BaseModel):
    assistant_text: str
    products: list[Product]
