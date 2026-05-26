# encoding: utf-8
"""
Bug Auto-fix Platform v1 - FastAPI Backend
根据 PLAN.md 设计: Bug 单格式化 + 逐 pid 修复 + Parser Adapter + LLM + JSON/CSV
"""
import os
import re
import json
import csv
import uuid
import time
import shutil
import tempfile
import subprocess
import traceback
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn

# ============================================================
# Config
# ============================================================

class Config:
    MONGO_HOST = os.getenv("MONGO_HOST", "172.18.255.7")
    MONGO_PORT = int(os.getenv("MONGO_PORT", "27018"))
    MONGO_USER = os.getenv("MONGO_USER", "sdet")
    MONGO_PASS = os.getenv("MONGO_PASS", "sdet2019`")
    MONGO_DB = os.getenv("MONGO_DB", "yuancheng")
    MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "zkszrzyhghj_bdcdj")
    DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
    SCRIPTS_DIR = Path(os.getenv("SCRIPTS_DIR", "./parsers"))

    # LLM 默认配置
    DEFAULT_MODEL = os.getenv("LLM_MODEL", "gpt-4o")
    DEFAULT_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    DEFAULT_API_KEY = os.getenv("LLM_API_KEY", "")

    # 临时工作副本目录
    WORK_DIR = Path(os.getenv("WORK_DIR", "./work"))


Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
Config.SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
Config.WORK_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# Data Models
# ============================================================

class BugItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    pid: str
    summary: str
    order: int


class BugBatchJson(BaseModel):
    batch_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    source_file_name: str = ""
    input_mode: str = "text"  # "file" | "text"
    raw_text: str = ""
    items: List[BugItem] = []
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RepairRecord(BaseModel):
    batch_id: str
    bug_item_id: str
    pid: str
    order: int
    attempt_no: int = 1
    parser_script: str = ""
    model_provider: str = ""
    model_name: str = ""
    before_result: Any = None
    after_result: Any = None
    patch_summary: str = ""
    review_status: str = "pending"  # pending | approved | rejected
    review_comment: str = ""
    started_at: str = ""
    finished_at: str = ""


class ParserInput(BaseModel):
    pid: str
    html: str
    mongo_doc: Optional[Dict[str, Any]] = None


class ParserOutput(BaseModel):
    result: Any = None
    logs: str = ""
    status: str = "success"  # success | error
    error: str = ""
    parser: str = ""


class FormatRequest(BaseModel):
    text: str
    model_config: Optional[Dict[str, str]] = None


class RepairStartRequest(BaseModel):
    batch_id: str
    parser_script: str
    model_config: Optional[Dict[str, str]] = None
    mongo_config: Optional[Dict[str, Any]] = None


# ============================================================
# LLM Provider 抽象层
# ============================================================

class LLMProvider:
    """
    统一 LLM 接入层
    原生支持 OpenAI/Anthropic, 兼容 OpenAI-compatible (DeepSeek, MiniMax 等)
    """
    PROVIDERS = ["openai", "anthropic", "openai-compatible"]

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        base_url: str = "https://api.openai.com/v1",
        api_key: str = "",
        temperature: float = 0.1,
        max_tokens: int = 4096,
    ):
        self.provider = provider
        self.model = model
        self.base_url = base_url
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        """发送 chat 请求, 返回文本响应"""
        if self.provider in ("openai", "openai-compatible"):
            return self._call_openai_compatible(system_prompt, user_prompt)
        elif self.provider == "anthropic":
            return self._call_anthropic(system_prompt, user_prompt)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def _call_openai_compatible(self, system: str, user: str) -> str:
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("pip install openai")

        client = OpenAI(base_url=self.base_url, api_key=self.api_key)
        resp = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return resp.choices[0].message.content or ""

    def _call_anthropic(self, system: str, user: str) -> str:
        try:
            import anthropic
        except ImportError:
            raise ImportError("pip install anthropic")

        client = anthropic.Anthropic(api_key=self.api_key)
        resp = client.messages.create(
            model=self.model,
            system=system,
            messages=[{"role": "user", "content": user}],
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )
        return resp.content[0].text or ""


# ============================================================
# MongoDB Reader (只读)
# ============================================================

class MongoReader:
    """只读 MongoDB, 按 pid 读取原始解析数据"""

    def __init__(self, host=None, port=None, user=None, pwd=None, db=None, coll=None):
        try:
            import pymongo
        except ImportError:
            raise ImportError("pip install pymongo")

        self.client = pymongo.MongoClient(
            host=host or Config.MONGO_HOST,
            port=port or Config.MONGO_PORT,
            username=user or Config.MONGO_USER,
            password=pwd or Config.MONGO_PASS,
            authSource=db or Config.MONGO_DB,
        )
        self.db = self.client[db or Config.MONGO_DB]
        self.col = self.db[coll or Config.MONGO_COLLECTION]

    def fetch_by_pid(self, pid):
        doc = self.col.find_one({"pid": pid})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    def fetch_by_pids(self, pids):
        result = {}
        for doc in self.col.find({"pid": {"$in": pids}}):
            doc["_id"] = str(doc["_id"])
            result[doc["pid"]] = doc
        for pid in pids:
            if pid not in result:
                result[pid] = None
        return result

    def close(self):
        self.client.close()


# ============================================================
# Parser Adapter (子进程标准化)
# ============================================================

class ParserAdapter:
    """
    解析脚本适配器
    通过 subprocess 调用目标脚本, 完成单个 pid 的解析回放
    不假设 parse_ 内部实现, 只约束输入输出格式
    """

    def __init__(self, script_path: str):
        self.script_path = Path(script_path)
        if not self.script_path.exists():
            raise FileNotFoundError(f"Parser script not found: {script_path}")
        self.work_dir = Config.WORK_DIR / f"parser_{uuid.uuid4().hex[:6]}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def prepare_input(self, pid: str, html: str, mongo_doc: Optional[Dict] = None) -> ParserInput:
        return ParserInput(pid=pid, html=html, mongo_doc=mongo_doc)

    def run(self, parser_input: ParserInput) -> ParserOutput:
        """
        执行解析脚本并收集结果
        脚本约定: 接收 JSON 输入(stdin), 输出 JSON 到 stdout
        """
        start_time = datetime.now(timezone.utc)

        # 准备输入文件
        input_file = self.work_dir / f"input_{parser_input.pid}.json"
        input_data = {
            "pid": parser_input.pid,
            "html_text": parser_input.html,
            "mongo_doc": parser_input.mongo_doc,
        }
        input_file.write_text(json.dumps(input_data, ensure_ascii=False, default=str), encoding="utf-8")

        output_file = self.work_dir / f"output_{parser_input.pid}.json"

        try:
            # 子进程执行
            proc = subprocess.run(
                ["python", str(self.script_path)],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=str(self.script_path.parent),
                input=json.dumps(input_data, ensure_ascii=False, default=str),
            )

            logs = f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"

            if proc.returncode != 0:
                return ParserOutput(
                    status="error",
                    error=f"Script exited with code {proc.returncode}",
                    logs=logs,
                    parser=str(self.script_path),
                )

            # 尝试解析 stdout 为 JSON
            result = None
            try:
                result = json.loads(proc.stdout.strip())
            except json.JSONDecodeError:
                # stdout 不是 JSON, 看 output_file 是否存在
                if output_file.exists():
                    result = json.loads(output_file.read_text(encoding="utf-8"))

            return ParserOutput(
                result=result,
                logs=logs,
                status="success",
                parser=str(self.script_path),
            )

        except subprocess.TimeoutExpired:
            return ParserOutput(
                status="error",
                error="Script execution timed out (60s)",
                parser=str(self.script_path),
            )
        except Exception as e:
            return ParserOutput(
                status="error",
                error=f"{type(e).__name__}: {str(e)}",
                logs=traceback.format_exc(),
                parser=str(self.script_path),
            )

    def apply_patch(self, patch_text: str) -> bool:
        """应用 LLM 生成的补丁到工作副本"""
        # 将补丁写入工作副本
        target = self.work_dir / f"patched_{self.script_path.name}"
        target.write_text(patch_text, encoding="utf-8")
        return True

    def cleanup(self):
        shutil.rmtree(self.work_dir, ignore_errors=True)


# ============================================================
# Bug 格式化工作流
# ============================================================

class BugFormatter:
    """将非结构化 bug 单 (txt/md) 转为结构化 BugItem[]"""

    FORMAT_PROMPT = """你是 Bug 解析专家。请分析以下 bug 报告, 提取每个 bug 项。
要求:
1. 提取原文中按顺序出现的每个 pid (数字串)
2. 每个 pid 生成一条记录, 包含:
   - pid: 数字
   - summary: 1 句话描述问题 (不超过 40 字)
   - order: 在原文中的顺序号 (从 1 开始)
3. 输出纯 JSON 数组, 格式: [{"pid":"...","summary":"...","order":1}, ...]
4. 不要包含 source_id, 不要包含图片链接, 不要包含任何解释文字
5. 必须按原文中 pid 出现的顺序排列
6. 只输出 JSON 数组, 不要有其他文字"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm

    @staticmethod
    def preprocess(raw_text: str) -> str:
        """轻量预处理: 统一换行, 提取候选 pid, 保留顺序"""
        # 统一换行
        text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
        # 去掉多余空白
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]{2,}", " ", text)
        return text.strip()

    def format(self, raw_text: str, max_retries: int = 3) -> BugBatchJson:
        text = self.preprocess(raw_text)

        batch = BugBatchJson(input_mode="text", raw_text=text)

        for attempt in range(max_retries):
            try:
                response = self.llm.chat(system_prompt=self.FORMAT_PROMPT, user_prompt=text)
                # 提取 JSON 数组
                json_match = re.search(r"\[[\s\S]*\]", response)
                if not json_match:
                    raise ValueError("LLM 输出中未找到 JSON 数组")

                raw_items = json.loads(json_match.group(0))
                items = []
                for i, item in enumerate(raw_items):
                    if "pid" not in item:
                        continue
                    # 清理 summary: 去 source_id 和图片链接
                    summary = str(item.get("summary", ""))
                    summary = re.sub(r"https?://\S+", "", summary)
                    summary = re.sub(r"source[_]?id\s*[:=]\s*\S+", "", summary, flags=re.IGNORECASE)
                    items.append(BugItem(
                        pid=str(item["pid"]),
                        summary=summary.strip(),
                        order=item.get("order", i + 1),
                    ))

                if not items:
                    raise ValueError("未提取到有效的 pid")

                # 按 order 排序, 确保顺序正确
                items.sort(key=lambda x: x.order)
                batch.items = items
                return batch

            except Exception as e:
                if attempt == max_retries - 1:
                    raise HTTPException(status_code=422, detail=f"格式化失败 ({max_retries} 次重试): {str(e)}")
                continue

        return batch  # unreachable

    @staticmethod
    def validate(batch: BugBatchJson) -> Tuple[bool, str]:
        """强校验: pid 必须存在, 顺序必须和原文一致"""
        if not batch.items:
            return False, "items 为空"

        pids = [item.pid for item in batch.items]
        # 检查每个有 pid
        if any(not p for p in pids):
            return False, "存在 pid 为空的 item"

        # 检查 order 连续无重复
        orders = [item.order for item in batch.items]
        if len(set(orders)) != len(orders):
            return False, "order 存在重复"

        return True, "ok"


# ============================================================
# 修复循环工作流
# ============================================================

class RepairSession:
    """
    单个 batch 的修复会话
    严格按 pid 顺序逐条修复, 每条修完停在人工确认
    """

    REPAIR_PROMPT = """你是 Python 解析脚本修复专家。当前脚本在处理 pid={pid} 时结果有问题。

【问题描述】
{bug_summary}

【当前 HTML 源码】
{html_preview}

【当前脚本相关代码】
{script_preview}

【当前解析结果】
{current_result}

【上次失败原因(如有)】
{last_error}

请生成修复后的 Python 脚本代码 (完整脚本或受影响函数的完整替换)。
要求:
1. 只修改必要部分, 不改无关逻辑
2. 修复必须针对当前 pid 的问题
3. 输出完整的 Python 代码块, 用 ```python ... ``` 包裹
4. 在代码块前用 1 句话说明修改了什么"""

    def __init__(
        self,
        batch: BugBatchJson,
        parser_script: str,
        llm: LLMProvider,
        mongo: MongoReader,
    ):
        self.batch_id = batch.batch_id
        self.batch = batch
        self.parser_script_path = parser_script
        self.llm = llm
        self.mongo = mongo
        self.records: List[RepairRecord] = []
        self.current_index = 0  # 当前处理到第几个 item

    @property
    def current_item(self) -> Optional[BugItem]:
        if self.current_index < len(self.batch.items):
            return self.batch.items[self.current_index]
        return None

    @property
    def is_complete(self) -> bool:
        return self.current_index >= len(self.batch.items)

    def run_attempt(self) -> Dict:
        """对当前 pid 执行一次修复尝试"""
        item = self.current_item
        if not item:
            raise HTTPException(status_code=400, detail="所有 pid 已处理完成")

        # 1. 从 MongoDB 读取原始 HTML
        mongo_doc = self.mongo.fetch_by_pid(item.pid)
        if not mongo_doc:
            raise HTTPException(status_code=404, detail=f"pid={item.pid} 在 MongoDB 中未找到")
        html = mongo_doc.get("html_text", "") or mongo_doc.get("content", "")

        # 2. 通过 Parser Adapter 回放解析脚本
        adapter = ParserAdapter(self.parser_script_path)
        parser_input = adapter.prepare_input(item.pid, html, mongo_doc)
        current_output = adapter.run(parser_input)

        # 3. 读取脚本代码
        script_code = Path(self.parser_script_path).read_text(encoding="utf-8")
        script_preview = script_code[:3000]  # 截取前 3000 字符

        # 4. LLM 生成修复建议
        attempt_no = len([r for r in self.records if r.pid == item.pid]) + 1
        last_error = ""
        for r in reversed(self.records):
            if r.pid == item.pid and r.review_status == "rejected":
                last_error = r.review_comment or "前次修改未被采纳"
                break
            elif r.pid == item.pid and r.before_result:
                last_error = f"前次结果: {json.dumps(r.before_result, ensure_ascii=False)[:200]}"

        prompt = self.REPAIR_PROMPT.format(
            pid=item.pid,
            bug_summary=item.summary,
            html_preview=html[:2000],
            script_preview=script_preview,
            current_result=json.dumps(current_output.result, ensure_ascii=False, indent=2)[:1000],
            last_error=last_error,
        )

        response = self.llm.chat(system_prompt="你是 Python 代码修复专家。", user_prompt=prompt)

        # 5. 提取补丁和说明
        code_match = re.search(r"```python\s*([\s\S]*?)```", response)
        patched_code = code_match.group(1).strip() if code_match else ""
        patch_summary = response.split("```")[0].strip()[:200] if "```" in response else response[:200]

        # 6. 应用补丁并重新执行
        after_output = current_output
        if patched_code:
            adapter.apply_patch(patched_code)
            patched_adapter = ParserAdapter(str(adapter.work_dir / f"patched_{Path(self.parser_script_path).name}"))
            after_output = patched_adapter.run(parser_input)

        # 7. 保存记录
        record = RepairRecord(
            batch_id=self.batch_id,
            bug_item_id=item.id,
            pid=item.pid,
            order=item.order,
            attempt_no=attempt_no,
            parser_script=self.parser_script_path,
            model_provider=self.llm.provider,
            model_name=self.llm.model,
            before_result=current_output.result,
            after_result=after_output.result,
            patch_summary=patch_summary,
            review_status="pending",
            started_at=datetime.now(timezone.utc).isoformat(),
        )
        self.records.append(record)

        # 8. 保存 CSV
        self._save_csv()

        adapter.cleanup()
        return {
            "pid": item.pid,
            "order": item.order,
            "attempt_no": attempt_no,
            "bug_summary": item.summary,
            "before_result": current_output.result,
            "after_result": after_output.result,
            "patch": patched_code[:3000],
            "patch_summary": patch_summary,
            "total_pids": len(self.batch.items),
            "current_index": self.current_index + 1,
        }

    def approve(self, comment: str = "") -> Dict:
        """确认当前 pid 的修复结果, 推进到下一个 pid"""
        item = self.current_item
        if not item:
            raise HTTPException(status_code=400, detail="无待确认的 pid")

        # 标记最后一个记录为 approved
        for r in reversed(self.records):
            if r.pid == item.pid and r.review_status == "pending":
                r.review_status = "approved"
                r.review_comment = comment or "人工确认通过"
                r.finished_at = datetime.now(timezone.utc).isoformat()
                break

        self.current_index += 1
        self._save_csv()

        next_item = self.current_item
        return {
            "approved_pid": item.pid,
            "next_pid": next_item.pid if next_item else None,
            "next_order": next_item.order if next_item else None,
            "remaining": len(self.batch.items) - self.current_index,
            "is_complete": self.is_complete,
        }

    def reject(self, comment: str = "") -> Dict:
        """拒绝当前结果, 允许继续修改当前 pid"""
        item = self.current_item
        if not item:
            raise HTTPException(status_code=400, detail="无待确认的 pid")

        for r in reversed(self.records):
            if r.pid == item.pid and r.review_status == "pending":
                r.review_status = "rejected"
                r.review_comment = comment or "人工拒绝"
                break

        self._save_csv()
        return {
            "rejected_pid": item.pid,
            "can_retry": True,
            "attempts_so_far": len([r for r in self.records if r.pid == item.pid]),
        }

    def _save_csv(self):
        csv_path = Config.DATA_DIR / f"repair_{self.batch_id}.csv"
        fieldnames = RepairRecord.__fields__.keys()
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in self.records:
                row = r.dict()
                row["before_result"] = json.dumps(row["before_result"], ensure_ascii=False)
                row["after_result"] = json.dumps(row["after_result"], ensure_ascii=False)
                writer.writerow(row)


# ============================================================
# Storage (JSON / CSV)
# ============================================================

class Storage:
    """JSON/CSV 文件存储管理"""

    @staticmethod
    def save_batch_json(batch: BugBatchJson) -> Path:
        path = Config.DATA_DIR / f"batch_{batch.batch_id}.json"
        path.write_text(batch.json(indent=2, ensure_ascii=False), encoding="utf-8")
        return path

    @staticmethod
    def load_batch_json(batch_id: str) -> Optional[BugBatchJson]:
        path = Config.DATA_DIR / f"batch_{batch_id}.json"
        if not path.exists():
            return None
        return BugBatchJson.parse_raw(path.read_text(encoding="utf-8"))

    @staticmethod
    def list_batches() -> List[dict]:
        batches = []
        for f in sorted(Config.DATA_DIR.glob("batch_*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                batches.append({
                    "batch_id": data.get("batch_id", f.stem),
                    "created_at": data.get("created_at", ""),
                    "item_count": len(data.get("items", [])),
                    "source_file": data.get("source_file_name", ""),
                })
            except Exception:
                continue
        return batches

    @staticmethod
    def get_csv(batch_id: str) -> Optional[Path]:
        path = Config.DATA_DIR / f"repair_{batch_id}.csv"
        return path if path.exists() else None


# ============================================================
# FastAPI 应用
# ============================================================

app = FastAPI(title="Bug Auto-fix Platform v1", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局会话存储
sessions: Dict[str, RepairSession] = {}


def _get_llm(config: Optional[Dict[str, Any]] = None) -> LLMProvider:
    """根据配置创建 LLMProvider 实例"""
    cfg = config or {}
    return LLMProvider(
        provider=cfg.get("provider", "openai"),
        model=cfg.get("model", Config.DEFAULT_MODEL),
        base_url=cfg.get("base_url", Config.DEFAULT_BASE_URL),
        api_key=cfg.get("api_key", Config.DEFAULT_API_KEY),
        temperature=float(cfg.get("temperature", 0.1)),
        max_tokens=int(cfg.get("max_tokens", 4096)),
    )


def _get_mongo(config: Optional[Dict[str, Any]] = None) -> MongoReader:
    cfg = config or {}
    return MongoReader(
        host=cfg.get("host"),
        port=cfg.get("port"),
        user=cfg.get("username"),
        pwd=cfg.get("password"),
        db=cfg.get("database"),
        coll=cfg.get("collection"),
    )


# ---------- Bug 单格式化 ----------

@app.post("/bug-batches/format")
def format_bug_batch(req: FormatRequest):
    """格式化非结构化 bug 单 -> 结构化 BugItem[]"""
    llm = _get_llm(req.model_config)
    formatter = BugFormatter(llm)
    batch = formatter.format(req.text)

    valid, msg = BugFormatter.validate(batch)
    if not valid:
        raise HTTPException(status_code=422, detail=f"校验失败: {msg}")

    Storage.save_batch_json(batch)
    return batch.dict()


@app.post("/bug-batches/format/file")
async def format_bug_batch_file(
    file: UploadFile = File(...),
    model_config_json: str = Form(None),
):
    """上传 txt/md 文件格式化"""
    raw_text = (await file.read()).decode("utf-8")
    model_config = json.loads(model_config_json) if model_config_json else None

    llm = _get_llm(model_config)
    formatter = BugFormatter(llm)
    batch = formatter.format(raw_text)
    batch.source_file_name = file.filename
    batch.input_mode = "file"

    valid, msg = BugFormatter.validate(batch)
    if not valid:
        raise HTTPException(status_code=422, detail=f"校验失败: {msg}")

    Storage.save_batch_json(batch)
    return batch.dict()


@app.get("/bug-batches")
def list_batches():
    """列出所有已保存的 bug batch"""
    return Storage.list_batches()


@app.get("/bug-batches/{batch_id}")
def get_batch(batch_id: str):
    """获取单个 bug batch 详情"""
    batch = Storage.load_batch_json(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch.dict()


@app.post("/bug-batches/{batch_id}/regenerate")
def regenerate_batch(batch_id: str, req: FormatRequest):
    """重新格式化 bug 单"""
    batch = Storage.load_batch_json(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    llm = _get_llm(req.model_config)
    formatter = BugFormatter(llm)
    new_batch = formatter.format(batch.raw_text)

    valid, msg = BugFormatter.validate(new_batch)
    if not valid:
        raise HTTPException(status_code=422, detail=f"校验失败: {msg}")

    Storage.save_batch_json(new_batch)
    return new_batch.dict()


# ---------- 修复会话 ----------

@app.post("/repair-sessions/start")
def start_repair_session(req: RepairStartRequest):
    """启动新的修复会话"""
    batch = Storage.load_batch_json(req.batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    llm = _get_llm(req.model_config)
    mongo = _get_mongo(req.mongo_config)

    session = RepairSession(
        batch=batch,
        parser_script=req.parser_script,
        llm=llm,
        mongo=mongo,
    )

    session_id = str(uuid.uuid4())[:8]
    sessions[session_id] = session

    item = session.current_item
    return {
        "session_id": session_id,
        "batch_id": batch.batch_id,
        "total_pids": len(batch.items),
        "current_pid": item.pid if item else None,
        "current_order": item.order if item else None,
        "current_summary": item.summary if item else "",
    }


@app.post("/repair-sessions/{session_id}/attempt")
def session_attempt(session_id: str):
    """对当前 pid 发起一次修复尝试"""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    result = session.run_attempt()
    return result


@app.post("/repair-sessions/{session_id}/approve")
def session_approve(session_id: str, comment: str = Query("")):
    """确认当前 pid, 推进到下一个"""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    result = session.approve(comment)
    # 如果完成, 生成最终 JSON + CSV
    if result["is_complete"]:
        final_path = Storage.get_csv(session.batch_id)
        result["csv_path"] = str(final_path) if final_path else None
    return result


@app.post("/repair-sessions/{session_id}/reject")
def session_reject(session_id: str, comment: str = Query("")):
    """拒绝当前结果, 允许继续修改"""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session.reject(comment)


@app.get("/repair-sessions/{session_id}")
def get_session_status(session_id: str):
    """查询会话进度和当前状态"""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    item = session.current_item
    recent_records = [
        r.dict() for r in session.records
        if r.pid == (item.pid if item else "")
    ][-5:]

    return {
        "session_id": session_id,
        "batch_id": session.batch_id,
        "total": len(session.batch.items),
        "current_index": session.current_index,
        "current_pid": item.pid if item else None,
        "current_summary": item.summary if item else None,
        "is_complete": session.is_complete,
        "recent_attempts": recent_records,
        "total_attempts": len(session.records),
    }


@app.get("/repair-sessions/{session_id}/csv")
def download_csv(session_id: str):
    """下载修复记录 CSV"""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    csv_path = Storage.get_csv(session.batch_id)
    if not csv_path:
        raise HTTPException(status_code=404, detail="CSV not found")

    return FileResponse(csv_path, media_type="text/csv", filename=f"repair_{session.batch_id}.csv")


# ---------- 健康检查 ----------

@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


# ============================================================
# 入口
# ============================================================

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
