"""集群管理工具（K8s / YARN 等计算集群 cluster）。"""

from ..client import DolphinSchedulerClient
from ._helpers import parse_json_arg, strip_empty


def register_cluster_tools(mcp):
    """注册集群管理相关工具。"""

    @mcp.tool(
        name="list_clusters",
        description="查询全部集群列表（不分页）",
    )
    async def list_clusters() -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", "/cluster/query-cluster-list")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_cluster",
        description="按集群编码查询集群详情",
    )
    async def get_cluster(cluster_code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", "/cluster/query-by-code", params={"clusterCode": cluster_code}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_clusters_paging",
        description="分页查询集群列表，可按名称搜索",
    )
    async def list_clusters_paging(
        page_no: int = 1, page_size: int = 10, search_val: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"pageNo": page_no, "pageSize": page_size, "searchVal": search_val}
            )
            resp = await client.request("GET", "/cluster/list-paging", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_cluster",
        description=(
            "创建集群。config 为 JSON 字符串，如 {\"k8s\":\"...\",\"namespace\":\"...\"}"
            "（配置结构随集群类型不同）"
        ),
    )
    async def create_cluster(name: str, config: str, description: str = "") -> dict:
        parse_json_arg(config, "config")
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"name": name, "config": config, "description": description}
            )
            resp = await client.request("POST", "/cluster/create", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_cluster",
        description="更新集群（配置为全量覆盖）",
    )
    async def update_cluster(
        code: int, name: str, config: str, description: str = ""
    ) -> dict:
        parse_json_arg(config, "config")
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "code": code,
                    "name": name,
                    "config": config,
                    "description": description,
                }
            )
            resp = await client.request("POST", "/cluster/update", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_cluster",
        description="按集群编码删除集群（被任务引用时会失败）",
    )
    async def delete_cluster(cluster_code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", "/cluster/delete", params={"clusterCode": cluster_code}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="verify_cluster_name",
        description="校验集群名称是否已存在",
    )
    async def verify_cluster_name(cluster_name: str) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", "/cluster/verify-cluster", params={"clusterName": cluster_name}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
