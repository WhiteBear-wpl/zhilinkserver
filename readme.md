# 智联售后工单管理系统 (ZhiLink AfterSales)

面向中小型制造企业的售后服务工单管理系统，解决传统纸质派单效率低、SLA超时无预警问题。
核心模块包括：
工单流转引擎：实现“创建→派单→接单→完工→评价”状态机，支持驳回/转单。
SLA时效监控：基于Redis+定时任务，对超时未处理的工单自动升级预警（邮件/站内信）。
多端协同：管理后台（Vue3）负责派单与数据看板；移动端H5供维修工签到、上传维修照片、电子签名。

## 核心模块

- **工单流转引擎**：实现"创建→派单→接单→完工→评价"状态机，支持驳回/转单
- **SLA时效监控**：基于Redis+定时任务，超时自动升级预警
- **多端协同**：管理后台(Vue3) + 移动端H5

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI (Python 3.11) |
| 前端框架 | Vue 3 + Vite + Tailwind CSS |
| 数据库 | PostgreSQL 15 |
| 缓存/队列 | Redis 7 |
| ORM | SQLAlchemy 2.0 (async) |
| 测试 | pytest + Cypress |
| CI/CD | GitHub Actions |
| 容器化 | Docker Compose |

## 快速开始-- 部署步骤，环境要求，源码结构

```bash
# 1. 克隆仓库
git clone <repo-url> && cd zhilinkserver

# 2. 启动所有服务
docker compose up -d

# 3. 初始化数据库
docker compose exec backend alembic upgrade head

# 4. 访问

# 管理后台 (前端)	http://localhost:5173
# 后端 API 文档	http://localhost:8000/docs
# 后端 API (Redoc)	http://localhost:8000/redoc
# 健康检查	http://localhost:8000/api/v1/health
# PostgreSQL	localhost:5432
# Redis	localhost:6379
# ```

## 目录结构（可选）

```
├── docs/          # PRD、架构方案、接口规范
├── src/
│   ├── backend/   # FastAPI 后端
│   └── frontend/  # Vue3 前端
├── tests/         # 单元测试、集成测试、E2E
├── infra/         # Docker Compose、Nginx、部署配置
├── scripts/       # 自动化脚本
├── tasks/         # 任务管理、进度跟踪
├── memory/        # 决策记录、项目上下文
└── tools/         # 辅助工具
```


requirements.txt:用于列出后端所需的python第三方依赖及版本信息，确保环境配置一致。常见用法在根目录运行：
pip install -r requirements.txt
requirements.txt+虚拟环境保证后端依赖可复现。
docker 保证服务环境一致


docker-sync.ps1:脚本，支持解析compose所需镜像，判断本地镜像，并优先尝试从阿里云镜像仓库拉取，构建本地前后端镜像并验证是否成功存在。

示例：
docker pull crpi-eefcning5bny4gcx.cn-shanghai.personal.cr.aliyuncs.com/workorder0/mysql:8.0
