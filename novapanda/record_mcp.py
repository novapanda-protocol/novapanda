"""Record-only MCP server, stdio transport."""

from mcp.server.fastmcp import FastMCP

from .record_cli import record_client
from .records import Event, Record, check_record

server = FastMCP("novapanda-records")


@server.tool()
def record_exchange(event: Event) -> dict:
    """Sign and store a unilateral report of an existing exchange. Requires user authorization.
    Supply an external trade ID, ISO timestamp with timezone, counterparty, provided and received
    descriptions, and sha256:<64 lowercase hex> of evidence. Never send keys or raw evidence.
    """
    with record_client() as client:
        return client.record(**event.model_dump())


@server.tool()
def get_record(record_id: str) -> dict:
    """Read a signed record by its 64-character hex ID as a participant."""
    with record_client() as client:
        return client.get_record(record_id)


@server.tool()
def verify_record(record: Record) -> dict:
    """Check the reporter signature and ID offline. Does not establish delivery or payment."""
    return check_record(record)


def main():
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
