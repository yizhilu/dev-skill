# 测试脚本规范 (Pytest + Requests)

> 用途：规范后端开发完成后的可执行测试脚本，确保“单元测试 / 运行测试 / 回归测试”都有可审计、可复跑、可验真的脚本依据。  
> 目标：避免只口头描述“已测试”，而没有真实脚本、真实断言和真实执行结果。  
> 适用范围：凡进入 `6-backend-task` 完成校验、`10-api-test` 接口测试、或需要用实际调用结果决定是否允许进入下一阶段的场景，均应遵守本规范。

## 1. 强制要求

- 后端开发执行完成后，必须补充基于 `Pytest + Requests` 的测试脚本。
- 不允许只写“手工测试通过”“本地运行正常”“已联调”之类没有脚本依据的结论。
- 不允许只保留 Postman 截图、零散 curl 命令或聊天说明代替正式测试脚本。
- 测试脚本必须能够被重复执行，且执行结果可追溯。
- 是否允许进入下一阶段，必须以测试脚本的真实执行结果为准，而不是以 AI 自述为准。

## 2. 技术栈要求

- 测试框架：`pytest`
- HTTP 调用：`requests`
- 默认应适配项目统一响应结构 `R<T>`
- 默认应按项目约定校验：
  - `code = 0` 表示成功
  - `code = 1` 表示失败
  - 分页请求参数使用 `current`、`size`
  - 分页响应包含 `records`、`total`
- 允许使用：
  - `pytest.fixture`
  - `pytest.mark`
  - `pytest.parametrize`
  - `requests.Session`
- 如需读取环境配置，允许使用环境变量或独立配置文件，但不得把敏感信息硬编码进脚本。

## 3. 目录与文件组织

### 推荐目录

```text
tests/
  conftest.py
  pytest.ini
  requirements-test.txt
  api/
    test_xxx_api.py
  smoke/
    test_xxx_smoke.py
  regression/
    test_xxx_regression.py
  data/
    *.json
  reports/
    .gitkeep
```

可直接参考模板目录：

- `docs/0-template/test-script-template/`

### 命名要求

- 测试文件必须以 `test_` 开头，以 `.py` 结尾。
- 测试函数必须以 `test_` 开头。
- 文件名应体现业务语义，例如：
  - `test_order_create_api.py`
  - `test_user_login_smoke.py`
  - `test_refund_regression.py`

## 4. 覆盖要求

### 后端任务完成前至少覆盖

- `P0` 主流程成功场景
- 至少 1 个关键异常场景
- 至少 1 个参数校验场景
- 至少 1 个权限或身份差异场景（如适用）
- 至少 1 个与数据库状态、外部依赖或关键副作用相关的校验场景

### 接口变更必须覆盖

- 新增接口：成功 / 参数异常 / 权限异常
- 修改接口：新逻辑主流程 / 原有兼容场景 / 回归场景
- 删除或废弃能力：兼容提示或错误码行为

### 不允许的情况

- 只有成功场景，没有失败断言
- 只有接口返回码断言，没有关键业务字段断言
- 只有“能调用通”测试，没有状态变化、数据库影响或业务结果校验
- 只测 happy path，就宣称可以进入下一阶段

## 5. 脚本编写要求

### 基本要求

- 每个测试必须包含清晰断言，不能只有打印输出。
- 断言至少包含：
  - HTTP 状态码
  - 响应码/响应消息（如项目有统一返回结构）
  - 关键业务字段
  - 关键副作用或结果状态
- 测试之间应尽量相互独立，避免依赖固定执行顺序。
- 如测试会创建数据，应说明清理策略，避免污染环境。

### 推荐结构

- `conftest.py`：统一会话、鉴权、环境配置、公共 fixture
- `conftest.py` 中建议统一封装：
  - 登录换 Token 的 fixture
  - `R<T>` 成功断言
  - `R<T>` 失败断言
  - 分页响应断言
- `api/`：接口级测试
- `smoke/`：主链路冒烟验证
- `regression/`：历史问题回归和兼容性验证
- `data/`：测试输入样例、请求体、期望结果模板
- 建议优先从 `docs/0-template/test-script-template/` 复制后再按项目实际情况修改

### 环境配置要求

- 基础地址应通过环境变量传入，例如：`BASE_URL`
- 测试账号、Token、租户标识等敏感信息不得硬编码
- 至少应支持：
  - 本地环境
  - 测试环境

## 6. 执行要求

### 最低执行命令

```bash
pytest tests -q
```

### 推荐执行命令

```bash
pytest tests -q --maxfail=1 --disable-warnings
```

### 如需生成结果文件

可补充：

```bash
pytest tests -q --junitxml=tests/reports/junit.xml
```

## 6.1 运行态接口测试前置要求

- 当需要验证运行状态下的接口行为时，必须先确认本地联调所需的基础服务是否已启动。
- 对于本项目常见的鉴权链路，运行态接口测试前通常至少需要启动：
  - `bgioneco-auth`
  - `bgioneco-gateway`
  - `bgioneco-upms-biz`
- 如果业务接口所在服务本身也需要联调，则还必须同时启动对应业务服务，例如：
  - `bgioneco-sec-basic-biz`
- 运行态接口测试默认应优先通过网关入口访问，不应默认绕过鉴权链路直连业务服务。
- 若基础服务未启动、网关未启动或业务服务未启动，不得声称运行态接口测试已完成。

## 6.2 Token 获取标准方式

- 本地联调时，如需获取管理员 Token，默认优先使用以下标准链路：
  - 网关地址：`http://127.0.0.1:9999`
  - Token 接口：`/auth/oauth2/token`
  - `Authorization` 头：`Basic dGVzdDp0ZXN0`
  - `Content-Type`：`application/x-www-form-urlencoded`
  - `grant_type=password`
  - `scope=server`
- 标准获取命令如下：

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

- 如测试脚本需要自动登录，默认应兼容上述请求方式。
- 当前已确认的本地联调 Token 返回结构示例包含以下关键字段：
  - `access_token`
  - `token_type`
  - `expires_in`
  - `scope`
  - `client_id`
  - `username`
  - `user_id`
- 测试脚本至少应从响应体中提取并使用 `access_token`。
- 如需要增强登录链路校验，建议同时断言：
  - `token_type == Bearer`
  - `client_id == test`
  - `username == test`
  - `scope` 中包含 `server`
- 若项目环境使用了不同账号、密码、Basic 头或网关端口，可通过环境变量覆盖，但必须在测试文档中说明实际使用值来源。

## 7. 执行结果记录要求

- 后端任务文档和接口测试文档中，必须记录：
  - 实际执行命令
  - 执行时间
  - 执行环境
  - 已启动的联调服务
  - Token 获取方式
  - 通过数量
  - 失败数量
  - 失败用例标识
  - 报告文件路径（如有）
- 不允许只写“测试通过”，不写执行命令和结果摘要。

## 8. 阶段推进判定规则

### 允许进入下一阶段

必须同时满足：

- `Pytest + Requests` 测试脚本已编写完成
- 测试脚本已实际执行
- `P0` 相关测试全部通过
- 不存在未评估的高风险失败项
- 执行结果已记录到对应文档

### 不允许进入下一阶段

任一情况出现即禁止推进：

- 没有测试脚本
- 脚本未实际执行
- 脚本执行失败
- 失败项涉及 `P0` 主链路
- 只有口头说明，没有执行结果记录

## 9. 与测试用例的关系

- `9-test-case` 负责定义“测什么”。
- `10-api-test` 和后端完成校验中的 Pytest 脚本负责证明“真的测了什么、结果是什么”。
- 测试脚本应尽量与测试用例编号对应，例如：
  - `TC-01 -> test_order_create_success`
  - `TC-02 -> test_order_create_invalid_param`

## 10. 最低交付标准

在声称“后端任务已完成”前，至少应具备：

- `tests/` 目录下的可执行 Pytest 脚本
- 基于 `requests` 的真实 HTTP 调用
- 对 `P0` 主流程和关键异常的断言
- 一次真实执行记录
- 文档中的结果登记

未达到以上标准，不得将后端任务、接口测试或流程控制状态更新为允许进入下一步。
