from typing import Literal, Union, Annotated
from pydantic import BaseModel, Field, field_validator, model_validator

# 1. Specialized Route Schemas (Discriminated Union)
class VectorSearchRoute(BaseModel):
    store_type: Literal["qdrant"] = "qdrant"
    semantic_query: str = Field(..., min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)

class GraphSearchRoute(BaseModel):
    store_type: Literal["neo4j"] = "neo4j"
    entity_name: str = Field(..., min_length=2)
    hop_depth: int = Field(default=2, ge=1, le=4)

class SQLSearchRoute(BaseModel):
    store_type: Literal["postgres"] = "postgres"
    table_name: str
    filter_column: str

    @field_validator("table_name")
    @classmethod
    def allow_only_whitelisted_tables(cls, value: str) -> str:
        allowed = {"tickets", "deployments", "sprint_tasks"}
        if value.lower() not in allowed:
            raise ValueError(f"Access denied to table '{value}'. Allowed: {allowed}")
        return value.lower()

# Discriminated Union: Pydantic inspects 'store_type' first for O(1) fast validation
RoutingDecision = Annotated[
    Union[VectorSearchRoute, GraphSearchRoute, SQLSearchRoute],
    Field(discriminator="store_type")
]

# 2. Main API Request with Cross-Field Validation
class GatewayRequest(BaseModel):
    user_id: str = Field(..., min_length=2)
    prompt: str = Field(..., min_length=3, max_length=2000)
    routes: list[RoutingDecision]
    require_strict_grounding: bool = True

    @model_validator(mode="after")
    def check_route_limits(self) -> "GatewayRequest":
        if self.require_strict_grounding and len(self.routes) == 0:
            raise ValueError("Strict grounding requires at least 1 data store route.")
        return self