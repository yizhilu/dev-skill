# 后端规范说明



目标是统一后端项目的工程结构、分层边界、编码约束、数据访问方式、接口设计与质量保障要求，作为后端开发和代码评审的统一基线。

## 1. 工程基础规范

### 1.1 基础环境

- 操作系统：Linux（CentOS / Ubuntu）
- 开发语言：Java 8，编译目标 `1.8`，兼容 Java 17
- JDK：OpenJDK 1.8 / OpenJDK 17
- 运行容器：Undertow，默认排除 Tomcat
- 构建工具：Maven `3.8.1`
- IDE 推荐：IntelliJ IDEA

### 1.2 核心技术栈

- Spring Boot `2.7.12`
- Spring Cloud `2021.0.7`
- Spring Cloud Alibaba `2021.0.5.0`
- Nacos `1.4.6`
- Nacos Config
- MyBatis Plus
- Druid / HikariCP
- MySQL `5.7+`

### 1.3 通用基础能力

- 日志：Logback + Logstash，配置文件为 `logback-spring.xml`
- 统一异常处理：全局异常拦截器 + `R<T>` 响应格式
- 安全能力：
  - OAuth2 认证
  - 配置加密（Jasypt）
  - XSS 过滤
  - 接口幂等控制

### 1.4 构建与部署

- 标准构建命令：`mvn clean package -DskipTests`
- 打包插件：`spring-boot-maven-plugin`
- Docker 基础镜像：`openjdk:8-jdk-alpine`
- Docker 构建插件：`docker-maven-plugin 0.33.0`
- 环境划分：
  - `local`
  - `test`
  - `prod`

## 2. 项目结构规范

### 2.1 微服务工程结构

```text
bgioneco/
├── bgioneco-gateway/
├── bgioneco-auth/
├── bgioneco-upms/
├── bgioneco-common/
│   ├── bgioneco-common-core/
│   ├── bgioneco-common-data/
│   ├── bgioneco-common-security/
│   ├── bgioneco-common-log/
│   └── ...
├── bgioneco-visual/
├── bgioneco-data/
├── bgioneco-sec-basic/
├── bgioneco-sec-collector/
├── bgioneco-ticket-adapter/
└── bgioneco-模块名/
    ├── bgioneco-模块名-api/
    └── bgioneco-模块名-biz/
```

### 2.2 模块拆分约定

`bgioneco-模块名-api`：

- 存放 DTO、VO、Entity、常量、枚举
- 对外提供 Feign 接口
- 作为其他微服务引用的数据模型与服务契约模块

推荐包结构：

```text
com.gioneco.bgioneco.模块名.api
├── constant/
├── enums/
├── dto/
├── vo/
├── entity/
└── feign/
```

`bgioneco-模块名-biz`：

- 存放控制器、业务服务、Mapper、配置和辅助类
- 包含当前微服务的启动类和业务实现

推荐包结构：

```text
com.gioneco.bgioneco.模块名
├── controller/
├── config/
├── service/
├── mapper/
└── supports/
```

### 2.3 插件化启动能力

项目采用启用式装配方式组织公共能力，常见注解包括：

- `@EnableOpenApi`
- `@EnableBgionecoFeignClients`
- `@EnableBgionecoResourceServer`
- `@EnableDiscoveryClient`
- `@SpringBootApplication`

## 3. 分层架构规范

### 3.1 分层边界

- Controller 只能调用 Service，严禁直接调用 Mapper
- Service 可以调用 Mapper，但优先使用 MyBatis Plus 标准能力
- 每个实体都必须有对应的 Service
- 标准调用链路：Controller → Service → Mapper

### 3.2 Service 命名规范

- 实体型 Service 按实体命名
- 命名格式：`EntityNameService` → `EntityNameServiceImpl`
- 仅在整合多个实体的复杂业务时，才允许使用业务型 Service 命名

推荐：

- `MapElementService`
- `SecurityStaffService`
- `SiteGateService`

不推荐：

- `SitePlanningService`
- `TrafficPlanningService`

### 3.3 Controller 与 Service 职责

Controller 负责：

- 参数接收
- 参数校验
- 调用 Service
- 返回统一响应
- 对外接口注释与 Swagger 描述

Service 负责：

- 业务编排
- 数据查询与持久化
- 跨实体协作
- 事务控制

Mapper 负责：

- 数据访问
- 复杂 SQL 或 XML 查询

## 4. 数据访问与 Service 开发规范

### 4.1 MyBatis Plus 使用优先级

1. 优先使用 `ServiceImpl` 内置 CRUD 方法
2. 单表条件查询优先使用 `lambdaQuery()`
3. 条件更新优先使用 `lambdaUpdate()`
4. 复杂 SQL 或连表场景再使用自定义 XML

### 4.2 Service 实现约束

- Service 实现类必须继承 `ServiceImpl<Mapper, Entity>`
- 优先使用：
  - `save()`
  - `updateById()`
  - `removeById()`
  - `lambdaQuery()`
  - `lambdaUpdate()`
- 禁止直接调用实体对象的 ActiveRecord 风格方法，如：
  - `insert()`
  - `updateById()`
  - `deleteById()`

### 4.3 数据访问层目录要求

- Entity：`bgioneco-模块名-api/.../entity`
- Mapper：`bgioneco-模块名-biz/.../mapper`
- Service：`bgioneco-模块名-biz/.../service`
- Controller：`bgioneco-模块名-biz/.../controller`
- XML：`resources/mapper`

### 4.4 常见实现模式

- 条件查询使用条件拼接，避免无效条件
- 唯一性校验优先使用 `exists()`
- 批量更新优先使用 `in + set + update()`
- 多表或复杂关联查询时，显式评估 N+1 风险

### 4.5 特殊注意事项

- 如果实体接入了分片能力，日期字段按既有分片方案选型，避免随意更改字段类型
- 审计字段和逻辑删除字段必须与自动填充策略保持一致

## 5. Service 跨服务调用规范

### 5.1 核心原则

- 严禁跨 Service 直接调用其他 Service 的 `lambdaQuery()`、`lambdaUpdate()` 等底层 MyBatis Plus 方法
- 跨 Service 调用必须通过明确封装的方法
- 每个 Service 只负责自己实体的数据边界

### 5.2 方法封装规范

跨 Service 调用时，统一通过语义明确的方法暴露能力，例如：

- `getByXxx()`
- `findByXxx()`
- `listByXxx()`
- `deleteByXxx()`
- `removeByXxx()`
- `updateByXxx()`
- `existsByXxx()`

### 5.3 典型场景

- 根据关联 ID 查询配置：`getByElementId`
- 根据关联 ID 删除配置：`deleteByElementId`
- 根据关联 ID 批量查询配置：`listByElementIds`
- 根据关联 ID 判断是否存在配置：`existsByElementId`

### 5.4 设计目标

- 保持单一职责
- 明确服务边界
- 降低调用方对 ORM 细节的耦合
- 统一跨实体协作方式

## 6. 接口与参数规范

### 6.1 接口设计规范

- 路径采用 RESTful 风格，如 `/admin/user/page`
- 响应统一使用 `R<T>`
- `code = 0` 表示成功
- `code = 1` 表示失败
- 分页请求统一使用 `current`、`size`
- 分页响应统一包含 `records`、`total`

### 6.2 DTO 封装规范

- 接口参数超过 `3` 个时，必须封装 DTO
- 严禁使用 `Object` 作为入参类型
- 新增、修改、业务操作 DTO 必须添加校验注解

### 6.3 DTO 命名规范

| DTO类型 | 命名规范 | 使用场景 | 注解要求 |
|---------|----------|----------|----------|
| 查询DTO | `EntityQueryDTO` | GET 查询 | `@ParameterObject` |
| 分页DTO | `EntityPageDTO` | 分页查询 | `@ParameterObject` |
| 保存DTO | `EntitySaveDTO` | 新增/编辑 | `@Validated @RequestBody` |
| 业务DTO | `EntityActionDTO` | 特定业务动作 | `@Validated @RequestBody` |

### 6.4 参数校验要求

- 查询 DTO 也应具备必要字段约束
- 保存 DTO 必须校验非空、长度、枚举范围等规则
- 更新场景涉及分组校验时必须显式声明
- 输入校验优先采用 Bean Validation

## 7. 数据模型规范

### 7.1 审计字段规范

所有业务实体必须包含完整审计字段：

- `createBy`
- `createTime`
- `updateBy`
- `updateTime`
- `delFlag`

落地要求：

1. 插入时自动填充创建人与创建时间
2. 插入、更新时自动填充更新人与更新时间
3. `delFlag` 使用逻辑删除
4. Java 字段使用驼峰，数据库字段使用下划线
5. `delFlag` 默认值为 `'0'`

对应数据库字段：

- `create_by`
- `create_time`
- `update_by`
- `update_time`
- `del_flag`

### 7.2 字段命名一致性

- DTO 字段名必须优先与实体字段名保持一致
- 同一业务含义的字段，在实体、DTO、VO 中必须统一命名
- 禁止为相同含义创建不同字段名
- 新增字段前必须先检查现有命名，保证属性复制和跨层映射一致

### 7.3 枚举与常量

- 业务中的魔法数字必须枚举化，禁止硬编码
- 枚举建议包含 `code`、`type`、`desc`
- 优先将 `switch` 中的魔法值替换为枚举
- 通过枚举提升可读性、可维护性和类型安全

## 8. 编码风格与文档规范

### 8.1 命名规范

| 类型 | 风格 | 示例 |
|------|------|------|
| 类/接口 | PascalCase | `SysUserController` |
| 方法/变量 | camelCase | `getUserById` |
| 常量 | SCREAMING_SNAKE_CASE | `MAX_RETRY` |
| 包名 | 全小写 | `com.gioneco.admin` |
| 数据库字段 | 下划线命名 | `user_name` |
| Controller | XxxController | `UserController` |
| Service | XxxService | `UserService` |
| Mapper | XxxMapper | `UserMapper` |
| Entity | Xxx | `SysUser` |

### 8.2 代码风格

- 缩进统一使用 `Tab`
- 行宽建议不超过 `120`
- 左括号不换行，如 `if (cond) {`
- import 按包分组，静态导入放前面
- 优先使用 Lombok 减少样板代码
- 禁止使用复杂三元表达式，多分支逻辑统一改为 `if / else`

### 8.3 JavaDoc 与接口文档

- 所有 `public`、`protected` 方法必须编写完整 JavaDoc
- JavaDoc 应包含：
  - 方法描述
  - `@param`
  - `@return`
  - `@throws`
- Controller 类使用 `@Tag`
- 接口方法使用 `@Operation`
- 需要权限控制的接口应补齐权限注解
- Controller 层的每个对外接口方法必须补充方法级注释，不得只保留注解而无说明
- Controller 层至少应同时具备以下两类描述：
  - JavaDoc：说明接口用途、入参、返回值、异常场景
  - Swagger 注解：说明接口摘要与必要参数含义
- 新增接口时，如果接口是分页、详情、保存、删除、业务动作等标准入口，必须优先补齐注释后再进入联调
- 当方法满足以下任一条件时，必须补充实现注释：
  - 圈复杂度大于 `10`
  - 嵌套层级大于 `3`
  - 有效逻辑行数大于 `50`
  - 同时承担多个职责
  - 包含不直观的业务规则、状态流转或副作用
- 这里的“实现注释”指面向代码阅读者解释“为什么这样写”或“这一段在处理什么关键规则”，而不是逐行翻译代码。

## 9. 性能、缓存与异常处理规范

### 9.1 性能优化

- 多关联对象处理时优先批量查询
- 严禁在循环中逐条查询造成 N+1 问题
- 推荐流程：
  - 先查主数据
  - 再批量查关联数据
  - 再使用 `Map` 聚合结果

### 9.2 缓存规范

- 对频繁读取且相对稳定的数据可引入缓存
- 查询和失效策略必须成对设计
- 查询类方法可使用 `@Cacheable`
- 更新、删除时必须同步使用 `@CacheEvict`

### 9.3 参数防御与异常处理

- Service 封装方法必须对关键参数做空值判断
- 集合参数需先校验和过滤无效值
- 空值场景返回合理结果，如 `null` 或空集合
- 避免空指针和隐式失败

## 10. 复杂业务设计规范

### 10.1 策略模式替代大量 Switch

当 Service 中存在大量基于业务模块分发的 `switch` 逻辑时，应优先改为策略模式。

推荐方式：

- 定义统一策略接口
- 每个业务模块实现自己的策略类
- 通过策略管理器按业务模块分发

适用价值：

- 消除超长 `switch`
- 降低模块耦合
- 更容易扩展新业务模块
- 提高可维护性与可测试性

## 11. 测试与评审规范

### 11.1 测试要求

- 封装的 Service 方法必须具备单元测试
- 跨 Service 调用、级联删除、配置聚合等场景应具备集成测试
- 单元测试至少覆盖：
  - 正常查询
  - 查无数据
  - 空参数
  - 边界条件

### 11.2 运行态接口测试要求

- 当需要验证运行状态下的接口行为时，必须优先确认本地联调所需的基础服务是否已启动。
- 对于本项目常见的鉴权链路，运行态接口测试前通常至少需要启动以下服务：
  - `bgioneco-auth`
  - `bgioneco-gateway`
  - `bgioneco-upms-biz`
- 如果业务接口所在服务本身也需要联调，则还必须同时启动对应业务服务，例如：
  - `bgioneco-sec-basic-biz`
- 运行态接口测试默认优先通过网关入口访问，而不是直接绕过鉴权链路访问业务服务。

### 11.3 Token 获取标准方式

- 本地联调时，如需获取管理员 token，可使用以下标准命令：

```bash
curl --location --request POST 'http://127.0.0.1:9999/auth/oauth2/token' \
--header 'User-Agent: Apifox/1.0.0 (https://apifox.com)' \
--header 'Authorization: Basic dGVzdDp0ZXN0' \
--header 'Accept: */*' \
--header 'Host: 127.0.0.1:9999' \
--header 'Connection: keep-alive' \
--header 'Content-Type: application/x-www-form-urlencoded' \
--data-urlencode 'username=test' \
--data-urlencode 'password=gioneco@123' \
--data-urlencode 'grant_type=password' \
--data-urlencode 'scope=server'
```

- 成功返回后，应从响应体中提取 `access_token`，并在后续接口调用中通过 `Authorization: Bearer <token>` 方式传递。
- 若 token 获取失败，必须先排查以下内容：
  - `bgioneco-auth` 是否正常启动
  - `bgioneco-gateway` 是否正常启动并监听 `9999`
  - `bgioneco-upms-biz` 是否正常启动
  - 管理员账号密码是否正确

### 11.4 运行态测试记录要求

- 运行态接口测试至少应记录以下内容：
  - 启动了哪些服务
  - 使用了哪个账号获取 token
  - token 获取命令是否成功
  - 访问了哪些接口
  - 每个接口的预期结果与实际结果
- 若因缺少依赖服务、账号、token 或网关配置而无法完成运行态测试，必须在执行文档中明确写明原因，不得模糊写成“未测”。

### 11.5 代码评审检查清单

- 是否存在 Controller 直接调用 Mapper
- 是否存在跨 Service 直接调用 `lambdaQuery()` / `lambdaUpdate()`
- 是否所有实体都有对应 Service
- 是否存在超过 3 个参数却未封装 DTO 的接口
- DTO 是否补齐校验注解，是否出现 `Object` 类型参数
- 是否优先使用 MyBatis Plus，而不是过早编写 XML
- 是否补齐 JavaDoc、Swagger、权限注解
- 是否为实体补齐审计字段
- 是否存在硬编码魔法数字
- 是否存在循环查询导致的 N+1 问题
- 是否在复杂业务分支中滥用 `switch`

## 12. 后端开发落地原则

1. 先遵守分层边界，再写业务逻辑。
2. 先复用 MyBatis Plus 标准能力，再考虑自定义 XML。
3. 先通过 DTO 明确接口契约，再处理业务实现。
4. 先统一字段命名和审计字段，再推进联调与数据落库。
5. 先做批量查询和边界校验，再考虑缓存和性能优化。
6. 复杂模块分发优先考虑策略模式，而不是持续堆叠 `switch`。
