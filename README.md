# 人脸识别通行管理系统

基于 FastAPI 的人脸识别通行管理后端服务，提供用户管理、通行记录追踪和现代化前端界面。

## 功能特性

- 🔐 **用户认证** - JWT Token 登录/登出，安全的 API 访问控制
- 👥 **用户管理** - 添加、编辑、删除用户，支持人脸特征向量存储
- 📊 **数据概览** - 实时统计用户数量、通行记录、今日通行数
- 📝 **通行记录** - 记录用户通行信息，支持 CSV 导出
- 🔍 **实时搜索** - 用户列表实时过滤搜索
- 🎨 **现代化 UI** - 玻璃态设计，响应式布局

## 技术栈

### 后端

- **FastAPI** - 高性能 Python Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **SQLite** - 轻量级数据库
- **PyJWT** - JWT 认证
- **Uvicorn** - ASGI 服务器

### 前端

- **原生 JavaScript** - 无需构建工具
- **CSS3** - 现代化样式设计
- **Font Awesome** - 图标库

## 项目结构

```
Facereco_Client/
├── src/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI 应用入口
│   │   ├── models.py        # 数据库模型
│   │   ├── schemas.py       # Pydantic 数据模式
│   │   ├── crud.py          # 数据库操作
│   │   ├── config.py        # 配置管理
│   │   ├── auth.py          # JWT 认证模块
│   │   └── database.py      # 数据库连接
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py         # 用户路由
│   │   └── items.py         # 物品路由
│   ├── frontend/
│   │   ├── index.html       # 前端主页面
│   │   ├── styles.css       # 样式文件
│   │   └── app.js           # 前端交互逻辑
│   ├── static/
│   │   └── index.html       # 静态文件服务入口
│   └── test/
│       └── server.py        # 测试服务器
├── deploy_config.json       # 部署配置
├── requirements.txt         # Python 依赖
├── run_test.bat            # 测试运行脚本
├── test_api.py             # API 测试脚本
└── sql_app.db              # SQLite 数据库
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务器

```bash
# 方式一：从 src/app 目录启动
cd src/app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 方式二：从 src 目录启动
cd src
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 访问应用

- **前端界面**: http://localhost:8000/static/index.html
- **API 文档**: http://localhost:8000/docs
- **API 测试**: http://localhost:8000/redoc

### 4. 默认管理员账户

- **用户名**: `admin`
- **密码**: `admin123`

## API 接口

### 认证接口

| 方法 | 路径           | 描述                     |
| ---- | -------------- | ------------------------ |
| POST | `/api/login` | 用户登录，返回 JWT Token |
| GET  | `/api/me`    | 获取当前登录用户信息     |

### 用户接口

| 方法   | 路径                 | 描述         |
| ------ | -------------------- | ------------ |
| GET    | `/users/`          | 获取用户列表 |
| GET    | `/users/{user_id}` | 获取指定用户 |
| POST   | `/users/`          | 创建新用户   |
| PUT    | `/users/{user_id}` | 更新用户信息 |
| DELETE | `/users/{user_id}` | 删除用户     |

### 通行记录接口

| 方法 | 路径                          | 描述             |
| ---- | ----------------------------- | ---------------- |
| GET  | `/pass_records/`            | 获取通行记录列表 |
| GET  | `/pass_records/{record_id}` | 获取指定记录     |
| POST | `/pass_records/`            | 创建新记录       |

## 配置说明

### 部署配置 (deploy_config.json)

```json
{
  "app_name": "人脸识别通行管理系统",
  "version": "1.0.0",
  "deployment": {
    "environment": "production",
    "host": "0.0.0.0",
    "port": 8000,
    "workers": 4
  },
  "security": {
    "jwt_secret_key": "your-secret-key-change-in-production",
    "access_token_expire_minutes": 30
  }
}
```

### 环境变量

| 变量               | 描述       | 默认值           |
| ------------------ | ---------- | ---------------- |
| `JWT_SECRET_KEY` | JWT 密钥   | 配置文件中设置   |
| `DATABASE_URL`   | 数据库连接 | `./sql_app.db` |

## 开发指南

### 添加新用户

```python
from src.app.crud import create_user
from src.app.database import get_db

db = next(get_db())
user = create_user(db, name="张三", face_vector=[0.1, 0.2, ...])
```

### 添加通行记录

```python
from src.app.crud import create_pass_record

record = create_pass_record(
    db,
    user_id=1,
    location="大门",
    timestamp="2024-01-01T10:00:00"
)
```

## 测试

### 运行 API 测试

```bash
python test_api.py
```

### 运行测试服务器

```bash
run_test.bat
```

## 安全注意事项

1. **生产环境** - 请修改 `deploy_config.json` 中的 `jwt_secret_key`
2. **默认账户** - 首次部署后请修改默认管理员密码
3. **CORS 配置** - 生产环境应限制允许的源
4. **数据库备份** - 定期备份 `sql_app.db` 文件

## 故障排除

### 常见问题

**Q: 无法启动服务器？**

- 检查端口 8000 是否被占用
- 确认已安装所有依赖

**Q: 前端无法加载？**

- 确认服务器已启动
- 检查浏览器控制台错误

**Q: 登录失败？**

- 确认用户名和密码正确
- 检查 API 服务是否正常运行

### 日志查看

服务器日志会显示在终端中，包含请求信息和错误详情。

## 许可证

本项目仅供学习和内部使用。

## 联系方式

如有问题或建议，请联系开发团队。

---

**版本**: 1.0.0
**最后更新**: 2024 年 3 月
