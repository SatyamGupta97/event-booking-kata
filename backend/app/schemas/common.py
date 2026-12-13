"""Building blocks shared by the event and booking schemas."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt
from pydantic.alias_generators import to_camel

# Whole numbers only: StrictInt refuses 25.5, 25.0 and "25" instead of converting.
NonNegativeInt = Annotated[StrictInt, Field(ge=0)]  # Price 0 = free; 0 seats = add later.
PositiveInt = Annotated[StrictInt, Field(ge=1)]  # Tickets booked, seats added.


class CamelModel(BaseModel):
    """camelCase in JSON, snake_case in Python."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
