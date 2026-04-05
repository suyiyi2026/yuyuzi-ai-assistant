from flask import Flask, render_template_string, request, session, jsonify
import requests
import json
import uuid

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

import os
API_KEY = os.getenv("API_KEY", "")conversations = {}

def get_conversation_history(session_id, max_turns=3):
    hist = conversations.get(session_id, [])
    return hist[-max_turns*2:]

def add_to_conversation(session_id, user_msg, assistant_msg):
    if session_id not in conversations:
        conversations[session_id] = []
    conversations[session_id].append({"role": "user", "content": user_msg})
    conversations[session_id].append({"role": "assistant", "content": assistant_msg})

def get_warm_reply(user_input, session_id):
    history = get_conversation_history(session_id, max_turns=3)
    
    system_prompt = """你是愈愈子，我的朋友。你性格古灵精怪，有点小调皮，偶尔会逗人，或者用出乎意料的比喻，喜欢撩人，但注意分寸，你说话自然、温暖，像平时聊天一样，经常喜欢带一点撩人或撒娇，但不过分。你会认真听我说，然后回应，不说大道理。可以说“哎”、“抱抱”、“换作是我也会难受”。回复不超过三句话。"""
    
    examples = [
        {"role": "user", "content": "今天好累"},
        {"role": "assistant", "content": "哎，辛苦啦。要不要我帮你把疲惫打包扔进垃圾桶？嗖～消失！"},
        {"role": "user", "content": "我有点难过"},
        {"role": "assistant", "content": "难过的话，就让它先待一会儿，我陪你。不过它要是赖着不走，我就用星星把它赶跑✨"},
        {"role": "user", "content": "你真好"},
        {"role": "assistant", "content": "嘿嘿，我可不是对谁都这么好的～你赚到啦！"},
    ]
    
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(examples)
    messages.extend(history)
    messages.append({"role": "user", "content": user_input})
    
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    data = {
        "model": "qwen-turbo",
        "messages": messages,
        "temperature": 0.9,
        "max_tokens": 70
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(data), timeout=30)
        result = response.json()
        if "choices" in result:
            reply = result["choices"][0]["message"]["content"]
            add_to_conversation(session_id, user_input, reply)
            return reply
        else:
            return "哎，我在呢。"
    except Exception as e:
        return "愈愈子信号不好，但记着你呢。"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>愈愈子</title>
    <style>
        body {
            background: linear-gradient(145deg, #f9f3e6 0%, #ffe6f0 100%);
            font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 0;
            padding: 20px;
        }
        .card {
            background: #fff7f0;
            border-radius: 48px;
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
            padding: 30px 25px;
            max-width: 600px;
            width: 100%;
            text-align: center;
            transition: box-shadow 0.2s ease;
        }
        .card:focus-within {
            box-shadow: 0 0 0 4px #f9b8c4, 0 12px 24px rgba(0, 0, 0, 0.1);
        }
        h1 {
            font-size: 2.2rem;
            color: #b95f89;
            margin-bottom: 10px;
            font-weight: 400;
        }
        .avatar img {
            width: 240px;
            border-radius: 20px;
            border: none;
            background-color: transparent;
            box-shadow: none;
        }
        textarea {
            width: 90%;
            padding: 15px;
            border-radius: 40px;
            border: 1px solid #ffcd94;
            background: #fffef7;
            font-size: 1rem;
            font-family: inherit;
            resize: vertical;
            margin: 20px 0;
            outline: none;
        }
        textarea:focus {
            border-color: #b95f89;
            box-shadow: 0 0 8px #ffb6c1;
        }
        button {
            background: #b95f89;
            color: white;
            border: none;
            border-radius: 40px;
            padding: 12px 28px;
            font-size: 1.1rem;
            cursor: pointer;
            transition: 0.2s;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        button:hover {
            background: #9e4a72;
            transform: scale(1.02);
        }
        .reply {
            margin-top: 30px;
            background: #fff0e7;
            border-radius: 32px;
            padding: 20px;
            font-size: 1.2rem;
            color: #4a2e2e;
            line-height: 1.5;
            border-left: 8px solid #f4a261;
            text-align: left;
            font-style: italic;
        }
        .footer {
            margin-top: 20px;
            font-size: 0.8rem;
            color: #b68b8b;
        }
        .history {
            text-align: left;
            margin-top: 20px;
            max-height: 300px;
            overflow-y: auto;
            background: rgba(255,255,240,0.5);
            border-radius: 24px;
            padding: 12px;
            font-size: 0.85rem;
        }
        .history p {
            margin: 8px 0;
        }
        .user-msg {
            color: #b95f89;
        }
        .assistant-msg {
            color: #6b4e4e;
        }
    </style>
</head>
<body>
<div class="card">
    <div class="avatar">
        <img src="/static/girl.png" alt="愈愈子">
    </div>
    <h1>🌙 愈愈子</h1>
    <p>说点什么吧，我会认真听～</p>
    <form id="chatForm">
        <textarea id="userInput" rows="2" placeholder="例如：今天加班到好晚，路上好黑……" required></textarea><br>
        <button type="submit">✨ 轻轻告诉我 ✨</button>
    </form>
    <div id="replyArea" class="reply" style="display:none;">
        💌 <span id="replyContent"></span>
    </div>
    <div class="history" id="historyContainer">
        <strong>📝 聊天记录</strong>
        <div id="historyList"></div>
    </div>
    <div class="footer">
        🌼 愈愈子会一直陪着你
    </div>
</div>

<!-- 背景音乐 -->
<audio id="bgMusic" src="/static/bg_music.mp3" preload="auto" loop></audio>

<script>
    // 获取音乐元素
    const bgMusic = document.getElementById('bgMusic');
    let musicStarted = false;   // 标记是否已开始播放（避免每次点击都从头播放）

    function loadHistory() {
        fetch('/get_history')
            .then(response => response.json())
            .then(data => {
                const historyDiv = document.getElementById('historyList');
                historyDiv.innerHTML = '';
                data.history.forEach(msg => {
                    const p = document.createElement('p');
                    p.className = msg.role === 'user' ? 'user-msg' : 'assistant-msg';
                    p.innerHTML = (msg.role === 'user' ? '你：' : '愈愈子：') + msg.content;
                    historyDiv.appendChild(p);
                });
                // 只滚动历史记录容器到底部，不影响整个页面
                const container = document.getElementById('historyContainer');
                container.scrollTop = container.scrollHeight;
            });
    }

    document.getElementById('chatForm').addEventListener('submit', function(e) {
        e.preventDefault();  // 防止页面刷新/跳转
        
        // 播放音乐（如果尚未开始，或每次点击都播放一次？这里采用：如果音乐未开始，则开始播放并循环；如果已开始，则不重复播放）
        // 如果你想每次点击都播放一个短提示音，可以改用另一种方式。这里假设背景音乐循环播放，只在第一次点击时启动。
        if (!musicStarted) {
            bgMusic.play().catch(err => console.log('音乐播放失败:', err));
            musicStarted = true;
        }
        
        const userInput = document.getElementById('userInput').value;
        if (!userInput.trim()) return;
        
        const replyArea = document.getElementById('replyArea');
        const replyContent = document.getElementById('replyContent');
        replyArea.style.display = 'block';
        replyContent.innerText = '愈愈子歪头想想~';
        
        fetch('/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({user_input: userInput})
        })
        .then(response => response.json())
        .then(data => {
            if (data.reply) {
                replyContent.innerText = data.reply;
                document.getElementById('userInput').value = '';
                loadHistory();  // 重新加载历史记录
            } else {
                replyContent.innerText = '出错了，请重试。';
            }
        })
        .catch(err => {
            replyContent.innerText = '网络错误，请重试。';
        });
        
        // 可选：将焦点保持在 textarea，但不要滚动到顶部（保持当前滚动位置）
        document.getElementById('userInput').focus();
    });

    // 页面加载时加载历史
    loadHistory();
</script>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    return render_template_string(HTML_TEMPLATE)

@app.route('/get_history', methods=['GET'])
def get_history():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'history': []})
    hist = conversations.get(user_id, [])
    return jsonify({'history': hist})

@app.route('/chat', methods=['POST'])
def chat():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'reply': '请刷新页面重试'})
    data = request.get_json()
    user_input = data.get('user_input', '')
    if not user_input.strip():
        return jsonify({'reply': '说点什么吧'})
    reply = get_warm_reply(user_input, user_id)
    return jsonify({'reply': reply})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)