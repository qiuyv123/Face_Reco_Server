from flask import Flask, request

app = Flask(__name__)

# 监听 /upload 接口，只接受 POST 请求
@app.route('/upload', methods=['POST'])
def receive_message():
    # 解析收到的 JSON 数据
    data = request.get_json()
    print(f"👉 [Python端] 收到来自 C++ 的消息: {data}")
    
    # 给 C++ 返回个确认消息
    return {"status": "ok", "message": "Python 已经收到你的数据啦！"}

if __name__ == '__main__':
    # 启动在 5000 端口
    app.run(host='0.0.0.0', port=5000)