# Changelog

All notable changes to the DolphinScheduler MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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