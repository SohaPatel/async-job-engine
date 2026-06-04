class TaskRegistry:
    def __init__(self):
        self.active_tasks = set()
        self.completed_tasks = 0
        self.failed_tasks = 0
        self.cancelled_tasks = 0

    def add_task(self, task_id):
        self.active_tasks.add(task_id)

    def complete_task(self, task_id):
        self.active_tasks.discard(task_id)
        self.completed_tasks += 1

    def fail_task(self, task_id):
        self.active_tasks.discard(task_id)
        self.failed_tasks += 1

    def cancel_task(self, task_id):
        self.active_tasks.discard(task_id)
        self.cancelled_tasks += 1

    def print_stats(self):
        print("\n===== TASK STATS =====")
        print(f"Active: {len(self.active_tasks)}")
        print(f"Completed: {self.completed_tasks}")
        print(f"Failed: {self.failed_tasks}")
        print(f"Cancelled: {self.cancelled_tasks}")


task_registry = TaskRegistry()