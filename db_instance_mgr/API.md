# 数据库实例管理系统 接口文档

- 服务地址：`http://127.0.0.1:8000`
- 数据格式：JSON
- 认证：当前接口没写登录认证权限
- 密码：所有接口都不会返回明文密码或密文

## 通用说明

### 请求头

| 请求头            | 必填                     | 说明                     |
| -------------- | ---------------------- | ---------------------- |
| `Content-Type` | POST / PUT / PATCH 时必填 | 固定为 `application/json` |
| `Accept`       | 否                      | 建议 `application/json`  |

GET、DELETE 不需要 Body，也不强制带 `Content-Type`。

### 响应头

每个响应都会带：

| 响应头                  | 说明                     |
| -------------------- | ---------------------- |
| `X-Response-Time-ms` | 本次请求耗时，单位毫秒，例如 `62.56` |

### 列表分页

部门、集群、实例、日统计的列表接口都会分页。

| 参数          | 位置    | 必填   | 说明                         |
| ----------- | ----- | ---- | -------------------------- |
| `page`      | Query | 否    | 页码，从 1 开始，默认 1             |
| `page_size` | Query | 否    | 每页条数，默认 20，最大 100          |
| `search`    | Query | 否    | 关键字搜索                      |
| `ordering`  | Query | 否    | 排序字段，前面加 `-` 表示倒序，例如 `-id` |

分页返回结构：

| 字段         | 类型            | 说明    |
| ---------- | ------------- | ----- |
| `count`    | int           | 总条数   |
| `next`     | string / null | 下一页地址 |
| `previous` | string / null | 上一页地址 |
| `results`  | array         | 当前页数据 |

### 常见状态码

| 状态码   | 说明              |
| ----- | --------------- |
| `200` | 查询或更新成功         |
| `201` | 创建成功            |
| `204` | 删除成功，响应体为空      |
| `400` | 参数错误，或删除时仍有下级数据 |
| `404` | 记录不存在           |
| `429` | 探测过于频繁          |

错误时一般返回：

```json
{"detail": "错误说明"}
```

或字段级错误：

```json
{"name": ["部门名称不能为空"]}
```

---

## 1. 部门

### 1.1 部门列表

- 方法：`GET`
- 路径：`/api/departments/`

#### 请求参数（Query）

| 参数          | 必填   | 说明                             |
| ----------- | ---- | ------------------------------ |
| `page`      | 否    | 页码                             |
| `page_size` | 否    | 每页条数                           |
| `search`    | 否    | 按部门名称、编码搜索                     |
| `ordering`  | 否    | 可按 `id`、`name`、`created_at` 排序 |

#### 返回参数（`results` 中每条）

| 字段              | 类型     | 说明     |
| --------------- | ------ | ------ |
| `id`            | int    | 部门 ID  |
| `name`          | string | 部门名称   |
| `code`          | string | 部门编码   |
| `cluster_count` | int    | 下属集群数量 |
| `created_at`    | string | 创建时间   |
| `updated_at`    | string | 更新时间   |

### 1.2 创建部门

- 方法：`POST`
- 路径：`/api/departments/`
- 请求头：`Content-Type: application/json`

#### 请求参数（Body）

| 参数     | 类型     | 必填   | 说明            |
| ------ | ------ | ---- | ------------- |
| `name` | string | 是    | 部门名称，唯一，最长 64 |
| `code` | string | 是    | 部门编码，唯一，最长 32 |

示例：

```json
{"name": "测试部", "code": "qa"}
```

#### 返回参数

成功状态码 `201`，字段同部门详情。

### 1.3 部门详情

- 方法：`GET`
- 路径：`/api/departments/{id}/`

#### 请求参数（Path）

| 参数   | 必填   | 说明    |
| ---- | ---- | ----- |
| `id` | 是    | 部门 ID |

#### 返回参数

同部门列表中的单条字段。

### 1.4 更新部门

- 方法：`PUT` 或 `PATCH`
- 路径：`/api/departments/{id}/`
- 请求头：`Content-Type: application/json`
- 说明：`PUT` 需要提交完整字段，`PATCH` 只提交要改的字段

#### 请求参数（Body）

| 参数     | 类型     | 必填      | 说明   |
| ------ | ------ | ------- | ---- |
| `name` | string | PUT 时必填 | 部门名称 |
| `code` | string | PUT 时必填 | 部门编码 |

### 1.5 删除部门

- 方法：`DELETE`
- 路径：`/api/departments/{id}/`
- 成功：`204`，响应体为空
- 失败：部门下还有集群时返回 `400`，`{"detail": "部门下仍有集群，禁止删除"}`

---

## 2. 集群

### 2.1 集群列表

- 方法：`GET`
- 路径：`/api/clusters/`

#### 请求参数（Query）

| 参数           | 必填   | 说明                             |
| ------------ | ---- | ------------------------------ |
| `department` | 否    | 按部门 ID 过滤                      |
| `page`       | 否    | 页码                             |
| `page_size`  | 否    | 每页条数                           |
| `search`     | 否    | 按集群名称搜索                        |
| `ordering`   | 否    | 可按 `id`、`name`、`created_at` 排序 |

#### 返回参数（`results` 中每条）

| 字段                | 类型     | 说明      |
| ----------------- | ------ | ------- |
| `id`              | int    | 集群 ID   |
| `name`            | string | 集群名称    |
| `department`      | int    | 所属部门 ID |
| `department_name` | string | 所属部门名称  |
| `instance_count`  | int    | 下属实例数量  |
| `created_at`      | string | 创建时间    |
| `updated_at`      | string | 更新时间    |

### 2.2 创建集群

- 方法：`POST`
- 路径：`/api/clusters/`
- 请求头：`Content-Type: application/json`

#### 请求参数（Body）

| 参数           | 类型     | 必填   | 说明                 |
| ------------ | ------ | ---- | ------------------ |
| `name`       | string | 是    | 集群名称，同一部门下唯一，最长 64 |
| `department` | int    | 是    | 所属部门 ID            |

示例：

```json
{"name": "qa-mysql", "department": 1}
```

#### 返回参数

成功状态码 `201`，字段同集群详情。

### 2.3 集群详情 / 更新 / 删除

| 方法              | 路径                    | 说明                             |
| --------------- | --------------------- | ------------------------------ |
| `GET`           | `/api/clusters/{id}/` | 查询详情                           |
| `PUT` / `PATCH` | `/api/clusters/{id}/` | 更新，Body 可含 `name`、`department` |
| `DELETE`        | `/api/clusters/{id}/` | 删除成功返回 `204`；集群下还有实例时返回 `400`  |

---

## 3. 数据库实例

### 3.1 实例列表

- 方法：`GET`
- 路径：`/api/instances/`

#### 请求参数（Query）

| 参数           | 必填   | 说明                                       |
| ------------ | ---- | ---------------------------------------- |
| `cluster`    | 否    | 按集群 ID 过滤                                |
| `department` | 否    | 按部门 ID 过滤                                |
| `status`     | 否    | `active` 启用，`inactive` 停用                |
| `db_type`    | 否    | `mysql` / `postgres` / `redis` / `other` |
| `page`       | 否    | 页码                                       |
| `page_size`  | 否    | 每页条数                                     |
| `search`     | 否    | 按名称、主机、账号搜索                              |
| `ordering`   | 否    | 可按 `id`、`name`、`created_at`、`last_rotated_at` 排序 |

#### 返回参数（`results` 中每条）

| 字段                | 类型            | 说明                    |
| ----------------- | ------------- | --------------------- |
| `id`              | int           | 实例 ID                 |
| `name`            | string        | 实例名称                  |
| `cluster`         | int           | 所属集群 ID               |
| `cluster_name`    | string        | 所属集群名称                |
| `department`      | int           | 所属部门 ID               |
| `department_name` | string        | 所属部门名称                |
| `db_type`         | string        | 数据库类型                 |
| `host`            | string        | 主机名或 IP               |
| `port`            | int           | 端口                    |
| `username`        | string        | 登录账号                  |
| `has_password`    | bool          | 是否已保存密码               |
| `status`          | string        | `active` 或 `inactive` |
| `last_rotated_at` | string / null | 上次密码轮换时间              |
| `last_probe_ok`   | bool / null   | 最近一次探测是否可达            |
| `last_probe_at`   | string / null | 最近一次探测时间              |
| `created_at`      | string        | 创建时间                  |
| `updated_at`      | string        | 更新时间                  |

### 3.2 创建实例

- 方法：`POST`
- 路径：`/api/instances/`
- 请求头：`Content-Type: application/json`

#### 请求参数（Body）

| 参数         | 类型     | 必填   | 说明                               |
| ---------- | ------ | ---- | -------------------------------- |
| `name`     | string | 是    | 实例名称，同一集群下唯一                     |
| `cluster`  | int    | 是    | 所属集群 ID                          |
| `db_type`  | string | 否    | 默认 `mysql`                       |
| `host`     | string | 是    | 主机名或 IP，不能带 `http://`            |
| `port`     | int    | 是    | 端口，范围 1–65535；`host + port` 全局唯一 |
| `username` | string | 是    | 登录账号                             |
| `password` | string | 是    | 登录密码，只用于写入，不会在响应中返回              |
| `status`   | string | 否    | 默认 `active`                      |

示例：

```json
{
  "name": "qa-mysql-01",
  "cluster": 1,
  "db_type": "mysql",
  "host": "127.0.0.1",
  "port": 3309,
  "username": "app_qa",
  "password": "InitPass#2026",
  "status": "active"
}
```

#### 返回参数

成功状态码 `201`，字段同实例详情。响应中只有 `has_password`，没有 `password`。

### 3.3 实例详情

- 方法：`GET`
- 路径：`/api/instances/{id}/`

#### 请求参数（Path）

| 参数   | 必填   | 说明    |
| ---- | ---- | ----- |
| `id` | 是    | 实例 ID |

#### 返回参数

同实例列表中的单条字段。

### 3.4 更新实例

- 方法：`PUT` 或 `PATCH`
- 路径：`/api/instances/{id}/`
- 请求头：`Content-Type: application/json`

#### 请求参数（Body）

| 参数         | 类型     | 必填      | 说明                    |
| ---------- | ------ | ------- | --------------------- |
| `name`     | string | PUT 时必填 | 实例名称                  |
| `cluster`  | int    | PUT 时必填 | 所属集群 ID               |
| `db_type`  | string | PUT 时必填 | 数据库类型                 |
| `host`     | string | PUT 时必填 | 主机                    |
| `port`     | int    | PUT 时必填 | 端口                    |
| `username` | string | PUT 时必填 | 账号                    |
| `password` | string | 否       | 如传入则更新密码              |
| `status`   | string | PUT 时必填 | `active` 或 `inactive` |

### 3.5 删除实例

- 方法：`DELETE`
- 路径：`/api/instances/{id}/`
- 成功：`204`，响应体为空
- 再次删除同一 ID：`404`

---

## 4. TCP 端口探测

- 方法：`POST`
- 路径：`/api/instances/{id}/probe/`
- 说明：探测该实例的 `host:port` 是否 TCP 可达，超时 3 秒
- Body：无

### 请求参数（Path）

| 参数   | 必填   | 说明    |
| ---- | ---- | ----- |
| `id` | 是    | 实例 ID |

### 返回参数

| 字段            | 类型            | 说明                                       |
| ------------- | ------------- | ---------------------------------------- |
| `instance_id` | int           | 实例 ID                                    |
| `host`        | string        | 探测主机                                     |
| `port`        | int           | 探测端口                                     |
| `reachable`   | bool          | 是否可达                                     |
| `latency_ms`  | number / null | 连通耗时，失败时为 `null`                         |
| `reason`      | string        | 失败原因：空字符串、`timeout`、`dns_failed`、`connect_failed` |
| `detail`      | string        | 仅连接失败时可能出现，底层错误信息                        |

同一 IP 每分钟最多探测 30 次，超出返回 `429`。

---

## 5. 密码轮换记录

- 方法：`GET`
- 路径：`/api/instances/{id}/rotation-logs/`
- 说明：返回该实例最近 50 条轮换记录，不含密码

### 请求参数（Path）

| 参数   | 必填   | 说明    |
| ---- | ---- | ----- |
| `id` | 是    | 实例 ID |

### 返回参数

返回数组，每条：

| 字段               | 类型     | 说明             |
| ---------------- | ------ | -------------- |
| `id`             | int    | 日志 ID          |
| `instance`       | int    | 实例 ID          |
| `success`        | bool   | 是否轮换成功         |
| `target_rotated` | bool   | 是否已同步修改目标数据库密码 |
| `error_message`  | string | 失败原因，成功时为空     |
| `rotated_at`     | string | 轮换时间           |

---

## 6. 日统计查询

- 方法：`GET`
- 路径：`/api/stats/daily/`
- 说明：按部门 × 集群查看每日启用实例数量

### 请求参数（Query）

| 参数           | 必填   | 说明                                 |
| ------------ | ---- | ---------------------------------- |
| `stat_date`  | 否    | 统计日期，格式 `YYYY-MM-DD`               |
| `department` | 否    | 部门 ID                              |
| `cluster`    | 否    | 集群 ID                              |
| `page`       | 否    | 页码                                 |
| `page_size`  | 否    | 每页条数                               |
| `ordering`   | 否    | 可按 `stat_date`、`instance_count` 排序 |

示例：`GET /api/stats/daily/?stat_date=2026-12-24`

### 返回参数（`results` 中每条）

| 字段                | 类型     | 说明         |
| ----------------- | ------ | ---------- |
| `id`              | int    | 统计记录 ID    |
| `stat_date`       | string | 统计日期       |
| `department`      | int    | 部门 ID      |
| `department_name` | string | 部门名称       |
| `cluster`         | int    | 集群 ID      |
| `cluster_name`    | string | 集群名称       |
| `instance_count`  | int    | 该集群下启用实例数量 |
| `created_at`      | string | 创建时间       |
| `updated_at`      | string | 更新时间       |

统计口径只包含 `status=active` 的实例。同一天重跑会覆盖旧数据。

---

## 7. 启动 Celery 定时任务

接口文档只描述 HTTP 调用。每天 `00:00` 的统计、每 12 小时的密码轮换，需要另外启动 Celery。只开 Django 时，这些定时任务不会自动执行。

### 7.1 两个进程分别做什么

| 进程            | 作用                    |
| ------------- | --------------------- |
| Celery Beat   | 看时间。到点后把任务丢进 Redis 队列 |
| Celery Worker | 真正执行任务，例如统计入库、轮换密码    |

两个都要开。只开 Worker，任务不会按点触发；只开 Beat，任务会进队列但没人执行。

定时规则：

| 任务   | 时间                 |
| ---- | ------------------ |
| 日统计  | 每天 `00:00`         |
| 密码轮换 | 每天 `00:05`、`12:05` |

### 7.2 启动前确认

1. MySQL 已启动
2. Redis 已启动，默认 `127.0.0.1:6379`
3. Django 可以继续开着，地址仍是 `http://127.0.0.1:8000`

### 7.3 用命令行启动

Django 可以继续用原来的方式开着。Celery 需要另外开两个终端，分别启动 Worker 和 Beat。

第一个终端启动 Worker：

```powershell
cd C:\Users\59922\Desktop\db_instance_mgr\db_instance_mgr
celery -A config worker -l info --pool=solo
```

第二个终端启动 Beat：

```powershell
cd C:\Users\59922\Desktop\db_instance_mgr\db_instance_mgr
celery -A config beat -l info
```

Windows 下 Worker 必须加 `--pool=solo`。两个终端都不要关，关掉后到点就不会跑。

启动成功后：

- Worker 终端出现 `celery@... ready`
- Beat 终端出现 `beat: Starting...`，并能看到 `daily-instance-stats`、`rotate-instance-passwords`

### 7.4 怎么确认定时任务已经接上

现在如果还没到 `00:00`，Beat 不会立刻跑日统计，这是正常的。可以先确认 Worker、Beat 都在运行。

到了第二天 `00:00`，Beat 会自动投递日统计任务，Worker 执行后：

- `GET /api/stats/daily/?stat_date=YYYY-MM-DD` 能看到当天统计
- `GET /api/instances/{id}/` 里启用实例的 `last_rotated_at` 会在 `00:05` 或 `12:05` 更新
- `GET /api/instances/{id}/rotation-logs/` 能看到新的轮换记录
