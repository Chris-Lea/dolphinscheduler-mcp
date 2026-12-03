"""运行统计工具（工作流/任务状态分布、命令状态、项目用户数）。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty


def register_analysis_tools(mcp):
    """注册统计相关工具。"""

    @mcp.tool(
        name="get_process_state_count",
        description=(
            "统计指定时间范围内工作流实例各状态的数量。start_date / end_date 格式必须为 "
            "yyyy-MM-dd HH:mm:ss，留空表示不限时间"
        ),
    )
    async def get_process_state_count(
        project_code: int = 0, start_date: str = "", end_date: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "projectCode": project_code or None,
                    "startDate": start_date,
                    "endDate": end_date,
                }
            )
            resp = await client.request(
                "GET", "/projects/analysis/process-state-count", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_task_state_count",
        description=(
            "统计指定时间范围内任务实例各状态的数量。start_date / end_date 格式必须为 "
            "yyyy-MM-dd HH:mm:ss，留空表示不限时间"
        ),
    )
    async def get_task_state_count(
        project_code: int = 0, start_date: str = "", end_date: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "projectCode": project_code or None,
                    "startDate": start_date,
                    "endDate": end_date,
                }
            )
            resp = await client.request(
                "GET", "/projects/analysis/task-state-count", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_command_state_count",
        description="统计命令（待执行指令）在各命令类型下成功与失败的数量",
    )
    async def get_command_state_count() -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", "/projects/analysis/command-state-count")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_project_define_user_count",
        description="统计项目内各用户定义的工作流数量（project_code 留空为全局统计）",
    )
    async def get_project_define_user_count(project_code: int = 0) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty({"projectCode": project_code or None})
            resp = await client.request(
                "GET", "/projects/analysis/define-user-count", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
