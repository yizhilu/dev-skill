# 前端规范说明

目标是统一前端项目的技术选型、编码规范、数据约束、组件使用方式与常见实现模式，作为项目开发与评审的基准规范。

## 1. 基础环境与技术栈

### 1.1 运行与开发环境

- 操作系统支持：macOS / Linux / Windows
- Node.js：`>= 16.0.0`
- 包管理器：`pnpm` 优先，兼容 `npm >= 7.0.0`
- 开发语言：TypeScript `4.9.5`
- TypeScript 配置：启用严格模式 `strict: true`

### 1.2 核心框架

- 前端框架：Vue `3.5.13`，统一使用 Composition API
- 路由管理：Vue Router `4.1.6`
- 状态管理：Pinia `2.0.32`
- UI 组件库：Element Plus `2.5.0`
- CSS 框架：Tailwind CSS `3.0.24`
- 构建工具：Vite `4.3.3`

### 1.3 开发工具

- IDE 推荐：VSCode + Volar
- 代码格式化：Prettier `2.8.4`
- 代码检查：ESLint `8.34.0` + `@typescript-eslint 5.53.0`

## 2. 工程目录约定

前端工程标准目录如下：

```text
front/
├── src/
│   ├── api/           # API接口定义
│   ├── assets/        # 静态资源
│   ├── components/    # 公共组件
│   ├── directive/     # 自定义指令
│   ├── hooks/         # 组合式函数
│   ├── i18n/          # 国际化配置
│   ├── layout/        # 布局组件
│   ├── router/        # 路由配置
│   ├── stores/        # Pinia状态管理
│   ├── theme/         # 主题样式
│   ├── types/         # 类型定义
│   ├── utils/         # 工具函数
│   └── views/         # 页面视图
├── public/            # 公共资源
├── docker/            # Docker配置
└── plugins/           # Vite插件
```

## 3. 编码与命名规范

### 3.1 命名规范

| 类型 | 风格 | 示例 | 说明 |
|------|------|------|------|
| 组件文件 | PascalCase | `UserManagement.vue` | 多单词大驼峰 |
| 组合式函数 | camelCase | `useTable.ts` | 必须 `use` 前缀 |
| API 文件 | camelCase | `user.ts` | 按业务模块命名 |
| 工具函数 | camelCase | `formatDate.ts` | 建议动词开头 |
| 常量 | SCREAMING_SNAKE_CASE | `MAX_RETRY_COUNT` | 全大写加下划线 |
| 类型/接口 | PascalCase | `UserInfo`、`TableProps` | 大驼峰 |
| 变量/函数 | camelCase | `getUserList` | 小驼峰 |
| 私有变量 | _camelCase | `_privateVar` | 下划线前缀 |
| 布尔变量 | is/has 前缀 | `isLoading` | 语义明确 |

### 3.2 代码风格

- 缩进统一使用 `Tab`
- 单行建议不超过 `120` 字符
- 字符串和对象键统一使用单引号
- 语句末尾必须加分号
- 函数之间保留 1 个空行，逻辑块之间适当留空
- 对象格式使用 `{ key: value }`
- 数组允许尾逗号，如 `[1, 2,]`

### 3.3 注释规范

- 文件头建议包含作者、日期、版权等说明
- 方法必须优先使用 JSDoc
- 复杂逻辑需要补充说明业务意图，而不是重复代码表面含义

## 4. 通用技术约束

### 4.1 组件与方法复用优先级

遵循以下优先级：

1. 优先复用 `hooks`、`utils` 中已有能力
2. 优先使用 Element Plus 官方组件
3. 现有能力不能满足时，才允许开发自研新组件，且需评审通过

### 4.2 日志、异常与安全

- 禁止在业务代码中直接保留 `console` 输出，生产构建应自动移除
- 必须统一处理全局异常和错误提示
- 安全措施包括：
  - XSS 防护
  - 请求加密（如 `crypto-js`）
  - Token 鉴权，按既定方案存储

### 4.3 构建与部署

- 本地开发：`npm run dev`
- 测试构建：`npm run build:test`
- 生产构建：`npm run build:prod`
- 构建输出目录：`dist_manager`
- Docker 镜像基于 Nginx

## 5. 接口与数据规范

### 5.1 接口约定

- API 路径命名采用 `业务模块/操作`，如 `admin/user/page`
- HTTP 方法遵循标准语义：
  - `GET` 查询
  - `POST` 创建
  - `PUT` 更新
  - `DELETE` 删除
- 响应统一使用 `R<T>` 结构
  - `code = 0` 表示成功
  - `code = 1` 表示失败
- 数据模型必须定义 TypeScript 接口，并集中放在 `types/` 目录

### 5.2 Long 与 ID 类型规范

- 后端 Long 类型在前端一律使用 `string`
- 所有主键、外键、关联 ID、路由中传递的 ID 字段都统一使用 `string`
- 原因：JavaScript 的安全整数范围有限，直接使用 `number` 会有精度丢失风险

示例：

```ts
interface UserInfo {
	id: string;
}
```

### 5.3 路由参数传递

- 路由 query 中传递数字时，发送方需要先 `toString()`
- 接收方再通过 `Number()` 转回数值
- 对可选值必须做空值保护

示例：

```ts
router.push({
	query: {
		longitude: row.longitude?.toString(),
		latitude: row.latitude?.toString(),
	},
});

const longitude = ref<number | undefined>(
	route.query.longitude ? Number(route.query.longitude) : undefined,
);
```

### 5.4 组件间数据传递

- 父子或跨层级组件传值优先按 Vue 标准模式处理
- 组件树中的共享数据可使用 `provide / inject`
- 传递响应式对象时应直接传 `ref`
- 计算属性中访问注入值时，要使用可选链与条件判断，避免空值错误

## 6. 字段命名一致性规范

### 6.1 统一原则

- 同一业务含义的字段，在前端接口、后端 DTO、实体类中必须尽量同名
- 命名优先级：实体字段名 > DTO 字段名 > 前端接口字段名
- 前端设计字段时优先参考后端实体命名

### 6.2 约束要求

- 禁止同义异名
- 字段名必须能准确表达业务语义
- 项目内应逐步形成统一术语表
- 代码评审必须检查字段命名一致性问题

## 7. 独立路由表单页关闭规范

适用于“列表页进入独立新增/编辑页，且页面进入 `tagsViewList`”的场景。

要求如下：

- 保存成功后或主动返回列表前，先关闭当前标签页
- 统一使用 `mittBus.emit('onCurrentContextmenuClick', ...)` 关闭当前 `tagsView`
- `pathItem` 统一通过 `Session.get('tagsViewList')` 和当前 `route.path` 匹配
- 执行顺序必须是：先关闭标签页，再 `router.push()` 返回列表页

## 8. 组件使用规范

### 8.1 图片上传组件 UploadImg

组件路径：

```text
/@/components/Upload/Image.vue
```

使用要求：

- 必须使用 `v-model:imageUrl` 进行双向绑定
- `fileType` 传 MIME 类型数组，如 `image/jpeg`
- `fileSize` 单位为 MB
- 默认上传接口为 `/admin/sys-file/upload`
- 上传接口返回结果需包含 `data.url`
- 可结合 `el-form` 做表单校验
- 可通过 `width`、`height`、`borderRadius` 控制展示样式

常见能力：

- 拖拽上传
- 图片预览
- 查看、编辑、删除
- 文件类型与大小校验
- 禁用态控制
- 自定义空状态与提示插槽

典型场景：

- 图标上传
- 用户头像上传
- 表单中的图片字段上传

### 8.2 经纬度拾取组件 LocationPicker

组件路径：

```text
/@/components/LocationPicker/index.vue
```

使用要求：

- 通过 `ref` 调用 `openDialog(lng?, lat?)` 打开弹窗
- 通过 `confirm` 事件回传经纬度
- 支持宽高、地图中心点和缩放级别配置
- 传入已有坐标时应支持回显、定位和标记显示
- 依赖高德地图能力，使用前要确认相关 SDK 已完成加载

组件特性：

- 点击地图拾取坐标
- 实时显示当前坐标
- 支持已有坐标回显
- 支持地图中心和缩放自定义
- 返回经纬度精度为 6 位小数

典型场景：

- 场馆、点位、设备等位置配置
- 表单中辅助用户快速选取经纬度

## 9. 列表编辑功能实现规范

对于“列表数据新增/编辑共用一个弹窗组件”的场景，推荐如下模式：

### 9.1 基本模式

- 列表中提供编辑按钮
- 新增时将编辑态数据置空
- 编辑时将当前行数据赋给 `editingData`
- 弹窗统一通过 `visible` + `data` 控制

### 9.2 异步数据时序要求

- 弹窗打开后，如果依赖下拉选项、关联数据等异步资源，必须先等待加载完成
- 禁止在异步数据未加载完成时直接进行表单回显或关联计算
- 推荐在 `watch(() => props.visible, async ...)` 中使用 `await Promise.all(...)`

### 9.3 数据回显处理

- 编辑态下使用 `Object.assign` 回填表单
- 复杂关联对象需要提前转换成表单可直接使用的字段
- 常见处理方式包括：
  - 对象数组转换为 ID 数组
  - 分类集合转换为 `categoryIds`
  - 嵌套结构拍平后再回显

### 9.4 表单重置要求

- 新增态必须执行统一的 `resetForm`
- 重置时应显式设置默认值
- 不要依赖残留状态自动覆盖

## 10. 前端开发落地要求

开发过程中应统一遵守以下原则：

1. 先复用、后扩展，避免重复造轮子
2. 严格保证字段命名与后端一致
3. 所有 ID 和 Long 字段统一按 `string` 处理
4. 路由和组件传值必须显式转换类型
5. 弹窗编辑类场景必须处理好异步时序和表单重置
6. 上传、地图等公共组件优先复用已有组件，不重复封装
7. 独立表单页在保存返回时必须主动关闭标签页，避免残留

## 11. 推荐评审检查清单

- 是否遵守既有目录结构与命名规则
- 是否优先复用了现有 hooks、utils、公共组件
- 是否存在 `console`、类型不严谨或未统一异常处理的问题
- 是否将所有 ID / Long 字段定义为 `string`
- 是否保证前后端字段命名一致
- 是否正确处理路由参数类型转换
- 是否遵循 UploadImg、LocationPicker 等公共组件的标准用法
- 是否处理好弹窗编辑场景下的异步加载、回显与重置
- 是否在独立路由表单页中正确关闭 `tagsView`
