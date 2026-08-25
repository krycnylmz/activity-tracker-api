import os
from contextlib import asynccontextmanager

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
MCP_USER_EMAIL = os.getenv("MCP_USER_EMAIL")
MCP_USER_PASSWORD = os.getenv("MCP_USER_PASSWORD")


@asynccontextmanager
async def app_lifespan(server: FastMCP):
    """Log in once when the MCP server starts, keep the token for all tool calls."""
    async with httpx.AsyncClient(base_url=API_BASE_URL) as client:
        response = await client.post(
            "/login",
            data={"username": MCP_USER_EMAIL, "password": MCP_USER_PASSWORD},
        )
        response.raise_for_status()
        token = response.json()["access_token"]
        yield {"client": client, "token": token}


mcp = FastMCP("activity_tracker_mcp", lifespan=app_lifespan, host="127.0.0.1", port=9000)


def _auth_headers(ctx: Context) -> dict:
    token = ctx.request_context.lifespan_context["token"]
    return {"Authorization": f"Bearer {token}"}


# ---------- Auth ----------


class RegisterInput(BaseModel):
    email: str = Field(..., description="test@mail.com")
    password: str = Field(..., description="test")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
async def register(params: RegisterInput, ctx: Context) -> str:
    """Create a new user"""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.post("/register", json=params.model_dump())
    if response.status_code >= 400:
        return f"Error: {response.json().get('detail', 'unknown error')}"
    return str(response.json())


# ---------- Categories ----------


class CreateCategoryInput(BaseModel):
    name: str = Field(..., description="Category name, e.g. 'Running', 'Coding'")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
async def create_category(params: CreateCategoryInput, ctx: Context) -> str:
    """Create a new activity category for the user."""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.post(
        "/categories/", json=params.model_dump(), headers=_auth_headers(ctx)
    )
    if response.status_code >= 400:
        return f"Error: {response.json().get('detail', 'unknown error')}"
    return str(response.json())


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True})
async def list_categories(ctx: Context) -> str:
    """List all categories belonging to the user."""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.get("/categories/", headers=_auth_headers(ctx))
    return str(response.json())


# ---------- Activities ----------


class CreateActivityInput(BaseModel):
    category_id: int = Field(..., description="ID of an existing category")
    title: str = Field(..., description="Short title, e.g. '5km run'")
    duration_minutes: float = Field(..., description="Duration in minutes", ge=0)
    date: str = Field(..., description="ISO datetime, e.g. '2026-08-19T18:00:00'")
    notes: str | None = Field(default=None, description="Optional notes")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
async def create_activity(params: CreateActivityInput, ctx: Context) -> str:
    """Log a new activity entry (e.g. a run, a coding session)."""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.post(
        "/activities/", json=params.model_dump(), headers=_auth_headers(ctx)
    )
    if response.status_code >= 400:
        return f"Error: {response.json().get('detail', 'unknown error')}"
    return str(response.json())


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True})
async def list_activities(ctx: Context) -> str:
    """List all activities logged by the user."""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.get("/activities/", headers=_auth_headers(ctx))
    return str(response.json())


class UpdateActivityInput(BaseModel):
    activity_id: int = Field(..., description="ID of the activity to update")
    category_id: int = Field(..., description="ID of an existing category")
    title: str = Field(..., description="Short title")
    duration_minutes: float = Field(..., description="Duration in minutes", ge=0)
    date: str = Field(..., description="ISO datetime")
    notes: str | None = Field(default=None, description="Optional notes")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True})
async def update_activity(params: UpdateActivityInput, ctx: Context) -> str:
    """Update an existing activity entry."""
    client = ctx.request_context.lifespan_context["client"]
    body = params.model_dump(exclude={"activity_id"})
    response = await client.put(
        f"/activities/{params.activity_id}", json=body, headers=_auth_headers(ctx)
    )
    if response.status_code >= 400:
        return f"Error: {response.json().get('detail', 'unknown error')}"
    return str(response.json())


class DeleteActivityInput(BaseModel):
    activity_id: int = Field(..., description="ID of the activity to delete")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
async def delete_activity(params: DeleteActivityInput, ctx: Context) -> str:
    """Delete an activity entry."""
    client = ctx.request_context.lifespan_context["client"]
    response = await client.delete(f"/activities/{params.activity_id}", headers=_auth_headers(ctx))
    if response.status_code >= 400:
        return f"Error: {response.json().get('detail', 'unknown error')}"
    return str(response.json())


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
