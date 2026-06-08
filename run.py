import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("CourseQA 问答检索系统")
    print("=" * 60)
    print("启动 FastAPI 服务...")
    print("接口文档：http://127.0.0.1:8000/docs")
    print("健康检查：http://127.0.0.1:8000/health")
    print("=" * 60)
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
