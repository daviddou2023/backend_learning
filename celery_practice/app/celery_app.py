from celery import Celery

celery_app = Celery(
    "demo", # 应用名称用于标识 Celery 应用
    broker="redis://redis:6379/0", # 消息代理的地址，生产者把任务消息发到这里
    backend="redis://redis:6379/1", # 结果后端的地址，任务执行结果存在这里
    include=["app.tasks"],
)

celery_app.conf.update(
    task_track_started=True, # 任务被 worker 真正开始执行时会上报 STARTED 状态。
    result_expires=3600, # 任务结果（存在 backend 里的）保留 3600 秒（1 小时）后过期自动清理。
)