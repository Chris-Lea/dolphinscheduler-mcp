"""定时调度（schedule）工具，适配 DS 2.0 风格 REST API（参数以 query 形式传递）。"""

from ..client import DolphinSchedulerClient
from ._helpers import parse_json_arg, strip_empty

_SCHEDULE_EXAMPLE = (
    '{"startTime":"2026-12-04 00:00:00","endTime":"2126-12-04 00:00:00",'
    '"crontab":"0 0 2 * * ? *","timezoneId":"Asia/Shanghai"}'
)


def register_schedule_tools(mcp):
    """注册定时调度相关工具。"""

    @mcp.tool(
        name="list_schedules",
        description="分页查询某个工作流定义下的定时调度（process_definition_code 必填）",
    )
    async def list_schedules(
        project_code: int,
        process_definition_code: int,
        page_no: int = 1,
        page_size: int = 10,
        search_val: str = "",
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "pageNo": page_no,
                    "pageSize": page_size,
                    "processDefinitionCode": process_definition_code,
                    "searchVal": search_val,
                }
            )
            resp = await client.request(
                "GET", f"/projects/{project_code}/schedules", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_schedule",
        description=(
            "为工作流定义创建定时调度。schedule 为 JSON 字符串，形如 "
            + _SCHEDULE_EXAMPLE
            + "；failure_strategy 取值 CONTINUE / END"
        ),
    )
    async def create_schedule(
        project_code: int,
        process_definition_code: int,
        schedule: str,
        failure_strategy: str = "CONTINUE",
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        worker_group: str = "default",
        tenant_code: str = "",
        environment_code: int = -1,
    ) -> dict:
        parse_json_arg(schedule, "schedule")
        client = DolphinSchedulerClient()
        try:
            params = {
                "processDefinitionCode": process_definition_code,
                "schedule": schedule,
                "failureStrategy": failure_strategy,
                "warningType": warning_type,
                "warningGroupId": warning_group_id,
                "workerGroup": worker_group,
                "tenantCode": tenant_code,
                "environmentCode": environment_code,
            }
            resp = await client.request(
                "POST", f"/projects/{project_code}/schedules", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_schedule",
        description="更新定时调度（参数含义同 create_schedule，id 为调度 ID）",
    )
    async def update_schedule(
        project_code: int,
        id: int,
        process_definition_code: int,
        schedule: str,
        failure_strategy: str = "CONTINUE",
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        worker_group: str = "default",
        tenant_code: str = "",
        environment_code: int = -1,
    ) -> dict:
        parse_json_arg(schedule, "schedule")
        client = DolphinSchedulerClient()
        try:
            params = {
                "processDefinitionCode": process_definition_code,
                "schedule": schedule,
                "failureStrategy": failure_strategy,
                "warningType": warning_type,
                "warningGroupId": warning_group_id,
                "workerGroup": worker_group,
                "tenantCode": tenant_code,
                "environmentCode": environment_code,
            }
            resp = await client.request(
                "PUT", f"/projects/{project_code}/schedules/{id}", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_schedule",
        description="按调度 ID 删除定时调度（需先下线）",
    )
    async def delete_schedule(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "DELETE", f"/projects/{project_code}/schedules/{id}"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="online_schedule",
        description="上线定时调度（开始按 crontab 生效）",
    )
    async def online_schedule(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", f"/projects/{project_code}/schedules/{id}/online"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="offline_schedule",
        description="下线定时调度（停止触发）",
    )
    async def offline_schedule(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST", f"/projects/{project_code}/schedules/{id}/offline"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="preview_schedule_times",
        description=(
            "预览定时在未来一段时间内的触发时间。schedule 为 JSON 字符串，"
            "start_time / end_time 为预览窗口，格式 yyyy-MM-dd HH:mm:ss"
        ),
    )
    async def preview_schedule_times(
        project_code: int, schedule: str, start_time: str, end_time: str
    ) -> dict:
        parse_json_arg(schedule, "schedule")
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "POST",
                f"/projects/{project_code}/schedules/preview",
                params={
                    "schedule": schedule,
                    "startTime": start_time,
                    "endTime": end_time,
                },
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
