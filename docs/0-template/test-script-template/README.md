# 测试脚手架模板

> 用途：提供一套可直接复制的 `Pytest + Requests` 测试脚手架示例，作为后端任务完成校验和接口测试的起始模板。  
> 适用场景：当项目需要补充标准化接口测试脚本时，可基于本目录快速创建对应需求目录下的 `10-api-test/tests/` 目录并按业务扩展。

## 推荐落地方式

将本目录中的文件复制到目标需求目录的 `docs/<需求名>/10-api-test/tests/` 下，并按实际接口、鉴权方式、返回结构和环境变量进行调整。

## 目录说明

```text
docs/<需求名>/10-api-test/tests/
  conftest.py
  pytest.ini
  requirements-test.txt
  api/
    test_sample_api.py
  smoke/
    test_sample_smoke.py
  regression/
    test_sample_regression.py
  data/
    sample_create_payload.json
  reports/
    README.md
```

## 使用建议

- 先修改 `conftest.py` 中的基础地址、鉴权头和通用请求封装。
- 当前模板已按项目默认约定预置：
  - 统一响应结构：`R<T>`
  - 成功判断：`code = 0`
  - 失败判断：`code = 1`
  - 分页请求参数：`current`、`size`
  - 分页响应字段：`records`、`total`
- 运行态接口测试前，默认应先确认以下服务已启动：
  - `bgioneco-auth`
  - `bgioneco-gateway`
  - `bgioneco-upms-biz`
  - 如涉及具体业务接口，再补充对应业务服务，例如 `bgioneco-sec-basic-biz`
- 运行态接口测试默认通过网关地址访问：`http://127.0.0.1:9999`
- 如项目需要登录换取 Token，可通过环境变量配置：
  - `TEST_LOGIN_PATH`
  - `TEST_USERNAME`
  - `TEST_PASSWORD`
  - `TEST_CLIENT_ID`
  - `TEST_CLIENT_SECRET`
  - `TEST_SCOPE`
  - `TEST_GRANT_TYPE`
  - `TEST_BASIC_AUTH`
- 当前模板默认按本地联调标准方式获取 Token：
  - 登录路径：`/auth/oauth2/token`
  - Basic 头：`Basic dGVzdDp0ZXN0`
  - `grant_type=password`
  - `scope=server`
- 当前模板默认兼容如下 Token 返回结构要点：
  - 从响应体读取 `access_token`
  - 断言 `token_type = Bearer`
  - 若响应中包含 `client_id`、`username`、`scope`，则分别校验是否与登录参数一致
- 再把 `test_sample_api.py` 替换为本次需求的真实接口测试。
- 用 `smoke/` 保留主链路冒烟测试。
- 用 `regression/` 记录历史问题回归测试。
- 执行命令建议使用：

```bash
pytest docs/<需求名>/10-api-test/tests -q --maxfail=1 --disable-warnings --junitxml=docs/<需求名>/10-api-test/tests/reports/junit.xml
```
