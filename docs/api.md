# 智联售后工单管理系统 — API 接口文档 v1.0


<!-- 作为前后端协作的契约，明确每个接口的路径、方法、参数、请求体和返回值
避免前端和后端对接口理解不一致
真实接口还是由 src/backend/app/routes/*.py 实现 -->



> **Base URL**: `http://localhost:8000/api/v1`
>
> **约定**：
> - 所有需要认证的接口在 Header 中携带 `Authorization: Bearer <token>`
> - 响应格式统一为 JSON，时间字段用 ISO 8601 字符串
> - 状态码：200 成功 / 201 创建 / 400 参数错误 / 401 未认证 / 403 无权限 / 404 不存在

---

## 1. 认证模块 `/auth`

### 1-1 注册

```
POST /auth/register
```

**Request Body**
```json
{
  "username": "engineer01",
  "password": "abc123",
  "role": "engineer",
  "phone": "13800001111",    // 可选
  "email": "eng@test.com"     // 可选
}
```

**Response 201**
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "username": "engineer01",
    "role": "engineer",
    "phone": "13800001111",
    "email": "eng@test.com",
    "is_active": true
  }
}
```

### 1-2 登录

```
POST /auth/login
```

**Request Body**
```json
{
  "username": "engineer01",
  "password": "abc123"
}
```

**Response 200** — 同注册返回结构

### 1-3 获取当前用户

```
GET /auth/me
Header: Authorization: Bearer <token>
```

**Response 200** — 返回 user 对象

---

## 2. 工单模块 `/workorders`

### 2-1 创建工单（报修）

```
POST /workorders
Header: Authorization: Bearer <token>
```

**Request Body**
```json
{
  "title": "注塑机异响",
  "description": "运行时发出周期性金属碰撞声",
  "priority": "high",
  "category": "mechanical"
}
```

**Response 201**
```json
{
  "id": "uuid",
  "order_no": "WO20240115093000A1B2",
  "title": "注塑机异响",
  "description": "运行时发出周期性金属碰撞声",
  "status": "pending",
  "priority": "high",
  "category": "mechanical",
  "reporter_id": "uuid",
  "assignee_id": null,
  "provider_id": null,
  "sla_deadline": "2024-01-15T13:30:00",
  "response_deadline": "2024-01-15T10:00:00",
  "rating": null,
  "rating_comment": null,
  "created_at": "2024-01-15T09:30:00",
  "updated_at": "2024-01-15T09:30:00",
  "completed_at": null
}
```

### 2-2 工单列表

```
GET /workorders?status=pending
Header: Authorization: Bearer <token>
```

- 客户角色只返回自己报修的工单
- 维修工角色只返回指派给自己的工单
- 管理员/调度员返回所有工单

**Response 200** — 返回工单数组

### 2-3 工单详情

```
GET /workorders/{order_id}
Header: Authorization: Bearer <token>
```

**Response 200** — 返回单个工单对象

### 2-4 状态流转

```
PATCH /workorders/{order_id}/status
Header: Authorization: Bearer <token>
```

**Request Body**
```json
{
  "target_status": "assigned",
  "assignee_id": "uuid-of-engineer",   // 派单时必填
  "provider_id": null,                  // 可选
  "remark": null                        // 可选
}
```

**合法状态流转表**

| 当前状态 | 允许的目标状态 | 操作人 |
|----------|:------------:|--------|
| pending | assigned, cancelled | admin/dispatcher |
| assigned | accepted, rejected, cancelled | engineer |
| accepted | in_progress | engineer |
| in_progress | completed | engineer |
| completed | rated | reporter |
| rejected | assigned | admin/dispatcher |

**Response 200** — 返回更新后的工单

### 2-5 SLA 超时预警列表

```
GET /workorders/sla/overdue
Header: Authorization: Bearer <token>   // 仅 admin/dispatcher
```

**Response 200** — 返回所有已超时且未完结的工单数组

---

## 3. 通用

### 3-1 健康检查

```
GET /health
```

**Response 200**
```json
{ "status": "ok", "version": "1.0.0" }
```

---

## 4. 错误响应格式

```json
{
  "detail": "工单不存在"
}
```
