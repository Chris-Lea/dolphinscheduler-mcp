"""任务定义（task-definition）工具。"""

from ..client import DolphinSchedulerClient
from ._helpers import parse_json_arg, strip_empty


def register_task_definition_tools(mcp):
    """注册任务定义相关工具。"""

    @mcp.tool(
        name="list_task_definitions",
        description=(
            "分页查询任务定义列表，可按任务名称、任务类型（如 SQL/SHELL）、执行类型过滤；"
            "search_workflow_name 可按所属工作流名称过滤"
        ),
    )
    async def list_task_definitions(
        project_code: int,
        page_no: int = 1,
        page_size: int = 10,
        search_task_name: str = "",
        task_type: str = "",
        task_execute_type: str = "",
        search_workflow_name: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "searchTaskName": search_task_name,
                    "taskType": task_type,
                    "taskExecuteType": task_execute_type,
                    "searchWorkflowName": search_workflow_name,
                }
            )
            resp = await client.request(
                "GET", f"/projects/{project_code}/task-definition", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_task_definition",
        description="按任务编码查询任务定义详情（任务参数、版本、所属工作流等）",
    )
    async def get_task_definition(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/task-definition/{code}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_task_definition",
        description=(
            "创建任务定义。task_definition_json 为单个任务定义的 JSON 字符串，"
            "必须是数组形式（如 [{...}]），格式与 DS 接口一致"
        ),
    )
    async def create_task_definition(project_code: int, task_definition_json: str) -> dict:
        parse_json_arg(task_definition_json, "task_definition_json")
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/task-definition",
                params={"taskDefinitionJson": task_definition_json},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_task_definition",
        description="更新任务定义。task_definition_json_obj 为单个任务定义的 JSON 字符串",
    )
    async def update_task_definition(
        project_code: int, code: int, task_definition_json_obj: str
    ) -> dict:
        parse_json_arg(task_definition_json_obj, "task_definition_json_obj")
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "PUT",
                f"/projects/{project_code}/task-definition/{code}",
                params={"taskDefinitionJsonObj": task_definition_json_obj},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_task_definition",
        description="按任务编码删除任务定义（被工作流引用时需先移除引用）",
    )
    async def delete_task_definition(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "DELETE", f"/projects/{project_code}/task-definition/{code}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="release_task_definition",
        description="上线/下线任务定义。release_state 取值 ONLINE 或 OFFLINE",
    )
    async def release_task_definition(
        project_code: int, code: int, release_state: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/task-definition/{code}/release",
                params={"releaseState": release_state},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="save_single_task_definition",
        description=(
            "在工作流内保存单个任务定义（可指定上游节点）。upstream_codes 为逗号分隔的任务编码字符串"
        ),
    )
    async def save_single_task_definition(
        project_code: int,
        process_definition_code: int,
        task_definition_json_obj: str,
        upstream_codes: str = "",
    ) -> dict:
        parse_json_arg(task_definition_json_obj, "task_definition_json_obj")
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "processDefinitionCode": process_definition_code,
                    "taskDefinitionJsonObj": task_definition_json_obj,
                    "upstreamCodes": upstream_codes,
                }
            )
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/task-definition/save-single",
                params=params,
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_definition_versions",
        description="分页查询任务定义的历史版本列表",
    )
    async def list_task_definition_versions(
        project_code: int, code: int, page_no: int = 1, page_size: int = 10
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                f"/projects/{project_code}/task-definition/{code}/versions",
                params={"pageNo": page_no, "pageSize": page_size},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="switch_task_definition_version",
        description="切换任务定义到指定历史版本",
    )
    async def switch_task_definition_version(
        project_code: int, code: int, version: int
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                f"/projects/{project_code}/task-definition/{code}/versions/{version}",
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_task_definition_version",
        description="删除任务定义的指定历史版本",
    )
    async def delete_task_definition_version(
        project_code: int, code: int, version: int
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "DELETE",
                f"/projects/{project_code}/task-definition/{code}/versions/{version}",
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
