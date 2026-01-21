# Dify 敏感内容审计 API 扩展

轻量级的 Dify 敏感内容审计 API 扩展，使用 FlashText 进行敏感词匹配。

## 功能特性

- 支持分类敏感词检测（暴力、色情、政治、自定义）
- 不区分大小写匹配
- 简单二元响应（PASS/BLOCK）
- 审核日志记录
- 支持热更新敏感词库

## 快速开始

### 1. 安装 uv（如果未安装）

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. 创建虚拟环境并安装依赖

```bash
uv venv
uv pip install -e .
```

### 3. 配置环境变量（可选）

```bash
export API_KEY="your-api-key"     # API 密钥，默认 dify-moderation-api-key
export PORT=8000                  # 服务端口，默认 8000
```

### 4. 启动服务

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. 本地调试（使用 ngrok）

```bash
ngrok http 8000
```

## 敏感词库管理

敏感词库位于 `keywords/` 目录下，按类别分文件存放：

```
keywords/
├── violence.txt     # 暴力类敏感词
├── porn.txt         # 色情类敏感词
├── politics.txt     # 政治类敏感词
└── custom.txt       # 自定义敏感词
```

### 编辑敏感词

直接编辑对应的 txt 文件，每行一个敏感词：

```bash
vim keywords/violence.txt
```

### 热更新

修改敏感词库后，无需重启服务，调用以下接口重新加载：

```bash
curl -X POST http://localhost:8000/reload
```

## API 接口

### 主端点

**URL**: `/`

**Method**: `POST`

**Headers**:
- `Content-Type: application/json`
- `Authorization: Bearer {api_key}`

**请求体**:
```json
{
  "point": "moderation",
  "params": {
    "inputs": { "text": "待审核的文本" },
    "query": "可选的查询文本"
  }
}
```

**响应（无敏感词）**:
```json
{
  "ver": "1.0",
  "suggested_action": "PASS",
  "feedback": "内容审核通过",
  "keywords": []
}
```

**响应（有敏感词）**:
```json
{
  "ver": "1.0",
  "suggested_action": "BLOCK",
  "feedback": "检测到敏感词: 暴力词1, 暴力词2 (类别: violence)",
  "keywords": ["暴力词1", "暴力词2"]
}
```

### Ping 校验

Dify 配置 API 时会自动发送 ping 请求验证可用性：

**请求体**:
```json
{
  "point": "ping",
  "params": {}
}
```

**响应**:
```json
{
  "result": "pong"
}
```

### 健康检查

**URL**: `/health`

**Method**: `GET`

**响应**:
```json
{
  "status": "ok",
  "keywords_loaded": 25
}
```

## Dify API 扩展

本项目实现了 Dify 的 [API 扩展](https://docs.dify.ai/zh/use-dify/workspace/api-extension/api-extension) 模块，用于扩展 Dify 平台功能。

### API 规范

#### 请求方式
```
POST {Your-API-Endpoint}
```

#### 请求头

| Header | Value | 说明 |
|--------|-------|------|
| `Content-Type` | `application/json` | 请求内容为 JSON 格式 |
| `Authorization` | `Bearer {api_key}` | API Key 用于鉴权 |

#### 请求体结构

```json
{
  "point": "扩展点名称",
  "params": { ... }
}
```

### 校验机制

Dify 配置 API 扩展时会自动验证可用性：

**验证请求**:
```json
{"point": "ping"}
```

**期望响应**:
```json
{"result": "pong"}
```

### 在 Dify 中使用

#### 方式一：对话应用敏感内容审查

1. 进入 Dify **工作室** -> 创建**对话应用**
2. 进入 **编排** 页面，启用 **内容审查**
3. 选择 **自定义 API**，填写：
   - API 地址: `https://your-domain.com/`
   - API Key: 在服务端配置的密钥
4. 点击 **验证** 确认连接成功

#### 方式二：作为工作流节点

1. 进入 Dify **工作室** -> 创建**工作流应用**
2. 在编排页面，添加 **内容审查** 节点
3. 选择 **自定义 API**，填写 API 地址和密钥
4. 将节点连接到其他节点使用

#### 方式三：API 调用

直接调用 API 扩展端点进行敏感词检测：

```bash
curl -X POST https://your-domain.com/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "point": "moderation",
    "params": {
      "inputs": {"text": "待审核的文本内容"},
      "app_id": "your-app-id"
    }
  }'
```

## Dify 配置

1. 进入 Dify 工作台 -> 设置 -> API 扩展
2. 填写扩展 API 地址: `https://your-domain.com/`
3. 填写 API Key（与服务端配置一致）
4. 点击"验证"确认连接成功

## 日志

审核日志保存在 `logs/moderation.log`，格式如下：

```
2024-01-21 10:30:45 | INFO | action="PASS" categories="" text="正常文本" keywords=[]
2024-01-21 10:31:20 | INFO | action="BLOCK" categories="violence(2)" text="包含暴力的文本" keywords=["暴力词1", "暴力词2"]
```

## 项目结构

```
dify_moderation/
├── pyproject.toml              # uv项目配置
├── main.py                     # FastAPI应用主入口（仅启动服务）
├── src/
│   └── dify_moderation/
│       ├── __init__.py         # 包导出
│       ├── config.py           # 配置（API_KEY, 路径等）
│       ├── logging.py          # 日志配置
│       ├── keyword.py          # 敏感词加载与检测
│       ├── models.py           # Pydantic 数据模型
│       └── api.py              # FastAPI 路由端点
├── keywords/                   # 敏感词库目录
│   ├── violence.txt            # 暴力类敏感词
│   ├── porn.txt                # 色情类敏感词
│   ├── politics.txt            # 政治类敏感词
│   └── custom.txt              # 自定义敏感词
├── logs/                       # 日志目录
│   └── moderation.log          # 审核日志
├── README.md                   # 项目文档
```

## License

MIT
