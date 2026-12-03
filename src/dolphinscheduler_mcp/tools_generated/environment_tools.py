"""环境管理工具（worker 运行环境 environment）。"""

from ..client import DolphinSchedulerClient
from ._helpers import parse_json_arg, strip_empty


def register_environment_tools(mcp):
    """注册环境管理相关工具。"""

    @mcp.tool(
        name="list_environments",
        description="查询全部环境列表（不分页）",
    )
    async def list_environments() -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", "/environment/query-environment-list")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_environment",
        description="按环境编码查询环境详情",
    )
    async def get_environment(environment_code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                "/environment/query-by-code",
                params={"environmentCode": environment_code},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_environments_paging",
        description="分页查询环境列表，可按名称搜索",
    )
    async def list_environments_paging(
        page_no: int = 1, page_size: int = 10, search_val: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"pageNo": page_no, "pageSize": page_size, "searchVal": search_val}
            )
            resp = await client.request(
                "GET", "/environment/list-paging", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_environment",
        description=(
            "创建环境。config 为 JSON 字符串，如 {\"config\":\"{}\",\"namespace\":\"\"}；"
            "worker_groups 为逗号分隔的 worker 分组名"
        ),
    )
    async def create_environment(
        name: str, config: str, description: str = "", worker_groups: str = ""
    ) -> dict:
        parse_json_arg(config, "config")
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "name": name,
                    "config": config,
                    "description": description,
                    "workerGroups": worker_groups,
                }
            )
            resp = await client.request("POST", "/environment/create", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_environment",
        description="更新环境（名称、配置为全量覆盖）",
    )
    async def update_environment(
        code: int, name: str, config: str, description: str = "", worker_groups: str = ""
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
                    "workerGroups": worker_groups,
                }
            )
            resp = await client.request("POST", "/environment/update", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_environment",
        description="按环境编码删除环境（被任务引用时会失败）",
    )
    async def delete_environment(environment_code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                "/environment/delete",
                params={"environmentCode": environment_code},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="verify_environment_name",
        description="校验环境名称是否已存在",
    )
    async def verify_environment_name(environment_name: str) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                "/environment/verify-environment",
                params={"environmentName": environment_name},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
