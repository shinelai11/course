# 智慧英语学习伙伴 - 快速启动指南

## 🚀 快速开始

### 系统要求
- **Python**: 3.8 或更高版本
- **Node.js**: 16 或更高版本
- **内存**: 至少 8GB RAM (推荐 16GB)
- **存储**: 至少 10GB 可用空间

### 一键启动
```bash
# 克隆项目
git clone <repository-url>
cd ai-english-learning

# 一键启动所有服务
python start_system.py
```

启动后，系统将自动：
1. 检查系统依赖
2. 安装Python和Node.js依赖
3. 启动后端API服务 (http://localhost:8000)
4. 启动前端应用 (http://localhost:3000)
5. 检查服务状态

## 📱 访问系统

- **前端应用**: http://localhost:3000
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 🛠️ 手动启动

### 1. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 2. 安装Node.js依赖
```bash
cd frontend
npm install
cd ..
```

### 3. 启动后端服务
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 启动前端应用
```bash
cd frontend
npm start
```

## 🎯 核心功能体验

### 1. 用户注册
访问 http://localhost:3000，完成用户注册和学习档案设置：
- 选择学习目标
- 设置学习风格偏好
- 选择兴趣领域

### 2. AI智能推荐
系统将基于您的档案自动生成个性化学习推荐：
- 词汇学习内容
- 语法练习
- 阅读理解材料
- 听力训练

### 3. 自适应学习
体验AI驱动的个性化学习：
- 动态难度调整
- 实时学习反馈
- 智能内容生成
- 学习路径优化

### 4. 能力评估
进行智能评估测试：
- 多维度技能评估
- 精准错误诊断
- 个性化改进建议
- 学习进度跟踪

## 🔧 开发模式

### 后端开发
```bash
cd backend
# 启动开发服务器
uvicorn main:app --reload

# 运行测试
pytest

# 代码格式化
black .
isort .
```

### 前端开发
```bash
cd frontend
# 启动开发服务器
npm start

# 运行测试
npm test

# 代码检查
npm run lint
npm run lint:fix
```

### AI引擎开发
```bash
# 测试AI引擎
python -m pytest ai-engine/tests/

# 交互式测试
python -c "
from ai_engine.core.tutor_engine import DynamicAITutorCore
tutor = DynamicAITutorCore()
# 进行测试...
"
```

## 📊 系统监控

### 健康检查
```bash
# 检查后端服务
curl http://localhost:8000/health

# 检查前端服务
curl http://localhost:3000
```

### 日志查看
```bash
# 查看后端日志
tail -f backend/logs/app.log

# 查看前端日志
# 在浏览器开发者工具中查看
```

## 🐛 故障排除

### 常见问题

#### 1. 端口被占用
```bash
# 查找占用端口的进程
lsof -i :8000
lsof -i :3000

# 杀死进程
kill -9 <PID>
```

#### 2. 依赖安装失败
```bash
# 清理缓存重新安装
pip cache purge
pip install -r requirements.txt --no-cache-dir

# Node.js依赖
cd frontend
rm -rf node_modules package-lock.json
npm install
```

#### 3. AI模型加载失败
```bash
# 检查模型文件
ls -la ai-engine/models/

# 重新下载模型
python -c "
from transformers import AutoTokenizer, AutoModel
tokenizer = AutoTokenizer.from_pretrained('gpt2')
model = AutoModel.from_pretrained('gpt2')
"
```

#### 4. 数据库连接问题
```bash
# 检查数据库服务
sudo systemctl status postgresql
sudo systemctl status redis

# 启动服务
sudo systemctl start postgresql
sudo systemctl start redis
```

### 性能优化

#### 1. 内存优化
```bash
# 增加Python内存限制
export PYTHONMALLOC=malloc
export PYTHONDEVMODE=1

# 优化Node.js内存
export NODE_OPTIONS="--max-old-space-size=4096"
```

#### 2. 模型优化
```python
# 使用GPU加速 (如果可用)
import torch
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# 模型量化
from transformers import AutoModel
model = AutoModel.from_pretrained('gpt2')
model = torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
```

## 📚 学习资源

### 文档
- [系统架构文档](docs/系统架构文档.md)
- [API文档](http://localhost:8000/docs)
- [开发指南](docs/开发指南.md)

### 示例代码
```python
# 使用AI导师API
import requests

# 获取学习推荐
response = requests.post('http://localhost:8000/api/learning/recommendations', 
    json={
        'session_context': {'user_level': 0.5},
        'preferred_duration': 30
    }
)
recommendation = response.json()

# 提交评估结果
response = requests.post('http://localhost:8000/api/assessment/submit',
    json={
        'assessment_type': 'vocabulary',
        'answers': {'question_1': 'correct_answer'},
        'time_taken': 120
    }
)
result = response.json()
```

### 测试数据
```python
# 创建测试用户
test_user = {
    'user_id': 'test_user_001',
    'learning_goals': ['improve_vocabulary', 'enhance_grammar'],
    'learning_style': 'visual',
    'interests': ['technology', 'business']
}

# 模拟学习会话
session_data = {
    'content_items': ['vocab_001', 'grammar_001'],
    'completion_rate': 0.85,
    'accuracy_rate': 0.78,
    'engagement_score': 0.82
}
```

## 🚀 部署到生产环境

### Docker部署
```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 环境变量配置
```bash
# 创建环境配置文件
cp .env.example .env

# 编辑配置
vim .env
```

### 生产环境检查清单
- [ ] 数据库连接配置
- [ ] Redis缓存配置
- [ ] 日志级别设置
- [ ] 安全配置
- [ ] 性能监控
- [ ] 备份策略

## 🤝 贡献指南

### 代码贡献
1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 创建 Pull Request

### 问题报告
- 使用 GitHub Issues 报告问题
- 提供详细的错误信息和复现步骤
- 包含系统环境信息

### 功能建议
- 在 GitHub Discussions 中讨论新功能
- 提供详细的功能描述和使用场景
- 考虑技术可行性和实现复杂度

## 📞 技术支持

### 联系方式
- **邮箱**: support@ai-english-learning.com
- **GitHub**: https://github.com/ai-english-learning
- **文档**: https://docs.ai-english-learning.com

### 社区支持
- **Discord**: https://discord.gg/ai-english-learning
- **论坛**: https://forum.ai-english-learning.com
- **微信群**: 扫描二维码加入

## 🎉 开始您的AI学习之旅

现在您已经成功启动了智慧英语学习伙伴系统！开始体验AI驱动的个性化英语学习：

1. **注册账户** - 创建您的学习档案
2. **完成评估** - 让AI了解您的水平
3. **开始学习** - 体验个性化推荐内容
4. **跟踪进度** - 查看学习分析和建议
5. **持续优化** - AI将根据您的表现不断调整

祝您学习愉快！🎓✨