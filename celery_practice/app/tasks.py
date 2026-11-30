import time
from app.celery_app import celery_app

# 加上 bind=True 后，Celery 会把当前任务实例作为第一个参数自动传进来
@celery_app.task(bind=True)
def run_demo_task(self, seconds: int):
    self.update_state(
        # Celery 允许你上报任意自定义状态名
        state="PROGRESS",
        meta={"step": "处理中"},
    )

    # 模拟一个耗时操作
    time.sleep(seconds)
    return {"messages": "任务完成"}