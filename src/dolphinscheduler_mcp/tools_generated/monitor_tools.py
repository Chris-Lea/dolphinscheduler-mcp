"""集群监控工具（Master/Worker 节点与数据库连接状态）。"""

from ..client import DolphinSchedulerClient


def register_monitor_tools(mcp):
    """注册监控相关工具。"""

    @mcp.tool(
        name="get_monitor_servers",
        description=(
            "查询 Master 或 Worker 节点的运行状态（CPU/内存/负载、心跳、运行中的实例数）。"
            "node_type 取值 masters 或 workers"
        ),
    )
    async def get_monitor_servers(node_type: str = "masters") -> dict:
        if node_type not in ("masters", "workers"):
            raise ValueError("node_type 只能是 masters 或 workers")
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", f"/monitor/{node_type}")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_database_state",
        description="查询 DolphinScheduler 元数据库的连接状态（最大连接数、已用连接、运行中连接）",
    )
    async def get_database_state() -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", "/monitor/databases")
            return {"success": True, "data": resp}
        finally:
            await client.close()
