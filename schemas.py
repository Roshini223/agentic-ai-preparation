import re
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class VectorSearchRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    store_type: Literal["qdrant"] = "qdrant"
    semantic_query: str = Field(..., min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)


class GraphSearchRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    store_type: Literal["neo4j"] = "neo4j"
    entity_name: str = Field(..., min_length=2)
    hop_depth: int = Field(default=2, ge=1, le=4)


class SQLSearchRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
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


RoutingDecision = Annotated[
    Union[VectorSearchRoute, GraphSearchRoute, SQLSearchRoute],
    Field(discriminator="store_type"),
]


class GatewayRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    user_id: str = Field(..., min_length=2)
    prompt: str = Field(..., min_length=3, max_length=2000)
    routes: list[RoutingDecision]
    require_strict_grounding: bool = True

    @model_validator(mode="after")
    def check_route_limits(self) -> "GatewayRequest":
        if self.require_strict_grounding and len(self.routes) == 0:
            raise ValueError("Strict grounding requires at least 1 data store route.")
        return self


class PostgresReadTool(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    target: Literal["postgres"]
    sql: str

    @field_validator("sql")
    @classmethod
    def block_sql(cls, value: str) -> str:
        if not re.match(r"^SELECT\b", value, flags=re.IGNORECASE):
            raise ValueError("Only read-only SELECT queries are allowed.")
        blocked = ("DROP", "DELETE", "UPDATE", "INSERT", "ALTER")
        for keyword in blocked:
            if re.search(rf"\b{keyword}\b", value, flags=re.IGNORECASE):
                raise ValueError(f"Blocked SQL keyword: {keyword}")
        return value


class QueryResponse(BaseModel):
    response: str
    executed_tools: list[str]

