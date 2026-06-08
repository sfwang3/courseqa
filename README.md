# CourseQA — 基于 Markdown 知识库的问答检索系统

CourseQA 是一个基于 Markdown 知识库的智能问答检索系统，支持 TF-IDF、CountVectorizer、BM25 三种检索算法，提供 REST API、Gradio 前端和原生 HTML 前端三种访问方式。

## 功能特性

- **三种检索算法**：TF-IDF（向量检索）、Count（词频统计）、BM25（工业级排序）
- **多前端支持**：FastAPI REST API + Swagger 文档 + Gradio 前端 + 原生 HTML 前端
- **历史记录管理**：支持关键词搜索、时间筛选、标签分类、CSV 导出
- **统计可视化**：每日提问量、高频问题、科目分布图表
- **批量查询**：支持一次提交多个问题批量检索
- **方法对比**：同一问题三种算法结果对比

## 项目结构

```
courseqa/
├── app.py                 # FastAPI 主入口（REST API）
├── app_ui.py              # Gradio 前端界面
├── run.py                 # 启动脚本
├── courseqa.py            # CLI 命令行版本
├── courseqa_core.py       # CLI 核心函数库
├── config/
│   └── settings.py        # 集中配置（路径、参数、阈值）
├── core/
│   └── qa_engine.py       # 检索引擎（TF-IDF / Count / BM25）
├── api/
│   ├── history_api.py     # 历史记录 CRUD
│   └── stats_api.py       # 统计数据接口
├── utils/
│   ├── logger.py          # 日志系统（文件+控制台）
│   ├── file_handler.py    # 文件读写（JSON/CSV/文本）
│   └── time_utils.py      # 时间工具
├── stats/
│   ├── history_stats.py   # 统计函数（Pandas）
│   └── stats_visual.py    # Plotly 可视化
├── static/                # 原生 HTML 前端
│   ├── index.html
│   ├── app.js
│   └── style.css
├── data/
│   ├── md/                # Markdown 知识库
│   └── history.json       # 历史记录存储
├── tests/                 # 测试
└── logs/                  # 日志文件
```

## 环境要求

- Python 3.10+
- 依赖库：`fastapi`, `uvicorn`, `scikit-learn`, `pandas`, `plotly`, `gradio`

## 安装依赖

```bash
pip install fastapi uvicorn scikit-learn pandas plotly gradio
```

## 启动方式

### 方式一：FastAPI 服务（推荐）

```bash
cd courseqa
python run.py
# 或
uvicorn app:app --reload
```

启动后访问：
- 接口文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health
- 原生前端：http://127.0.0.1:8000/ui

### 方式二：Gradio 前端

```bash
cd courseqa
python app_ui.py
```

启动后访问：http://127.0.0.1:7860

## API 接口一览

### 问答检索

| 接口 | 方法 | 说明 |
|------|------|------|
| `/query?query=xxx&top_k=5&method=tfidf&min_score=0.0` | GET | 单条检索 |
| `/query` | POST | 单条检索（请求体） |
| `/query/batch` | POST | 批量检索 |
| `/query/compare?query=xxx&top_k=5` | GET | 三种方法对比 |

**GET /query 参数说明：**

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| query | string | 必填 | 查询问题 |
| top_k | int | 5 | 返回条数 |
| method | string | tfidf | 检索方法：tfidf / count / bm25 |
| min_score | float | 0.0 | 最低相似度阈值 |

**POST /query 请求体示例：**

```json
{
  "query": "Python 变量",
  "top_k": 3,
  "method": "tfidf",
  "min_score": 0.0,
  "tag": "Python"
}
```

**POST /query/batch 请求体示例：**

```json
{
  "queries": ["Python 变量", "FastAPI 路由", "列表推导式"],
  "top_k": 3,
  "method": "tfidf",
  "min_score": 0.0
}
```

### 知识库管理

| 接口 | 方法 | 说明 |
|------|------|------|
| `/documents` | GET | 查看知识库文件列表 |
| `/reindex` | POST | 重建索引（无需重启） |
| `/health` | GET | 健康检查（索引状态） |

### 历史记录

| 接口 | 方法 | 说明 |
|------|------|------|
| `/history` | GET | 查看全部历史 |
| `/history/search?keyword=xxx` | GET | 按关键词搜索 |
| `/history/tag?tag=xxx` | GET | 按标签查询 |
| `/history/time?start_time=xxx&end_time=xxx` | GET | 按时间筛选 |
| `/history/export` | GET | 导出 CSV |
| `/history/{id}` | DELETE | 删除单条 |
| `/history` | DELETE | 清空全部 |

### 统计接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/stats` | GET | 统计数据（每日提问量、高频问题、科目分布） |

## 核心流程

```
Markdown 文件 → 读取文本 → 切分 chunks → 构建 TF-IDF 索引
                                            ↓
用户 query → 向量化 → 计算相似度 → 过滤阈值 → 返回 TopK → API 输出
```

## 检索算法说明

| 算法 | 原理 | 适用场景 |
|------|------|----------|
| TF-IDF | 词频-逆文档频率，衡量词的重要性 | 通用场景，效果稳定 |
| Count | 基于词频向量的余弦相似度 | 简单快速，适合短文本 |
| BM25 | 概率检索模型，工业级排序算法 | 长文档，精准排序 |

## 配置说明

配置文件位于 `config/settings.py`：

```python
# 检索配置
DEFAULT_TOP_K = 5          # 默认返回条数
MIN_SCORE_DEFAULT = 0.0    # 默认相似度阈值
MAX_PREVIEW_CHARS = 200    # 返回文本最大长度

# 历史记录配置
MAX_HISTORY_RECORDS = 1000 # 最大历史记录数
DEFAULT_TAG = "Python"     # 默认标签

# 日志配置
LOG_LEVEL = "INFO"         # 日志等级
```

## 使用示例

### 浏览器访问

```
http://127.0.0.1:8000/query?query=Python 变量&top_k=3&method=tfidf
```

### curl 调用

```bash
# 单条检索
curl "http://127.0.0.1:8000/query?query=Python 变量&top_k=3"

# 批量检索
curl -X POST http://127.0.0.1:8000/query/batch \
  -H "Content-Type: application/json" \
  -d '{"queries": ["Python 变量", "FastAPI 路由"], "top_k": 3}'

# 方法对比
curl "http://127.0.0.1:8000/query/compare?query=Python 变量&top_k=3"
```

## 日志

日志文件位于 `logs/courseqa.log`，包含：
- 请求参数和结果
- 索引加载状态
- 错误信息和异常堆栈

## 许可证

MIT License
