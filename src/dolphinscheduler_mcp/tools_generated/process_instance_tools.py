"""工作流实例（process-instance）与任务实例工具，适配 DS 2.0 风格 REST API。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty


def register_process_instance_tools(mcp):
    """注册工作流实例相关工具。"""

    @mcp.tool(
        name="list_process_instances",
        description="分页查询工作流实例，可按工作流定义编码、名称、状态过滤",
    )
    async def list_process_instances(
        project_code: int,
        page_no: int = 1,
        page_size: int = 10,
        process_definition_code: int = 0,
        search_val: str = "",
        state_type: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "processDefinitionCode": process_definition_code or None,
                    "searchVal": search_val,
                    "stateType": state_type,
                }
            )
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-instances", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_instance",
        description="按工作流实例 ID 查询详情（状态、开始/结束时间、耗时、宿主等）",
    )
    async def get_process_instance(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-instances/{id}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_instance_tasks",
        description="查询工作流实例下的任务实例列表（含状态、重试次数、宿主）",
    )
    async def get_process_instance_tasks(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-instances/{id}/tasks"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_instance_gantt",
        description="查询工作流实例的甘特图数据（各任务的开始/结束时间与耗时）",
    )
    async def get_process_instance_gantt(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-instances/{id}/view-gantt"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_task_instances",
        description="分页查询任务实例，可按工作流实例 ID、工作流定义编码、名称、状态过滤",
    )
    async def list_task_instances(
        project_code: int,
        page_no: int = 1,
        page_size: int = 10,
        process_instance_id: int = 0,
        process_definition_code: int = 0,
        search_val: str = "",
        state_type: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "processInstanceId": process_instance_id or None,
                    "processDefinitionCode": process_definition_code or None,
                    "searchVal": search_val,
                    "stateType": state_type,
                }
            )
            resp = await client.request(
                "GET", f"/projects/{project_code}/task-instances", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="execute_process_instance",
        description=(
            "对工作流实例执行操作。execute_type 取值：STOP 停止、PAUSE 暂停、RESUME 恢复、"
            "REPEAT_RUNNING 重跑、RECOVER_SUSPENDED_PROCESS 恢复失败节点、STOP_AND_FAILURE 停止并置失败"
        ),
    )
    async def execute_process_instance(
        project_code: int, process_instance_id: int, execute_type: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/executors/execute",
                params={
                    "processInstanceId": process_instance_id,
                    "executeType": execute_type,
                },
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="run_process_definition",
        description=(
            "按工作流定义启动一个新实例（不依赖定时）。schedule_time 为空表示立即执行；"
            "failure_strategy 取值 CONTINUE / END；run_mode 取值 RUN_MODE_SERIAL / RUN_MODE_PARALLEL"
        ),
    )
    async def run_process_definition(
        project_code: int,
        process_definition_code: int,
        schedule_time: str = "",
        failure_strategy: str = "CONTINUE",
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        run_mode: str = "RUN_MODE_SERIAL",
        process_instance_priority: str = "MEDIUM",
        worker_group: str = "default",
        environment_code: int = -1,
        start_params: str = "",
        start_node_list: str = "",
        task_depend_type: str = "TASK_POST",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            body = {
                "processDefinitionCode": process_definition_code,
                "scheduleTime": schedule_time,
                "failureStrategy": failure_strategy,
                "warningType": warning_type,
                "warningGroupId": warning_group_id,
                "execType": "START_PROCESS",
                "startNodeList": start_node_list,
                "taskDependType": task_depend_type,
                "runMode": run_mode,
                "processInstancePriority": process_instance_priority,
                "workerGroup": worker_group,
                "environmentCode": environment_code,
                "startParams": start_params,
            }
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/executors/start-process-instance",
                json_data=body,
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
