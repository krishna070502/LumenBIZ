"""GraphQL API package."""

from app.api.graphql.schema import schema, graphql_router

__all__ = ["schema", "graphql_router"]
