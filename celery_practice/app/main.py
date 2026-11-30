from fastapi import FastAPI
from app.tasks import run_demo_task
from app.celery_app import celery_app

app = FastAPI()

@app.post("/tasks", status_code=202)
def submit_task(seconds: int = 5):
    task = run_demo_task.delay(seconds) # 把任务消息序列化后投递到 broker（Redis 0 号库），然后立即返回一个 AsyncResult 对象
    return {"task_id": task.id, "status": "PENDING"} # Celery 自动生成的 UUID 任务 ID，是调用方后续查询的凭据

@app.get("/tasks/{task_id}")
def get_task(task_id: str):
    result = celery_app.AsyncResult(task_id) # 在访问 .status、.result 等属性时才去 Redis（1 号库）读取

    return {
        "task_id": task_id,
        "status": result.status,
        "progress": result.info if result.status == "PROGRESS" else None,
        # 只有终结了才读取 result.result
        "result": result.result if result.ready() else None,
        "error": str(result.result) if result.failed() else None,
    }
