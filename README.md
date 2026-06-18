# A股实时行情 API

基于 [akshare](https://github.com/akfamily/akshare) 的 FastAPI 微服务，供 Dify / LLM Agent 工作流通过 HTTP Request 节点调用。

## 端点

| 端点 | 返回格式 | 说明 |
|------|----------|------|
| `GET /market` | JSON | 五大指数 + 北向资金 |
| `GET /market/text` | 纯文本 | 格式化的行情摘要，可直接塞入 LLM prompt |
| `GET /health` | JSON | 健康检查 |

## 快速部署

### Railway

```bash
# 推送到 GitHub 后，在 railway.com 一键部署
# Root Directory: /tool (如果用 tool/ 里的那个)
# 或直接部署整个项目（Streamlit 前端 + API）
```

### 本地

```bash
pip install fastapi uvicorn akshare
uvicorn tool.market_api:app --host 0.0.0.0 --port 8000
```

## 在 Dify 中使用

HTTP Request 节点导入：

```bash
curl https://你的域名/market/text
```

下游 LLM 节点引用 `{{#http_request.body#}}` 即可获得实时行情文本。
