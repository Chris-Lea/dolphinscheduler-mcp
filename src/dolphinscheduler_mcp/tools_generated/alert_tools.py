"""告警工具（告警组 alert-groups 与告警插件实例 alert-plugin-instances）。"""

from ..client import DolphinSchedulerClient
from ._helpers import strip_empty


def register_alert_tools(mcp):
    """注册告警相关工具。"""

    @mcp.tool(
        name="list_alert_groups",
        description="分页查询告警组列表，可按名称搜索",
    )
    async def list_alert_groups(
        page_no: int = 1, page_size: int = 10, search_val: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"pageNo": page_no, "pageSize": page_size, "searchVal": search_val}
            )
            resp = await client.request("GET", "/alert-groups", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_alert_group",
        description="按 ID 查询告警组详情",
    )
    async def get_alert_group(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("POST", "/alert-groups/query", params={"id": id})
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_alert_group",
        description=(
            "创建告警组。alert_instance_ids 为逗号分隔的告警插件实例 ID 字符串（如 4,9）"
        ),
    )
    async def create_alert_group(
        group_name: str, alert_instance_ids: str, description: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "groupName": group_name,
                    "description": description,
                    "alertInstanceIds": alert_instance_ids,
                }
            )
            resp = await client.request("POST", "/alert-groups", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_alert_group",
        description="更新告警组（group_name 与 alert_instance_ids 为全量覆盖值）",
    )
    async def update_alert_group(
        id: int, group_name: str, alert_instance_ids: str, description: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {
                    "groupName": group_name,
                    "description": description,
                    "alertInstanceIds": alert_instance_ids,
                }
            )
            resp = await client.request("PUT", f"/alert-groups/{id}", params=params)
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_alert_group",
        description="删除告警组",
    )
    async def delete_alert_group(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("DELETE", f"/alert-groups/{id}")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="verify_alert_group_name",
        description="校验告警组名称是否已存在",
    )
    async def verify_alert_group_name(group_name: str) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request(
                "GET", "/alert-groups/verify-name", params={"groupName": group_name}
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="list_alert_plugin_instances",
        description="分页查询告警插件实例列表（邮件/企微/钉钉等具体发送渠道）",
    )
    async def list_alert_plugin_instances(
        page_no: int = 1, page_size: int = 10, search_val: str = ""
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = strip_empty(
                {"pageNo": page_no, "pageSize": page_size, "searchVal": search_val}
            )
            resp = await client.request(
                "GET", "/alert-plugin-instances", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="get_alert_plugin_instance",
        description="按 ID 查询告警插件实例详情",
    )
    async def get_alert_plugin_instance(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("GET", f"/alert-plugin-instances/{id}")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="create_alert_plugin_instance",
        description=(
            "创建告警插件实例。plugin_define_id 为插件类型 ID（可从已有实例的 pluginDefineId 获取）；"
            "instance_type 如 email；warning_type 取值 ALL / SUCCESS / FAILURE；"
            "plugin_instance_params 为 JSON 字符串"
        ),
    )
    async def create_alert_plugin_instance(
        plugin_define_id: int,
        instance_name: str,
        instance_type: str,
        warning_type: str,
        plugin_instance_params: str,
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {
                "pluginDefineId": plugin_define_id,
                "instanceName": instance_name,
                "instanceType": instance_type,
                "warningType": warning_type,
                "pluginInstanceParams": plugin_instance_params,
            }
            resp = await client.request(
                "POST", "/alert-plugin-instances", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="update_alert_plugin_instance",
        description="更新告警插件实例（名称、告警类型、插件参数全量覆盖）",
    )
    async def update_alert_plugin_instance(
        id: int, instance_name: str, warning_type: str, plugin_instance_params: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {
                "instanceName": instance_name,
                "warningType": warning_type,
                "pluginInstanceParams": plugin_instance_params,
            }
            resp = await client.request(
                "PUT", f"/alert-plugin-instances/{id}", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="delete_alert_plugin_instance",
        description="删除告警插件实例",
    )
    async def delete_alert_plugin_instance(id: int) -> dict:
        client = DolphinSchedulerClient()
        try:
            resp = await client.request("DELETE", f"/alert-plugin-instances/{id}")
            return {"success": True, "data": resp}
        finally:
            await client.close()

    @mcp.tool(
        name="test_send_alert_plugin_instance",
        description="用给定参数试发一条告警，验证插件配置是否可用（plugin_instance_params 为 JSON 字符串）",
    )
    async def test_send_alert_plugin_instance(
        plugin_define_id: int, plugin_instance_params: str
    ) -> dict:
        client = DolphinSchedulerClient()
        try:
            params = {
                "pluginDefineId": plugin_define_id,
                "pluginInstanceParams": plugin_instance_params,
            }
            resp = await client.request(
                "POST", "/alert-plugin-instances/test-send", params=params
            )
            return {"success": True, "data": resp}
        finally:
            await client.close()
