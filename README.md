# AI Employee Vault - Bronze Tier

Automated file processing system that monitors your Inbox and organizes tasks using AI Agent skills.

---

## 🎯 Purpose

The Bronze Tier creates an **automated task management workflow** for your Obsidian vault:

1. **Capture** - Drop any note/file into the Inbox folder
2. **Process** - Watcher automatically detects and processes new files
3. **Organize** - Files are categorized and moved to appropriate folders
4. **Track** - Dashboard shows all tasks and their status
5. **Complete** - Move finished tasks to Done folder

---

## 📁 Folder Structure

```
phase1_bronze/
├── Inbox/              # Drop new files here (auto-processed)
├── Needs_Action/       # Pending tasks that need attention
├── Done/               # Completed tasks archive
├── Dashboard.md        # Central task overview
├── Company_Handbook.md # Reference documentation
├── watcher.py          # File system monitor
├── agent_reader_writer.py  # AI Agent skills
└── SKILL.md            # Skills documentation
```

---

## 🚀 Quick Start

### 1. Setup Virtual Environment

```powershell
cd C:\Users\user\Desktop\AI_Employee_Vault-2\phase1_bronze
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Start the Watcher

```powershell
python watcher.py
```

**Keep this terminal running!** The watcher monitors the Inbox folder.

### 3. Add Files to Inbox

**Option A: Using Python**
```powershell
python -c "from pathlib import Path; Path('Inbox/my_task.md').write_text('# My Task\n- [ ] Do something', encoding='utf-8')"
```

**Option B: Using PowerShell**
```powershell
@"
# My Task
Description here

## Actions
- [ ] Complete this
"@ | Out-File -Encoding utf8 Inbox\my_task.md
```

**Option C: Manual**
- Create a `.md` file in the `Inbox/` folder
- Watcher will detect it within 1-2 seconds

### 4. Verify Processing

```powershell
# Check Inbox (should be empty after processing)
dir Inbox

# Check Needs_Action (processed files appear here)
dir Needs_Action

# Check Dashboard
type Dashboard.md
```

### 5. Complete a Task

```powershell
python -c "from agent_reader_writer import move_to_done; move_to_done('my_task.md', 'Completed!')"
```

### 6. Stop Watcher

Press **Ctrl+C** in the watcher terminal.

---

## 🔄 Complete Workflow

```
┌─────────────┐
│  Add File   │
│   to Inbox  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ Watcher Detects │
│   New File      │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Agent Processes │
│  (reads content)│
└──────┬──────────┘
       │
       ▼
   ┌───┴───┐
   │ Has   │
   │ Action│
   │ Items?│
   └───┬───┘
       │
   ┌───┴───┐       ┌─────────────┐
   │  YES  │       │     NO      │
   └───┬───┘       └──────┬──────┘
       │                  │
       ▼                  ▼
┌──────────────┐   ┌──────────────┐
│ Move to      │   │ Archive to   │
│ Needs_Action │   │    Done      │
└──────────────┘   └──────────────┘
       │
       ▼
┌──────────────┐
│ Mark Complete│
│ (move to Done)│
└──────────────┘
```

---

## 🛠️ Agent Skills

All AI functions are available in `agent_reader_writer.py`:

| Skill | Function | Description |
|-------|----------|-------------|
| **Read Vault** | `read_vault_file(path)` | Read any markdown file |
| **Write Vault** | `write_vault_file(path, content)` | Create/update files |
| **Parse Dashboard** | `parse_dashboard()` | Get all sections |
| **Process Inbox** | `process_inbox_file(filename)` | Auto-categorize files |
| **Move to Done** | `move_to_done(name, note)` | Complete a task |
| **Check Status** | `is_task_done(filename)` | Check if done |
| **Wait for Done** | `wait_for_task_done(file, timeout)` | Ralph Wiggum hook |

### Example Usage

```python
from agent_reader_writer import *

# Read dashboard
dashboard = read_vault_file("Dashboard.md")

# Create a task
write_vault_file("Needs_Action/urgent.md", "# Urgent\n- [ ] Do now")

# Process inbox file
result = process_inbox_file("incoming.md")

# Complete a task
move_to_done("urgent.md", "Finished early!")

# Wait for task completion (Ralph Wiggum hook)
wait_for_task_done("pending.md", timeout=300)
```

---

## 📋 Testing

### Full End-to-End Test

```powershell
# Terminal 1 - Start Watcher
cd C:\Users\user\Desktop\AI_Employee_Vault-2\phase1_bronze
.\venv\Scripts\Activate.ps1
python watcher.py

# Terminal 2 - Create and Verify
cd C:\Users\user\Desktop\AI_Employee_Vault-2\phase1_bronze
.\venv\Scripts\Activate.ps1

# Create test file
python -c "from pathlib import Path; Path('Inbox/test.md').write_text('# Test\n- [ ] Verify', encoding='utf-8')"

# Check results (after 2 seconds)
dir Inbox
dir Needs_Action
type watcher.log

# Complete the task
python -c "from agent_reader_writer import move_to_done; move_to_done('test.md', 'Done!')"

# Verify moved to Done
dir Needs_Action
dir Done
```

### Expected Results

| Check | Expected |
|-------|----------|
| `Inbox/` | Empty (files auto-processed) |
| `Needs_Action/` | Contains `test.md` |
| `Done/` | Contains completed tasks |
| `watcher.log` | Shows processing steps |

---

## 🔧 Troubleshooting

### Issue: File stays in Inbox

**Check watcher is running:**
```powershell
# Watcher terminal should show:
# "🚀 AI Employee Vault - File Watcher Started"
# "📁 Monitoring: ...\Inbox"
```

**Check watcher.log:**
```powershell
type watcher.log
```

### Issue: Unicode/Emoji errors

The code has UTF-8 fallback built-in. If console shows `?` instead of emojis, check logs:
```powershell
type watcher.log
```

### Issue: Virtual environment not found

Recreate it:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Ralph Wiggum Debug Pattern

If something isn't working, iterate with:
```
"I'm not done until I'm done! Check the error and fix it."
```

Then re-run tests until it works.

---

## 📝 Dashboard Format

```markdown
# Dashboard

## Inbox
- Items waiting to be processed

## Needs Action
- [[task1]] - Task description
- [[task2]] - Another task

## Done
- [[completed]] - Finished task
```

---

## 🎓 Next Steps (Silver Tier)

After mastering Bronze:
- Add AI reasoning (Claude integration)
- Auto-prioritize tasks
- Add due dates and reminders
- Connect to external APIs

---

## 📄 Files Reference

| File | Purpose |
|------|---------|
| `watcher.py` | Monitors Inbox folder |
| `agent_reader_writer.py` | All vault operations |
| `SKILL.md` | Agent skills documentation |
| `Dashboard.md` | Task overview |
| `Company_Handbook.md` | Guidelines |
| `requirements.txt` | Python dependencies |
| `watcher.log` | Processing logs |

---

**Bronze Tier Complete! 🎉**

Your vault now automatically processes incoming files and organizes tasks.
