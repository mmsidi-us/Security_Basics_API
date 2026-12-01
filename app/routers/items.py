import re
from typing import Dict, List, Optional

from fastapi import APIRouter, status
from pydantic import BaseModel, Field, field_validator

router = APIRouter()

# In-memory item store for this exercise
items_store: List[Dict[str, object]] = []
next_item_id = 1

# Matches HTML/XML tags such as <script>, </script>, <img onerror=...>, etc.
HTML_TAG_PATTERN = re.compile(r"<[^>]*?>")


def sanitize_plain_text(value: str) -> str:
    """Strip HTML tags and surrounding whitespace to mitigate stored XSS."""
    without_tags = HTML_TAG_PATTERN.sub("", value)
    return without_tags.strip()


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, examples=["Notebook"])
    description: Optional[str] = Field(
        default=None, max_length=500, examples=["Ruled study notebook"]
    )

    @field_validator("name", "description", mode="before")
    @classmethod
    def sanitize_fields(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if not isinstance(value, str):
            return value
        return sanitize_plain_text(value)


class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None


@router.get("", response_model=List[ItemResponse])
def get_items():
    """
    Return all items.

    Why parameterized queries prevent SQL injection:
    --------------------------------------------
    When querying a database, user-supplied values must be bound as parameters
    rather than concatenated into a SQL string. With parameterized queries (or ORM
    query builders that bind parameters), the SQL parser compiles the query structure
    first and treats bound values strictly as literal data—never as executable SQL
    keywords, expressions, or clauses, even if input contains quotes or `--`.

    Vulnerable (string interpolation / concatenation):
        # Attacker sends name = "' OR '1'='1" -> alters SQL logic or dumps rows
        # raw_sql = f"SELECT * FROM items WHERE name = '{user_name}'"

    Safe (parameterized query / ORM bound parameter):
        # The driver/ORM sends the SQL template and parameter tuple separately:
        # cursor.execute("SELECT * FROM items WHERE name = %s", (user_name,))
        # or with SQLAlchemy:
        # db.query(Item).filter(Item.name == user_name).all()
    """
    return items_store


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate):
    global next_item_id

    created = {
        "id": next_item_id,
        "name": item.name,
        "description": item.description,
    }
    next_item_id += 1
    items_store.append(created)
    return created