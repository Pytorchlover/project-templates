# project-templates

AI 时代从 0 启动项目的标准化 [Copier](https://copier.readthedocs.io/) 模板仓库。  
把**清晰目录骨架 + 示范样板模块 + 机械架构门禁**在 Day 0 一次性内置好，防止 AI 编码代理或快速迭代把代码和临时文档散落整仓。

---

## 一键初始化新项目

无需提前安装 Copier，直接用 `uvx` 从本仓库拉取并交互式选择项目类型：

```bash
uvx copier copy gh:Pytorchlover/project-templates ./my-new-project
```

也可以非交互式一键指定模板类型：

```bash
# 1. 全栈 Web 平台（FastAPI + Vue 3 + TypeScript + OpenAPI->TS）
uvx copier copy -d project_type=fullstack-fastapi-vue -d project_name="My Platform" \
  gh:Pytorchlover/project-templates ./my-platform

# 2. 纯 Python 后端 / 异步 Worker 服务（FastAPI + 领域分包）
uvx copier copy -d project_type=python-service -d project_name="My Service" \
  gh:Pytorchlover/project-templates ./my-service

# 3. 算法 / 具身 / 训练与推理实验仓（src + configs + scripts）
uvx copier copy -d project_type=ml-research -d project_name="My Experiment" \
  gh:Pytorchlover/project-templates ./my-experiment

# 4. 轻量 Python CLI / 可复用 SDK 库
uvx copier copy -d project_type=python-cli-lib -d project_name="My Tool" \
  gh:Pytorchlover/project-templates ./my-tool
```

已有项目后续需要同步模板规则更新时，在目标项目目录执行：

```bash
uvx copier update
```

---

## 四套模板总览

| 模板标识 (`project_type`) | 适用场景 | 核心目录骨架 | 内置机械护栏 |
|---|---|---|---|
| `fullstack-fastapi-vue` | 全栈数据/业务平台 | `backend/src/<pkg>/{api.py,core/,domains/<name>/,worker_runtime/,scripts/}` + `web/src/{views/,components/,composables/,api/,generated/,styles/}` + `docs/` | 顶层白名单、相对/绝对 AST 与 `import-linter` 分层、API `response_model`、真进程 `make smoke`、OpenAPI→TS 漂移、前端 Token/字号/减动效/焦点/尺寸棘轮 |
| `python-service` | 纯后端 API / 后台任务服务 | `src/<pkg>/{api.py,worker.py,core/,domains/<name>/,worker_runtime/,scripts/}` + `tests/` + `docs/` | 顶层白名单、相对/绝对 AST 与 `import-linter` 分层、`worker_runtime` 禁导入 `api.py`、API `response_model`、真进程 `make smoke`、单文件/函数尺寸与复杂度上限 |
| `ml-research` | 深度学习 / 机器人算法 / 数据实验仓 | `src/<pkg>/{config.py,data/,models/,train/,eval/,infer/}` + `configs/` + `scripts/` + `tests/` + `outputs/` | 禁根目录散落脚本与临时 md、`src/` 禁反向导入 `scripts/`、`models/` 禁依赖 `train/`、权重/媒体后缀与 >5 MiB 大文件门禁 + `git check-ignore` 校验 |
| `python-cli-lib` | 命令行工具 / 内部 Python 包 | `src/<pkg>/{cli.py,commands/,core/}` + `tests/` + `docs/` | 严格 `src/` 布局、`core/` 禁反向导入 CLI 层（含相对导入）、单文件/函数尺寸与复杂度上限 |

---

## 每套模板内置的「AI 防腐 5 件套」

1. **精简 `AGENTS.md` + `CLAUDE.md` + `docs/rules/project-context.md`**：内置不可机械化工程原则（最小必要变更、边界单次校验、Tidy First、PR ≤ 500 行、作者禁自审）、本项目 L3 高风险路径清单、Day-0 项目红线填空页，以及 `docs/archive/` 归档隔离（全栈模板额外内置 `DESIGN.md`）；通用的 L0–L3 审查方法论交给外部 PR 审查 Skill（如 `heart-pr-review`），仓库内不堆几千字流程文档。
2. **开箱示范模块（Golden Example）**：每套模板都带一个极简可运行、可单测的示范域/模块，让 AI 代理一进入仓库就有现成结构可模仿。
3. **可执行架构契约测试 (`tests/test_architecture_contracts.py`)**：通过 AST 与正则静态校验顶层文件白名单、单向分层依赖、文件行数与函数长度上限、以及**活文档相对死链检测**；违规时报错信息直接给出修复指引。
4. **统一校验入口 (`Makefile`)**：全部模板统一支持 `make lint`、`make test`、`make check`；两套 FastAPI 服务模板额外内置 `make smoke`（拉起临时端口真实 `uvicorn` 进程，实测 `/api/v1/health` 与 `/api/v1/items` 往返并自动清理进程）。
5. **模板自身 CI 验证**：本仓库自带 `tests/test_templates.py`，对 4 套模板逐一真实渲染（覆盖 `include_worker=True/False`）、跑通 `make check` 与 `make smoke`、执行**负向门禁注入测试**证明各类违规确实会被拦住，并验证 `copier update` 升级兼容。

---

## 本地开发与自测本模板仓库

```bash
uv sync --group dev
uv run ruff check tests
uv run pytest -v
```
