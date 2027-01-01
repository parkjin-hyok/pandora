"""MCP (Model Context Protocol) integration for Pandora.

Exposes Pandora's skill registry, policy engine, and graph/attack-path
analysis as MCP tools, so an MCP client (e.g. Claude) can drive an
engagement directly instead of Pandora wiring a separate LLM provider
API key under pandora/intelligence/.

PolicyEngine and the existing CLI ApprovalManager are untouched. A
separate MCPApprovalGate (approval_gate.py) implements the same
approval_manager.request(...) interface that PolicyEngine expects, but
instead of blocking on stdin (which always carries the JSON-RPC
transport under MCP, never a TTY), it raises ApprovalPending so a
human operator can approve or deny out of band via dedicated
approve_action/deny_action tools.
"""