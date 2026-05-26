from flask import Flask, render_template, request, jsonify
import pymysql
from pymysql.cursors import DictCursor
import os
import re

# SQL blocks loader (non-destructive, preserves original SQL with sid placeholder)
SQL_FILE_PATH = os.path.join(os.path.dirname(__file__), 'at(1).sql')
_SQL_BLOCKS_CACHE = None

def _load_sql_blocks():
    global _SQL_BLOCKS_CACHE
    if _SQL_BLOCKS_CACHE is not None:
        return _SQL_BLOCKS_CACHE
    blocks = []
    if not os.path.exists(SQL_FILE_PATH):
        _SQL_BLOCKS_CACHE = blocks
        print("[sql-runner] SQL file not found:", SQL_FILE_PATH)
        return blocks

    current_comments = []
    current_sql = []

    def _flush_block():
        nonlocal blocks, current_comments, current_sql
        if not current_sql:
            return
        comment = ' '.join([c.strip().lstrip('-').strip() for c in current_comments if c.strip()])
        sql = ' '.join([l.strip() for l in current_sql if l.strip()])
        blocks.append({'id': len(blocks), 'comment': comment, 'sql': sql})
        current_comments = []
        current_sql = []

    try:
        with open(SQL_FILE_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                s = line.rstrip('\n')
                if s.strip().startswith('--'):
                    # start of a new comment block
                    if current_sql:
                        _flush_block()
                    current_comments.append(s.strip())
                else:
                    if s.strip():
                        current_sql.append(s)

        if current_sql:
            _flush_block()
        _SQL_BLOCKS_CACHE = blocks
        print("[sql-runner] Parsed SQL blocks:", len(blocks))
        return blocks
    except Exception as e:
        print("[sql-runner] Error parsing SQL blocks:", e)
        _SQL_BLOCKS_CACHE = blocks
        return blocks

def _format_sid_value(sid):
    s = str(sid)
    if s.isdigit():
        return s
    s = s.replace("'", "''")
    return f"'{s}'"

def _substitute_sid(sql, sid):
    value = _format_sid_value(sid)
    return re.sub(r'\\b sid \\b'.replace(' ', ''), value, sql)
import re

app = Flask(__name__)

db_config = {}

def get_connection():
    return pymysql.connect(
        host=db_config.get('host', 'localhost'),
        port=db_config.get('port', 3306),
        user=db_config.get('user', 'root'),
        password=db_config.get('password', ''),
        database=db_config.get('database', ''),
        charset='utf8mb4',
        cursorclass=DictCursor
    )

def parse_sql_file():
    sql_templates = []
    try:
        with open('at(1).sql', 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        return []
    
    lines = content.split('\n')
    current_comment = ""
    current_sql = []
    
    for line in lines:
        stripped = line.strip()
        
        if stripped.startswith('--'):
            if current_sql:
                sql = ' '.join(current_sql)
                if sql.strip():
                    sql_templates.append({
                        'comment': current_comment.strip(),
                        'sql': sql
                    })
                current_sql = []
            current_comment = stripped[2:].strip()
        elif stripped:
            current_sql.append(line.rstrip())
    
    if current_sql:
        sql = ' '.join(current_sql)
        if sql.strip():
            sql_templates.append({
                'comment': current_comment.strip(),
                'sql': sql
            })
    
    return sql_templates

sql_templates = parse_sql_file()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/connect', methods=['POST'])
def connect():
    global db_config
    data = request.json
    db_config = {
        'host': data.get('host', 'localhost'),
        'port': int(data.get('port', 3306)),
        'user': data.get('user', 'root'),
        'password': data.get('password', ''),
        'database': data.get('database', '')
    }
    try:
        conn = get_connection()
        conn.close()
        return jsonify({'success': True, 'message': '连接成功'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_fields', methods=['POST'])
def get_fields():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DESCRIBE asset_real_estate_register")
        fields = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'fields': [f['Field'] for f in fields]})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_sql_blocks', methods=['GET'])
def get_sql_blocks():
    blocks = _load_sql_blocks()
    if not blocks:
        # try fallback parse using alternative parser if block list is empty
        try:
            blocks_alt = []
            with open(SQL_FILE_PATH, 'r', encoding='utf-8') as f:
                lines = f.read().splitlines()
            current_comment = ''
            current_sql = []
            for line in lines:
                if line.strip().startswith('--'):
                    if current_sql:
                        blocks_alt.append({'id': len(blocks_alt), 'comment': current_comment.strip(), 'sql': ' '.join(current_sql).strip()})
                        current_sql = []
                    current_comment = line.strip()[2:].strip()
                else:
                    if line.strip():
                        current_sql.append(line.strip())
            if current_sql:
                blocks_alt.append({'id': len(blocks_alt), 'comment': current_comment.strip(), 'sql': ' '.join(current_sql).strip()})
            if blocks_alt:
                blocks = blocks_alt
                _SQL_BLOCKS_CACHE = blocks_alt
        except Exception as _e:
            pass
    return jsonify([{'id': b['id'], 'comment': b['comment'], 'sql': b['sql']} for b in blocks])

@app.route('/execute_block', methods=['POST'])
def execute_block():
    data = request.json or {}
    sid = data.get('sid', '')
    index = int(data.get('index', -1))
    blocks = _load_sql_blocks()
    if index < 0 or index >= len(blocks):
        return jsonify({'success': False, 'index': index, 'message': 'Invalid block index'})
    block = blocks[index]
    sql_to_run = _substitute_sid(block['sql'], sid)
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_to_run)
        if sql_to_run.strip().lower().startswith('select'):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            count = len(rows)
            cursor.close()
            conn.close()
            return jsonify({
                'success': True,
                'index': index,
                'comment': block['comment'],
                'sql': sql_to_run,
                'columns': columns,
                'data': rows,
                'count': count,
            })
        else:
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            conn.close()
            return jsonify({'success': True, 'index': index, 'comment': block['comment'], 'sql': sql_to_run, 'count': affected})
    except Exception as e:
        return jsonify({'success': False, 'index': index, 'comment': block['comment'], 'sql': sql_to_run, 'message': str(e)})

def _exec_sql(sql):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        if sql.strip().lower().startswith('select'):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            cursor.close()
            conn.close()
            return {'success': True, 'columns': columns, 'data': rows, 'count': len(rows)}
        else:
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            conn.close()
            return {'success': True, 'count': affected}
    except Exception as e:
        return {'success': False, 'message': str(e)}

@app.route('/execute_field', methods=['POST'])
def execute_field():
    data = request.json or {}
    sid = data.get('sid', '')
    field = data.get('field', '')
    if not sid or not field:
        return jsonify({'success': False, 'message': 'Missing sid or field'})
    if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', field):
        return jsonify({'success': False, 'message': 'Invalid field name'})
    sid_value = _format_sid_value(sid)
    sql = f"SELECT {field}, COUNT(*) AS cnt FROM asset_real_estate_register a WHERE a.source_id={sid_value} AND a.delete_time=0 AND {field} <> '' GROUP BY {field} ORDER BY cnt DESC LIMIT 100;"
    return jsonify(_exec_sql(sql))

@app.route('/execute_head_tail', methods=['POST'])
def execute_head_tail():
    data = request.json or {}
    sid = data.get('sid', '')
    fields = data.get('fields', []) or []
    if not sid or not fields:
        return jsonify({'success': False, 'message': 'Missing sid or fields'})
    results = []
    for field in fields:
        if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', field):
            return jsonify({'success': False, 'message': f'Invalid field: {field}'})
        sid_value = _format_sid_value(sid)
        sql_head = f"SELECT LEFT({field},1) AS head, {field}, COUNT(*) AS cnt FROM asset_real_estate_register a WHERE a.source_id={sid_value} AND a.delete_time=0 AND {field} <> '' GROUP BY LEFT({field},1) ORDER BY cnt DESC LIMIT 50;"
        sql_tail = f"SELECT RIGHT({field},1) AS tail, {field}, COUNT(*) AS cnt FROM asset_real_estate_register a WHERE a.source_id={sid_value} AND a.delete_time=0 AND {field} <> '' GROUP BY RIGHT({field},1) ORDER BY cnt DESC LIMIT 50;"
        head = _exec_sql(sql_head)
        tail = _exec_sql(sql_tail)
        results.append({'field': field, 'head': head, 'tail': tail})
    return jsonify({'success': True, 'results': results})
@app.route('/execute', methods=['POST'])
def execute():
    data = request.json
    sql = data.get('sql', '')
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        if sql.strip().lower().startswith('select'):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            cursor.close()
            conn.close()
            return jsonify({'success': True, 'columns': columns, 'data': rows, 'count': len(rows)})
        else:
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            conn.close()
            return jsonify({'success': True, 'message': f'影响行数: {affected}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_sql_templates')
def get_sql_templates():
    return jsonify({'templates': sql_templates})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
