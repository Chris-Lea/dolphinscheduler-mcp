"""任务实例/工作流实例的运维动作工具（启动、停止、置成功、批量操作、结构树）。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty


def register_instance_action_tools(mcp):
    """注册实例动作相关工具。"""

    @mcp.tool(
        name="start_task_instance",
        description=(
            "重新运行单个任务实例（不含下游）。version 为该任务的版本号，可从任务定义列表获取；"
            "failure_strategy 取值 CONTINUE / END"
        ),
    )
    async def start_task_instance(
        project_code: int,
        code: int,
        version: int,
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        worker_group: str = "",
        tenant_code: str = "",
        environment_code: int = -1,
        start_params: str = "",
        failure_strategy: str = "CONTINUE",
        dry_run: int = 0,
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "version": version,
                    "warningGroupId": warning_group_id,
                    "workerGroup": worker_group,
                    "tenantCode": tenant_code,
                    "environmentCode": environment_code if environment_code >= 0 else None,
                    "startParams": start_params,
                    "dryRun": dry_run,
                    "failureStrategy": failure_strategy,
                    "execType": "START_PROCESS",
                    "warningType": warning_type,
                }
            )
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/executors/task-instance/{code}/start",
                params=params,
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="stop_task_instance",
        description="停止运行中的任务实例（id 为任务实例 ID，不是任务编码）",
    )
    async def stop_task_instance(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", f"/projects/{project_code}/task-instances/{id}/stop"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="force_success_task_instance",
        description="强制将任务实例置为成功（用于跳过卡住的节点，会影响下游执行）",
    )
    async def force_success_task_instance(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", f"/projects/{project_code}/task-instances/{id}/force-success"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="batch_delete_process_instances",
        description="批量删除工作流实例，process_instance_ids 为逗号分隔的实例 ID 字符串",
    )
    async def batch_delete_process_instances(
        project_code: int, process_instance_ids: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/process-instances/batch-delete",
                params={"processInstanceIds": process_instance_ids},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="batch_start_process_instances",
        description=(
            "按多个工作流定义批量启动实例。process_definition_codes 为逗号分隔的编码字符串；"
            "failure_strategy 取值 CONTINUE / END；run_mode 取值 RUN_MODE_SERIAL / RUN_MODE_PARALLEL"
        ),
    )
    async def batch_start_process_instances(
        project_code: int,
        process_definition_codes: str,
        schedule_time: str = "",
        failure_strategy: str = "CONTINUE",
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        run_mode: str = "RUN_MODE_SERIAL",
        process_instance_priority: str = "MEDIUM",
        worker_group: str = "default",
        environment_code: int = -1,
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "processDefinitionCodes": process_definition_codes,
                    "scheduleTime": schedule_time,
                    "failureStrategy": failure_strategy,
                    "warningType": warning_type,
                    "warningGroupId": warning_group_id,
                    "runMode": run_mode,
                    "processInstancePriority": process_instance_priority,
                    "workerGroup": worker_group,
                    "environmentCode": environment_code if environment_code >= 0 else None,
                }
            )
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/executors/batch-start-process-instance",
                params=params,
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_definition_tree",
        description="查询工作流定义的结构树，含节点最近若干次实例的状态（limit 为每个节点保留的实例数）",
    )
    async def get_process_definition_tree(
        project_code: int, code: int, limit: int = 10
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET",
                f"/projects/{project_code}/process-definition/{code}/view-tree",
                params={"limit": limit},
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
