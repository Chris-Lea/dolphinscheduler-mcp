"""工作流实例/定义的全局参数与局部变量查询工具。"""

from ..client import DolphinSchedulerClient


def register_instance_variable_tools(mcp):
    """注册实例变量相关工具。"""

    @mcp.tool(
        name="get_process_instance_variables",
        description="查询工作流实例的全局参数与局部变量（排查参数传递问题时使用）",
    )
    async def get_process_instance_variables(project_code: int, id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-instances/{id}/view-variables"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_process_definition_variables",
        description="查询工作流定义配置的全局参数（启动实例前的参数基线）",
    )
    async def get_process_definition_variables(project_code: int, code: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", f"/projects/{project_code}/process-definition/{code}/view-variables"
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
