from typing import List, Dict, Any, Optional

# In-memory state store for To-Do tasks
_TODO_STORE: List[Dict[str, Any]] = [
    {"id": 1, "task": "Build AI Agent with Core Tools", "status": "completed"},
    {"id": 2, "task": "Integrate Extension Tools", "status": "pending"},
    {"id": 3, "task": "Record 2-minute demo video", "status": "pending"}
]
_NEXT_ID = 4

def manage_todo(action: str = "list", task_text: Optional[str] = None, task_id: Optional[int] = None) -> dict:
    """
    In-memory stateful To-Do list manager.
    Supported actions: 'list', 'add', 'complete', 'delete', 'clear'.
    """
    global _TODO_STORE, _NEXT_ID

    act = action.lower().strip() if action else "list"

    if act == "list":
        return {
            "action": "list",
            "total_tasks": len(_TODO_STORE),
            "pending_count": sum(1 for t in _TODO_STORE if t["status"] == "pending"),
            "completed_count": sum(1 for t in _TODO_STORE if t["status"] == "completed"),
            "tasks": _TODO_STORE
        }

    elif act == "add":
        if not task_text or not str(task_text).strip():
            return {"error": "task_text is required to add a task."}
        
        new_item = {
            "id": _NEXT_ID,
            "task": str(task_text).strip(),
            "status": "pending"
        }
        _NEXT_ID += 1
        _TODO_STORE.append(new_item)
        return {
            "action": "add",
            "message": f"Added task #{new_item['id']}: '{new_item['task']}'",
            "task": new_item,
            "total_tasks": len(_TODO_STORE)
        }

    elif act == "complete":
        if task_id is None:
            return {"error": "task_id is required to complete a task."}
        
        for item in _TODO_STORE:
            if item["id"] == int(task_id):
                item["status"] = "completed"
                return {
                    "action": "complete",
                    "message": f"Task #{task_id} '{item['task']}' marked as completed! ✅",
                    "task": item
                }
        return {"error": f"Task with ID #{task_id} not found."}

    elif act == "delete":
        if task_id is None:
            return {"error": "task_id is required to delete a task."}
        
        for idx, item in enumerate(_TODO_STORE):
            if item["id"] == int(task_id):
                removed = _TODO_STORE.pop(idx)
                return {
                    "action": "delete",
                    "message": f"Deleted task #{task_id} '{removed['task']}'",
                    "total_tasks": len(_TODO_STORE)
                }
        return {"error": f"Task with ID #{task_id} not found."}

    elif act == "clear":
        _TODO_STORE = []
        return {
            "action": "clear",
            "message": "All tasks cleared.",
            "total_tasks": 0
        }

    return {"error": f"Unsupported action '{action}'. Choose from 'list', 'add', 'complete', 'delete', 'clear'."}
