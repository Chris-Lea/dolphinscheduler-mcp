"""工作流定义（process-definition）工具，适配 DS 2.0 风格 REST API。"""

from ..client import DolphinSchedulerClient
from ._helpers import parse_json_arg, strip_empty


def register_process_definition_tools(mcp):
    """注册工作流定义相关工具。"""

    @mcp.tool(
        name="list_process_definitions",
        description="分页查询项目下的工作流定义列表，可按名称模糊搜索",
    )
    async def list_process_definitions(
        project_code: int,
        page_no: int = 1,
        page_size: int = 10,
        search_val: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"pageNo": page_no, "pageSize": page_size, "searchVal": search_val}
            )
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-definition", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_definition",
        description="按工作流定义编码查询详情（含任务关系、任务定义、全局参数）",
    )
    async def get_process_definition(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-definition/{code}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_definition_tasks",
        description="查询工作流定义下的任务定义列表（任务编码、类型、参数等）",
    )
    async def get_process_definition_tasks(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-definition/{code}/tasks"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_definition_versions",
        description="查询工作流定义的所有历史版本",
    )
    async def get_process_definition_versions(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-definition/{code}/versions"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="verify_process_definition_name",
        description="校验工作流定义名称在项目内是否已被占用（返回 true 表示同名已存在）",
    )
    async def verify_process_definition_name(project_code: int, name: str) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                f"/projects/{project_code}/process-definition/verify-name",
                params={"name": name},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="generate_task_codes",
        description="批量生成工作流内任务编码（创建/修改工作流前使用）",
    )
    async def generate_task_codes(project_code: int, gen_num: int = 1) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                f"/projects/{project_code}/process-definition/gen-task-codes",
                params={"genNum": gen_num},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_process_definition",
        description=(
            "创建工作流定义。task_definition_json / task_relation_json / global_params / locations "
            "均为 JSON 字符串，格式与 DS 接口一致"
        ),
    )
    async def create_process_definition(
        project_code: int,
        name: str,
        description: str = "",
        global_params: str = "[]",
        locations: str = "[]",
        timeout: int = 0,
        tenant_code: str = "",
        task_definition_json: str = "[]",
        task_relation_json: str = "[]",
        execution_type: str = "PARALLEL",
    ) -> dict:
        for value, arg_name in (
            (global_params, "global_params"),
            (locations, "locations"),
            (task_definition_json, "task_definition_json"),
            (task_relation_json, "task_relation_json"),
        ):
            parse_json_arg(value, arg_name)
        client = DolphinSchedulerClient()
        try:
            body = {
                "name": name,
                "description": description,
                "globalParams": global_params,
                "locations": locations,
                "timeout": timeout,
                "tenantCode": tenant_code,
                "taskDefinitionJson": task_definition_json,
                "taskRelationJson": task_relation_json,
                "executionType": execution_type,
            }
            resp = await client.request(
                "POST", f"/projects/{project_code}/process-definition", json_data=body
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_process_definition",
        description="更新工作流定义（参数含义同 create_process_definition，code 为工作流定义编码）",
    )
    async def update_process_definition(
        project_code: int,
        code: int,
        name: str,
        description: str = "",
        global_params: str = "[]",
        locations: str = "[]",
        timeout: int = 0,
        tenant_code: str = "",
        task_definition_json: str = "[]",
        task_relation_json: str = "[]",
        execution_type: str = "PARALLEL",
    ) -> dict:
        for value, arg_name in (
            (global_params, "global_params"),
            (locations, "locations"),
            (task_definition_json, "task_definition_json"),
            (task_relation_json, "task_relation_json"),
        ):
            parse_json_arg(value, arg_name)
        client = DolphinSchedulerClient()
        try:
            body = {
                "code": code,
                "name": name,
                "description": description,
                "globalParams": global_params,
                "locations": locations,
                "timeout": timeout,
                "tenantCode": tenant_code,
                "taskDefinitionJson": task_definition_json,
                "taskRelationJson": task_relation_json,
                "executionType": execution_type,
            }
            resp = await client.request(
                "PUT",
                f"/projects/{project_code}/process-definition/{code}",
                json_data=body,
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_process_definition",
        description="按编码删除单个工作流定义（已上线需先下线）",
    )
    async def delete_process_definition(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "DELETE", f"/projects/{project_code}/process-definition/{code}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="batch_delete_process_definitions",
        description="批量删除工作流定义，codes 为逗号分隔的编码字符串，如 21439835833632,123456789",
    )
    async def batch_delete_process_definitions(project_code: int, codes: str) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/process-definition/batch-delete",
                params={"codes": codes},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="release_process_definition",
        description="上线或下线工作流定义，release_state 取值 ONLINE / OFFLINE",
    )
    async def release_process_definition(
        project_code: int, code: int, release_state: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/process-definition/{code}/release",
                params={"releaseState": release_state},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="switch_process_definition_version",
        description="把工作流定义切换到指定历史版本",
    )
    async def switch_process_definition_version(
        project_code: int, code: int, version: int
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/process-definition/{code}/switch-version/{version}",
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
