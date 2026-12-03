"""任务组（task-group，资源队列）工具。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty


def register_task_group_tools(mcp):
    """注册任务组相关工具。"""

    @mcp.tool(
        name="create_task_group",
        description="创建任务组（资源队列）。group_size 为该队列可用资源数，project_code 留空为全局队列",
    )
    async def create_task_group(
        name: str, group_size: int, description: str = "", project_code: int = 0
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "name": name,
                    "description": description,
                    "groupSize": group_size,
                    "projectCode": project_code or None,
                }
            )
            resp = await client.request("POST", "/task-group/create", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_task_group",
        description="更新任务组（名称、描述、资源数全量覆盖）",
    )
    async def update_task_group(
        id: int, name: str, description: str, group_size: int
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {
                "id": id,
                "name": name,
                "description": description,
                "groupSize": group_size,
            }
            resp = await client.request("POST", "/task-group/update", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="start_task_group",
        description="启用任务组队列",
    )
    async def start_task_group(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", "/task-group/start-task-group", params={"id": id}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="close_task_group",
        description="关闭任务组队列（队列内运行中任务不受影响，排队任务将等待）",
    )
    async def close_task_group(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", "/task-group/close-task-group", params={"id": id}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="force_start_task_group",
        description="强制启动任务组队列（忽略当前资源占用，queue_id 为任务组队列 ID）",
    )
    async def force_start_task_group(queue_id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", "/task-group/forceStart", params={"queueId": queue_id}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="modify_task_group_priority",
        description="调整任务组队列的优先级（priority 数值越小优先级越高，1 为最高）",
    )
    async def modify_task_group_priority(queue_id: int, priority: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                "/task-group/modifyPriority",
                params={"queueId": queue_id, "priority": priority},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_groups_paging",
        description="分页查询任务组列表，可按名称搜索、按状态过滤（status：0 关闭、1 启用）",
    )
    async def list_task_groups_paging(
        page_no: int = 1,
        page_size: int = 10,
        name: str = "",
        status: int = -1,
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "name": name,
                    "status": status if status >= 0 else None,
                }
            )
            resp = await client.request("GET", "/task-group/list-paging", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_groups_by_status",
        description="按状态分页查询任务组（status：0 关闭、1 启用）",
    )
    async def list_task_groups_by_status(
        status: int, page_no: int = 1, page_size: int = 10
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {"status": status, "pageNo": page_no, "pageSize": page_size}
            resp = await client.request(
                "GET", "/task-group/query-list-by-status", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_groups_by_project",
        description="按项目分页查询任务组",
    )
    async def list_task_groups_by_project(
        project_code: str, page_no: int = 1, page_size: int = 10
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {
                "projectCode": str(project_code),
                "pageNo": page_no,
                "pageSize": page_size,
            }
            resp = await client.request(
                "GET", "/task-group/query-list-by-projectCode", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_group_queue",
        description=(
            "分页查询任务组的排队任务。status：0 关闭、1 启用；"
            "可按任务实例名称、工作流实例名称过滤"
        ),
    )
    async def list_task_group_queue(
        page_no: int = 1,
        page_size: int = 10,
        group_id: int = 0,
        status: int = -1,
        task_instance_name: str = "",
        process_instance_name: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "groupId": group_id or None,
                    "status": status if status >= 0 else None,
                    "taskInstanceName": task_instance_name,
                    "processInstanceName": process_instance_name,
                }
            )
            resp = await client.request(
                "GET", "/task-group/query-list-by-group-id", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
