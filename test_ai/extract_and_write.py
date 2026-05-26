import webbrowser
import threading

import pymongo
from flask import Flask, request, render_template_string
from pymongo import MongoClient

# --- 配置区域 ---
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "your_database_name"  # 请修改为实际数据库名
MONGO_PARAMS = {
    'host': 'mongodb://172.18.255.7/admin',
    'port': 27018,
    'username': 'crawler',
    'password': 'Crawler2019#',
}
app = Flask(__name__)
# HTML 模板：包含输入框和渲染区域
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>MongoDB 实时渲染工具</title>
    <style>
        /* 全局重置 */
        body { 
            margin: 0; 
            padding: 0; 
            font-family: sans-serif; 
            background: #f5f5f5; 
        }
        /* --- 左上角固定输入框样式 --- */
        .fixed-controls {
            position: fixed;       /* 固定定位 */
            top: 0;
            left: 0;
            z-index: 1000;         /* 确保在最上层 */
            background: white;
            padding: 10px 15px;
            border-bottom-right-radius: 8px; /* 右下角圆角 */
            box-shadow: 0 2px 10px rgba(0,0,0,0.15); /* 阴影 */
            font-size: 12px;       /* 字体变小 */
        }
        .fixed-controls label {
            display: block;
            font-weight: bold;
            margin-bottom: 2px;
            color: #333;
        }
        .fixed-controls input[type="text"] {
            width: 100px;          /* 宽度变小 */
            padding: 4px 6px;      /* 内边距变小 */
            border: 1px solid #ccc;
            border-radius: 3px;
            font-size: 12px;
            margin-bottom: 5px;
            display: block;
        }
        .fixed-controls button {
            width: 100%;
            padding: 4px 0;        /* 按钮变小 */
            background: #007bff;
            color: white;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            font-size: 12px;
            margin-top: 2px;
        }
        .fixed-controls button:hover {
            background: #0056b3;
        }
        /* --- 中间内容展示区域样式 --- */
        .content-area {
            /* 留出左侧空间避免内容被输入框遮挡 */
            margin-left: 160px; 
            padding: 20px;
            min-height: 100vh;
            box-sizing: border-box;
        }
        /* 错误提示样式 */
        .error-box {
            background-color: #fff0f0;
            border: 1px solid #ffcccc;
            color: #cc0000;
            padding: 10px;
            border-radius: 4px;
            margin-bottom: 10px;
            font-size: 13px;
        }
        /* iframe 样式 */
        iframe {
            width: 100%;
            border: 1px solid #ddd;
            background: white;
            display: block; /* 消除底部留白 */
        }
    </style>
</head>
<body>
    <!-- 1. 左上角固定输入模块 -->
    <div class="fixed-controls">
        <form method="GET" action="/">
            <div>
                <label>SOURCE_ID:</label>
                <input type="text" name="sid" placeholder="sid" value="{{ request.args.get('sid', '') }}" required>
            </div>
            <div>
                <label>PID:</label>
                <input type="text" name="pid" placeholder="pid" value="{{ request.args.get('pid', '') }}" required>
            </div>
            <button type="submit">查询</button>
        </form>
    </div>
    <!-- 2. 中间渲染区域 -->
    <div class="content-area">
        {% if error %}
            <div class="error-box">⚠️ {{ error }}</div>
        {% endif %}
        {% if html_content %}
            <!-- 只显示渲染内容 -->
            <iframe id="render-frame" sandbox="allow-scripts allow-same-origin" srcdoc="{{ html_content }}"></iframe>
        {% else %}
            {% if not error %}
            <div style="text-align: center; color: #999; padding-top: 100px; font-size: 14px;">
                请在左上角输入 SID 和 PID 进行查询
            </div>
            {% endif %}
        {% endif %}
    </div>
    <script>
        // 自动调整 iframe 高度逻辑
        var iframe = document.getElementById('render-frame');
        if(iframe) {
            iframe.onload = function() {
                try {
                    var doc = iframe.contentDocument || iframe.contentWindow.document;
                    // 动态调整高度，减去顶部预留的一些空间，或者直接全高度
                    iframe.style.height = Math.max(doc.documentElement.scrollHeight, window.innerHeight - 50) + 'px';
                } catch(e) {
                    // 如果跨域或脚本限制，给个默认高度
                    iframe.style.height = '800px';
                }
            };
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    html_content = None
    error_msg = None
    # 获取 URL 参数
    sid = request.args.get('sid')
    pid = request.args.get('pid')
    # 只有当参数存在时才查询
    if sid and pid:
        try:
            # 连接 MongoDB (使用您准备好的远程参数)
            conn = pymongo.MongoClient(**MONGO_PARAMS)
            yuancheng = conn['yuancheng']
            source = yuancheng['source']
            # --- 修正点 1 & 2：修正变量引用，并增加空值判断 ---
            source_info = source.find_one({'id': int(sid)})  # 这里 sid 是变量，不要加引号
            if not source_info:
                error_msg = f"在 source 集合中未找到 id 为 '{sid}' 的配置记录。"
            else:
                collection_name = source_info.get('bot_name')
                if not collection_name:
                    error_msg = f"记录 '{sid}' 中缺少 'bot_name' 字段。"
                else:
                    # --- 修正点 3：正确获取集合对象 ---
                    # 直接通过数据库名获取集合，不需要中间的 ['collection']
                    collection = yuancheng[collection_name]
                    # 执行查询
                    # 注意：如果 pid 在数据库中是数字类型，请使用 int(pid)
                    record = collection.find_one({"pid": pid})
                    if record and "html_text" in record:
                        html_content = record["html_text"]
                    elif record:
                        error_msg = f"已找到记录 (PID: {pid})，但记录中缺少 'html_text' 字段。"
                    else:
                        error_msg = f"未找到匹配记录 (集合: {collection_name}, PID: {pid})。"
        except Exception as e:
            error_msg = f"数据库连接或查询错误: {str(e)}"
        finally:
            # 建议养成关闭连接的习惯，尤其是在脚本或简单请求中
            if 'conn' in locals():
                conn.close()
    # 渲染页面
    return render_template_string(
        HTML_TEMPLATE,
        html_content=html_content,
        error=error_msg
    )


def open_browser():
    # 服务启动 1 秒后自动打开浏览器
    threading.Timer(1, lambda: webbrowser.open('http://127.0.0.1:5000')).start()

from flask import jsonify

def _query_html_for_sid_pid(sid, pid):
    html_content = None
    error_msg = None
    try:
        conn = pymongo.MongoClient(**MONGO_PARAMS)
        yuancheng = conn['yuancheng']
        source = yuancheng['source']
        source_info = source.find_one({'id': int(sid)})
        if not source_info:
            error_msg = f"在 source 集合中未找到 id 为 '{sid}' 的配置记录。"
        else:
            collection_name = source_info.get('bot_name')
            if not collection_name:
                error_msg = f"记录 '{sid}' 中缺少 'bot_name' 字段。"
            else:
                collection = yuancheng[collection_name]
                record = collection.find_one({"pid": pid})
                if record and "html_text" in record:
                    html_content = record["html_text"]
                elif record:
                    error_msg = f"已找到记录 (PID: {pid})，但记录中缺少 'html_text' 字段。"
                else:
                    error_msg = f"未找到匹配记录 (集合: {collection_name}, PID: {pid})。"
    except Exception as e:
        error_msg = f"数据库连接或查询错误: {str(e)}"
    finally:
        if 'conn' in locals():
            conn.close()
    return html_content, error_msg

@app.route('/api/query', methods=['POST'])
def api_query():
    data = request.get_json(force=True) or {}
    sid = str(data.get('sid', ''))
    pid = str(data.get('pid', ''))
    html_content, error_msg = _query_html_for_sid_pid(sid, pid)
    if error_msg:
        return jsonify({'error': error_msg}), 400
    return jsonify({'html_content': html_content})


if __name__ == '__main__':
    print("正在启动本地渲染服务...")
    print("请在浏览器中输入参数进行查询。")
    open_browser()
    # 启动 Flask 服务
    app.run(host='127.0.0.1', port=5000, debug=False)