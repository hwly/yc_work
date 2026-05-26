# Bug Auto-fix Platform v1

## 启动

```bash
# 安装依赖
pip install fastapi uvicorn openai pymongo pydantic python-multipart

# 设置环境变量 (或直接修改 server.py 中的 Config 类)
set MONGO_HOST=172.18.255.7
set MONGO_PORT=27018
set MONGO_USER=sdet
set MONGO_PASS=sdet2019`
set LLM_API_KEY=sk-xxx
set LLM_MODEL=gpt-4o

# 启动服务
python server.py
# 服务运行在 http://localhost:8000
```

## API 使用流程

### 1. 格式化 Bug 单
```bash
# 粘贴文本
curl -X POST http://localhost:8000/bug-batches/format \
  -H "Content-Type: application/json" \
  -d '{"text": "pid=20170001854: 继承公告解析失败\npid=0034853: 协助执行公告人名提取错误"}'

# 上传文件
curl -X POST http://localhost:8000/bug-batches/format/file \
  -F "file=@bugs.txt" \
  -F 'model_config_json={"provider":"openai","model":"gpt-4o","api_key":"sk-xxx"}'
```

### 2. 查看格式化结果
```bash
curl http://localhost:8000/bug-batches/{batch_id}
```

### 3. 启动修复会话
```bash
curl -X POST http://localhost:8000/repair-sessions/start \
  -H "Content-Type: application/json" \
  -d '{
    "batch_id": "abc12345",
    "parser_script": "./parsers/parse_real_estate.py",
    "model_config": {"provider":"openai","model":"gpt-4o","api_key":"sk-xxx"},
    "mongo_config": {"host":"172.18.255.7","port":27018,"username":"sdet","password":"sdet2019`","database":"yuancheng","collection":"zkszrzyhghj_bdcdj"}
  }'
```

### 4. 修复循环 (逐 pid)
```bash
SESSION_ID="xyz12345"

# 发起修复尝试
curl -X POST http://localhost:8000/repair-sessions/$SESSION_ID/attempt

# 查看状态
curl http://localhost:8000/repair-sessions/$SESSION_ID

# 确认通过 -> 推进到下一个 pid
curl -X POST "http://localhost:8000/repair-sessions/$SESSION_ID/approve?comment=修复正确"

# 拒绝 -> 继续修改当前 pid
curl -X POST "http://localhost:8000/repair-sessions/$SESSION_ID/reject?comment=人名还是有问题"
```

### 5. 下载结果
```bash
curl http://localhost:8000/repair-sessions/$SESSION_ID/csv -o repair.csv
```

## 数据存储

- `data/batch_{batch_id}.json` — 结构化 bug 单
- `data/repair_{batch_id}.csv` — 每次修复尝试 + 人工确认记录
- MongoDB 仅只读, 不回写
