# FastAPI 是什么？
FastAPI 是一个基于 Python 的现代 Web 框架，专为构建 API 而设计。它使用 Python 类型提示实现请求体验证、序列化和自动生成文档。FastAPI 基于 Starlette（Web 部分）和 Pydantic（数据验证部分）构建，性能接近 Node.js 和 Go 语言编写的框架，是目前最流行的 Python API 框架之一。

# 如何定义路由？
在 FastAPI 中，使用装饰器定义路由。创建 FastAPI 实例后，通过 `@app.get()`、`@app.post()` 等装饰器将函数绑定到指定的 URL 路径。示例：`@app.get("/") def root(): return {"message": "Hello World"}`。每个路由函数可以独立定义参数、返回类型和文档描述。

# GET 和 POST 请求有什么区别？
GET 请求用于获取资源，参数通过 URL 查询字符串传递，数据量有限且会暴露在 URL 中。POST 请求用于提交数据，参数通过请求体（request body）传递，支持更大的数据量且不会显示在 URL 中。在 FastAPI 中分别使用 `@app.get()` 和 `@app.post()` 装饰器定义。GET 请求应保证幂等性，POST 请求通常会产生副作用。

# 路径参数和查询参数如何使用？
路径参数是 URL 路径中的动态部分，在路由中使用花括号定义，例如 `@app.get("/items/{item_id}")`。查询参数是 URL 中 `?` 后面的键值对，直接在函数中声明为参数即可自动识别。FastAPI 会根据类型提示自动解析和验证参数，路径参数是必填的，而查询参数可以设置默认值变为可选。

# 请求体如何验证？
使用 Pydantic 模型定义请求体的结构，在路由函数中将其声明为参数即可。FastAPI 会自动解析 JSON 请求体、验证数据类型并返回详细的错误信息。示例：定义一个 `class Item(BaseModel)` 包含 `name: str` 和 `price: float`，然后在路由中使用 `item: Item` 接收和验证请求数据。

# Pydantic 模型的作用是什么？
Pydantic 模型是 FastAPI 的核心组件，用于定义数据的结构和验证规则。通过继承 `BaseModel` 类并声明带有类型提示的字段来创建模型。Pydantic 自动处理数据解析、类型转换、验证和序列化。支持嵌套模型、可选字段（`Optional`）、默认值和自定义验证器，确保 API 接收和返回的数据格式正确。

# FastAPI 如何自动生成文档？
FastAPI 内置自动生成 API 文档的功能。启动应用后，访问 `/docs` 可以看到 Swagger UI 交互式文档，访问 `/redoc` 可以看到 ReDoc 文档。文档基于 OpenAPI 标准生成，包含所有路由、参数、请求体和响应模型的定义。路由函数中的文档字符串（docstring）和 Pydantic 模型的字段描述会自动显示在文档中。

# 什么是依赖注入？
依赖注入是 FastAPI 通过 `Depends()` 实现的一种设计模式，用于管理共享逻辑和资源。可以将数据库连接、认证检查、分页等通用逻辑定义为一个函数，然后在路由参数中通过 `Depends(function)` 引入。FastAPI 会自动调用依赖函数并注入返回值。依赖可以嵌套，支持在依赖中使用其他依赖，形成依赖树。

# 如何添加中间件？
中间件是在请求被路由处理之前和响应返回之后执行的函数。使用 `@app.middleware("http")` 装饰器定义中间件，接收 `request` 和 `call_next` 参数。中间件可以执行日志记录、请求修改、响应修改、性能统计等操作。示例：`@app.middleware("http") async def add_process_time_header(request, call_next): ...`。多个中间件按添加顺序依次执行。

# CORS 如何设置？
CORS（跨域资源共享）用于控制浏览器跨域请求。FastAPI 通过 `CORSMiddleware` 中间件实现。需要在应用启动时添加该中间件，并配置允许的源（origins）、方法（methods）、头信息（headers）等参数。常见配置为 `allow_origins=["*"]` 允许所有来源，生产环境应限制为具体的域名以保证安全。

# 异步路由和同步路由有什么区别？
FastAPI 支持同步和异步两种路由处理函数。使用 `async def` 定义的路由是异步的，适用于调用异步库（如异步数据库驱动）。使用普通 `def` 定义的路由是同步的，FastAPI 会在线程池中运行它以避免阻塞事件循环。对于 IO 密集型操作，使用异步路由可以提升并发性能；对于 CPU 密集型操作，同步路由可能更合适。

# 如何处理文件上传？
FastAPI 使用 `UploadFile` 和 `File` 处理文件上传。`UploadFile` 提供异步读取文件内容的方法，如 `read()`、`write()`、`seek()`。在路由函数中使用 `file: UploadFile = File(...)` 声明文件参数。支持同时上传多个文件，可用于处理图片、文档等各类文件上传场景。上传的文件以临时文件形式存储在服务器内存或磁盘上。

# 如何配置环境变量？
推荐使用 Pydantic 的 `Settings` 模型管理配置。通过继承 `BaseSettings` 类定义配置项，FastAPI 会自动从环境变量、`.env` 文件等来源读取配置值。示例：`class Settings(BaseSettings): database_url: str = "sqlite:///db.sqlite3"`。使用时实例化 Settings 对象并通过依赖注入传递给路由函数，便于测试和切换配置。

# 如何实现用户认证？
FastAPI 支持多种认证方式，包括 OAuth2、JWT（JSON Web Token）、API Key 等。推荐使用 `OAuth2PasswordBearer` 和 `python-jose` 库实现 JWT 认证。认证逻辑通常封装在依赖函数中，使用 `Depends()` 注入到需要保护的路由中。密码存储应先使用哈希算法（如 bcrypt）处理，不要明文存储用户密码。

# 如何处理数据库操作？
FastAPI 不强制使用特定的数据库库，可以配合 SQLAlchemy、Tortoise ORM、SQLModel 等 ORM 使用。常见模式是在依赖中获取数据库会话，在路由函数中使用该会话执行查询，并在响应返回前关闭会话。异步数据库操作需要使用支持异步的数据库驱动（如 `asyncpg`、`aiomysql`），并在异步路由中执行。
