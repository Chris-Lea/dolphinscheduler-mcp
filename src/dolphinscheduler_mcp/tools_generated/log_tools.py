"""任务实例日志查询工具。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty

# 单次返回日志的最大字符数，避免把超大日志塞满上下文
MAX_LOG_CHARS = 200_000


def register_log_tools(mcp):
    """注册日志相关工具。"""

    @mcp.tool(
        name="query_task_log",
        description=(
            "分页读取任务实例的运行日志。skip_line_num 为跳过的行数（从 0 开始），"
            "limit 为本次读取行数；通过不断增大 skip_line_num 可翻页读取完整日志"
        ),
    )
    async def query_task_log(
        project_code: int,
        task_instance_id: int,
        skip_line_num: int = 0,
        limit: int = 1000,
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "taskInstanceId": task_instance_id,
                    "skipLineNum": skip_line_num,
                    "limit": limit,
                }
            )
            resp = await client.request(
                "GET", f"/log/{project_code}/detail", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="download_task_log",
        description=(
            "下载任务实例的完整日志（纯文本）。超过 20 万字符时会被截断，"
            "需要全量可用 query_task_log 分页读取；传 save_path 可同时落盘到本地"
        ),
    )
    async def download_task_log(
        project_code: int, task_instance_id: int, save_path: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            raw = await client.request_raw(
                "GET",
                f"/log/{project_code}/download-log",
                params={"taskInstanceId": task_instance_id},
            )
            text = raw.decode("utf-8", "replace")
            result = {
                "success": True,
                "task_instance_id": task_instance_id,
                "length": len(text),
                "truncated": len(text) > MAX_LOG_CHARS,
                "content": text[:MAX_LOG_CHARS],
            }
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(text)
                result["saved_to"] = save_path
            return result
        finally:
            await client.close()
