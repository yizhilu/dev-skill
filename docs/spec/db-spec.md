
## 1. 通用命名原则

| 原则 | 描述 | 示例 | 禁忌示例 |
| :--- | :--- | :--- | :--- |
| **可读性** | 见名知意，避免使用拼音首字母缩写（除非是公认的行业标准）。 | `user_status` (用户状态) | `yhzt` (用户状态) |
| **定界符** | 统一使用**小写字母**和**下划线**连接单词（Snake Case）。 | `order_create_time` | `OrderCreateTime` (驼峰), `ordercreatetime` |
| **长度** | 名称长度适中，避免过长或过短，遵循数据库限制。 | `user_login_log` | `ul_lg` |
| **保留字** | 避免使用数据库系统的保留字（如 `SELECT`, `UPDATE`, `ORDER`, `FROM` 等）。 | 使用 `user_order` | 避免使用 `order` (SQL保留字) |

## 2. 表命名规范

| 规范点 | 描述 | 示例 |
| :--- | :--- | :--- |
| **表名前缀** | 统一使用 `模块缩写` 作为表名的前缀。 | `t_user`, `t_product` |
| **名称形式** | 使用**名词的单数形式**，表示实体集合。 | `t_user` (用户), `t_role` (角色) |
| **关联表** | 关联表（多对多）命名使用两个实体名连接，按字母顺序排列。 | `t_role_user` (角色-用户关联) |
| **日志/记录表** | 记录操作或历史的表，应添加 `_log` 或 `_history` 后缀。 | `t_login_log`, `t_order_history` |

## 3. 字段（列）命名规范

| 规范点 | 描述 | 示例 |
| :--- | :--- | :--- |
| **定界符** | 统一使用**下划线**连接单词（Snake Case）。 | `user_name`, `order_amount` |
| **外键** | 统一格式为：`关联表单数名词_id`。 | `user_id` (关联 `t_user` 表), `role_id` (关联 `t_role` 表) |
| **布尔类型** | 布尔类型（`TINYINT(1)` 或 `BOOLEAN`）字段统一以 `is_` 开头。 | `is_deleted`, `is_valid` |
| **状态/类型** | 表示状态或类型的字段，统一以 `_status` 或 `_type` 结尾。 | `order_status`, `payment_type` |
| **时间字段** | 表示创建、更新、删除时间戳的字段，统一使用以下审计字段。 | `create_time`, `update_time` |

## 4. 审计字段规范（必需）

以下字段必须出现在**所有**业务表中（除非特殊说明），用于记录审计信息和软删除状态。

| 字段名 | 类型 | 描述 | 约束 |
| :--- | :--- | :--- | :--- |
| `id` | `BIGINT` | 主键，自增。 | PRIMARY KEY |
| `create_by` | `BIGINT`/`VARCHAR` | 创建人 ID 或用户名。 | NOT NULL |
| `create_time` | `DATETIME`/`TIMESTAMP` | 创建时间。 | NOT NULL, 默认值 `CURRENT_TIMESTAMP` |
| `update_by` | `BIGINT`/`VARCHAR` | 最后更新人 ID 或用户名。 | NOT NULL |
| `update_time` | `DATETIME`/`TIMESTAMP` | 最后更新时间。 | NOT NULL, 默认值 `CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP` |
| `del_flag` | `TINYINT(1)` | 删除状态（软删除）。`0`：未删除；`1`：已删除。 | NOT NULL, 默认值 `0` |

## 5. 索引命名规范

| 规范点 | 描述 | 示例 |
| :--- | :--- | :--- |
| **主键** | 使用 `pk_表名` 格式。 | `pk_t_user` |
| **唯一索引** | 使用 `uk_表名_字段名` 格式（`uk` = Unique Key）。 | `uk_t_user_phone` |
| **普通索引** | 使用 `idx_表名_字段名` 格式（`idx` = Index）。 | `idx_t_order_status` |
| **联合索引** | 使用联合字段名命名，按字段重要性或查询顺序排列。 | `idx_t_product_name_type` |

## 6. 其他对象命名规范

| 对象类型 | 前缀 | 命名约定 | 示例 |
| :--- | :--- | :--- | :--- |
| **视图 (View)** | `v_` | 视图名称，使用名词或动词短语。 | `v_active_users` |
| **存储过程 (Procedure)** | `sp_` | 动词 + 名词，表示操作。 | `sp_get_user_info` |
| **触发器 (Trigger)** | `tg_` | 触发时机 + 表名 + 操作。 | `tg_before_insert_user` |