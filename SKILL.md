# Agent Skills for AI Employee Vault - Bronze Tier

Complete set of AI Agent skills for interacting with the Obsidian vault.

---

## Read Vault
**Description:** Read Markdown files from the Obsidian vault.

**Usage:**
```python
from agent_reader_writer import read_vault_file
content = read_vault_file("Dashboard.md")
```

**Parameters:**
- `file_path`: Relative path from vault root or absolute path

**Returns:** String content of the file

---

## Write Vault
**Description:** Write or append content to Markdown files in the Obsidian vault.

**Usage:**
```python
from agent_reader_writer import write_vault_file, append_to_section
write_vault_file("Needs_Action/task.md", "# Task\nDetails here")
append_to_section("Dashboard.md", "Inbox", "## New Item")
```

**Parameters:**
- `file_path`: Relative path from vault root
- `content`: Markdown content to write
- `section`: Section name in Dashboard.md (for append_to_section)

**Returns:** Boolean success status

---

## Parse Dashboard
**Description:** Parse Dashboard.md and extract sections (Inbox, Needs Action, Done).

**Usage:**
```python
from agent_reader_writer import parse_dashboard
sections = parse_dashboard()
inbox_items = sections.get("Inbox", [])
```

**Returns:** Dictionary with section names as keys and lists of items as values

---

## Move to Done
**Description:** Move an item from Needs Action to Done folder with timestamp.

**Usage:**
```python
from agent_reader_writer import move_to_done
move_to_done("task_name.md", "Completed the task")
```

**Parameters:**
- `item_name`: Name of the file/item to move
- `completion_note`: Optional note about completion

**Returns:** Boolean success status

---

## Check Task Status
**Description:** Check if a task is marked as done (Ralph Wiggum hook - loop until done).

**Usage:**
```python
from agent_reader_writer import is_task_done, wait_for_task_done
if is_task_done("task.md"):
    print("Task completed!")
wait_for_task_done("task.md", timeout=300)  # Wait up to 5 minutes
```

**Parameters:**
- `task_file`: Path to the task file
- `timeout`: Maximum seconds to wait (for wait_for_task_done)

**Returns:** Boolean indicating if task is marked done

---

## Process Inbox File
**Description:** Process a file from the Inbox folder and create appropriate vault entries.

**Usage:**
```python
from agent_reader_writer import process_inbox_file
process_inbox_file("test_note3.md")
```

**Parameters:**
- `filename`: Name of file in Inbox folder

**Returns:** Dictionary with processing results

---

## Monitor Inbox (Watcher)
**Description:** Start the file system watcher that monitors Inbox for new files and triggers agent processing.

**Usage:**
```bash
python watcher.py
```

**Behavior:**
- Watches `/Inbox` folder for new `.md` files
- Automatically processes files using `process_inbox_file()`
- Logs all actions to `watcher.log`
- Runs until Ctrl+C is pressed

---

## Quick Start - Full Workflow

```python
from agent_reader_writer import (
    read_vault_file,
    write_vault_file,
    parse_dashboard,
    process_inbox_file,
    move_to_done,
    wait_for_task_done
)

# 1. Read existing content
dashboard = read_vault_file("Dashboard.md")

# 2. Create a new task
write_vault_file("Needs_Action/new_task.md", "# New Task\nDo something important")

# 3. Process any inbox files
result = process_inbox_file("incoming_note.md")

# 4. Move completed task to Done
move_to_done("completed_task.md", "Finished ahead of schedule!")

# 5. Wait for task to be marked done (Ralph Wiggum hook)
wait_for_task_done("pending_task.md", timeout=600)
```
