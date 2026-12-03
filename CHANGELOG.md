# Changelog

All notable changes to the DolphinScheduler MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.0] - 2026-12-03

### Added
- 任务日志工具 2 个：`query_task_log`（按行分页读取）、`download_task_log`（整份下载，可落盘，超 20 万字符截断）
- 实例变量工具 2 个：`get_process_instance_variables`、`get_process_definition_variables`
- 实例运维工具 3 个：`start_task_instance`、`stop_task_instance`、`force_success_task_instance`
- 批量与结构工具 3 个：`batch_delete_process_instances`、`batch_start_process_instances`、`get_process_definition_tree`
- 监控工具 2 个：`get_monitor_servers`（masters/workers）、`get_database_state`
- 统计工具 4 个：`get_process_state_count`、`get_task_state_count`、`get_command_state_count`、`get_project_define_user_count`
- 任务定义工具 10 个：查询列表/详情、创建、更新、删除、上下线、工作流内保存单任务、版本列表/切换/删除
- 告警工具 12 个：告警组与告警插件实例的增删改查、名称校验、试发
- 环境工具 7 个、集群工具 7 个、任务组（资源队列）工具 10 个
- 工具总数由 107 增至 169

### Notes
- 实测 DS 3.1.9 上 `process-instances/top-n` 与 `analysis/listErrorCommand`、`listCommand` 不可用（报错或返回 HTML），未封装
- 统计接口时间参数必须为 `yyyy-MM-dd HH:mm:ss`

## [0.2.0] - 2026-12-03

### Added
- 工作流定义工具 12 个：查询列表/详情/任务/版本、创建、更新、删除、批量删除、上下线、切换版本、名称校验、任务编码生成
- 工作流实例工具 7 个：实例列表/详情/任务/甘特图、任务实例列表、实例操作（停止/暂停/恢复/重跑等）、按定义启动实例
- 定时调度工具 7 个：列表、创建、更新、删除、上线、下线、触发时间预览
- 工具总数由 81 增至 107

### Fixed
- 日志输出改为 stderr，避免污染 stdio 的 JSON-RPC 通道
- `FastMCP(title=, description=)` 改为 `name=` / `instructions=`，兼容 mcp 1.x
- 依赖改为 `mcp>=1.2,<2` + `aiohttp`，移除未使用的 fastapi / uvicorn / pydantic / python-dotenv
- 测试改为导入已安装包，修正默认 api_key 断言

### Changed
- `requires-python` 提升到 `>=3.10`（mcp 1.x 要求）
- README 按实际实现重写（stdio 传输、源码安装、DS 2.0 路径风格说明）

## [0.1.0] - 2023-06-24

### Added
- Initial release of DolphinScheduler MCP Server
- Core MCP server implementation with DolphinScheduler API integration
- Connection management tools for dynamic configuration
- Project management tools (list projects, get project details)
- Workflow management tools (list, view, start, stop)
- Workflow instance management tools
- Task instance monitoring
- System status monitoring tools
- Resource management tools
- Documentation, examples, and tests
- Docker and Docker Compose support for containerized deployment 