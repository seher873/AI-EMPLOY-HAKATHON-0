#!/usr/bin/env python3
"""
Agent Reader/Writer for AI Employee Vault - Bronze Tier
Provides skills for reading from and writing to the Obsidian vault.
Includes Ralph Wiggum hook for looping until tasks are marked done.
"""

import os
import time
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any

try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False
    print("Warning: markdown library not installed. Run: pip install markdown")

# Configuration
VAULT_ROOT = Path(__file__).parent.resolve()
INBOX_FOLDER = VAULT_ROOT / "Inbox"
NEEDS_ACTION_FOLDER = VAULT_ROOT / "Needs_Action"
DONE_FOLDER = VAULT_ROOT / "Done"
DASHBOARD_FILE = VAULT_ROOT / "Dashboard.md"

# Ensure folders exist
for folder in [INBOX_FOLDER, NEEDS_ACTION_FOLDER, DONE_FOLDER]:
    folder.mkdir(parents=True, exist_ok=True)


# =============================================================================
# SKILL: Read Vault
# =============================================================================

def read_vault_file(file_path: str) -> Optional[str]:
    """
    Read a Markdown file from the vault.
    
    Args:
        file_path: Relative path from vault root or absolute path
        
    Returns:
        String content of the file, or None if not found
    """
    path = Path(file_path)
    if not path.is_absolute():
        path = VAULT_ROOT / file_path
    
    if not path.exists():
        return None
    
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


# =============================================================================
# SKILL: Write Vault
# =============================================================================

def write_vault_file(file_path: str, content: str) -> bool:
    """
    Write content to a Markdown file in the vault.
    
    Args:
        file_path: Relative path from vault root
        content: Markdown content to write
        
    Returns:
        Boolean success status
    """
    path = VAULT_ROOT / file_path
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error writing file {file_path}: {e}")
        return False


def append_to_section(dashboard_section: str, content: str) -> bool:
    """
    Append content to a section in Dashboard.md.
    
    Args:
        dashboard_section: Section name (e.g., "Inbox", "Needs Action", "Done")
        content: Content to append
        
    Returns:
        Boolean success status
    """
    if not DASHBOARD_FILE.exists():
        return False
    
    current_content = read_vault_file("Dashboard.md")
    if current_content is None:
        return False
    
    # Find the section and append content
    section_pattern = rf'(## {re.escape(dashboard_section)}\n)'
    match = re.search(section_pattern, current_content)
    
    if match:
        # Insert after the section header
        insert_pos = match.end()
        new_content = current_content[:insert_pos] + f"{content}\n" + current_content[insert_pos:]
    else:
        # Section not found, append at end
        new_content = current_content + f"\n## {dashboard_section}\n{content}\n"
    
    return write_vault_file("Dashboard.md", new_content)


# =============================================================================
# SKILL: Parse Dashboard
# =============================================================================

def parse_dashboard() -> Dict[str, List[str]]:
    """
    Parse Dashboard.md and extract sections.
    
    Returns:
        Dictionary with section names as keys and lists of items as values
    """
    sections = {
        "Inbox": [],
        "Needs Action": [],
        "Done": []
    }
    
    if not DASHBOARD_FILE.exists():
        return sections
    
    content = read_vault_file("Dashboard.md")
    if content is None:
        return sections
    
    current_section = None
    
    for line in content.split('\n'):
        # Check for section headers
        match = re.match(r'^## (.+)$', line.strip())
        if match:
            section_name = match.group(1).strip()
            if section_name in sections:
                current_section = section_name
            else:
                current_section = None
        elif current_section and line.strip():
            # Add non-empty lines to current section
            sections[current_section].append(line.strip())
    
    return sections


# =============================================================================
# SKILL: Move to Done
# =============================================================================

def move_to_done(item_name: str, completion_note: str = "") -> bool:
    """
    Move an item from Needs Action to Done folder with timestamp.
    
    Args:
        item_name: Name of the file/item to move
        completion_note: Optional note about completion
        
    Returns:
        Boolean success status
    """
    # Source could be in Needs_Action or root
    source_paths = [
        NEEDS_ACTION_FOLDER / item_name,
        VAULT_ROOT / item_name
    ]
    
    source = None
    for path in source_paths:
        if path.exists():
            source = path
            break
    
    if source is None:
        print(f"Item not found: {item_name}")
        return False
    
    # Destination in Done folder
    dest = DONE_FOLDER / item_name
    
    try:
        # Read current content and add completion info
        content = source.read_text(encoding='utf-8')
        
        # Add completion metadata if not already present
        if "---" not in content:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            completion_content = f"""---
completed: {timestamp}
status: done
---

{content}
"""
            if completion_note:
                completion_content += f"\n## Completion Notes\n{completion_note}\n"
        else:
            completion_content = content
            if completion_note:
                completion_content += f"\n## Completion Notes\n{completion_note}\n"
        
        # Write to Done folder
        dest.write_text(completion_content, encoding='utf-8')
        
        # Remove from source
        source.unlink()
        
        return True
    except Exception as e:
        print(f"Error moving {item_name} to Done: {e}")
        return False


# =============================================================================
# SKILL: Check Task Status (Ralph Wiggum Hook)
# =============================================================================

def is_task_done(task_file: str) -> bool:
    """
    Check if a task is marked as done.
    Ralph Wiggum hook: "I'm not done until I'm done!"
    
    Args:
        task_file: Path to the task file (relative or absolute)
        
    Returns:
        Boolean indicating if task is marked done
    """
    path = Path(task_file)
    if not path.is_absolute():
        # Check in Needs_Action first, then Done
        if (NEEDS_ACTION_FOLDER / task_file).exists():
            path = NEEDS_ACTION_FOLDER / task_file
        elif (DONE_FOLDER / task_file).exists():
            return True  # It's in Done, so it's done!
        else:
            return False
    
    if not path.exists():
        return False
    
    content = path.read_text(encoding='utf-8').lower()
    
    # Check for done indicators
    done_indicators = [
        'status: done',
        'status: completed',
        'completed:',
        '[x]',  # Markdown checkbox
        '## done',
        '## completed'
    ]
    
    return any(indicator in content for indicator in done_indicators)


def wait_for_task_done(task_file: str, timeout: int = 300, poll_interval: float = 2.0) -> bool:
    """
    Ralph Wiggum hook: Loop until task is marked done.
    "I'm gonna keep checking until it's done!"
    
    Args:
        task_file: Path to the task file
        timeout: Maximum seconds to wait
        poll_interval: Seconds between checks

    Returns:
        Boolean indicating if task was completed within timeout
    """
    start_time = time.time()

    safe_print(f"🔄 Ralph Wiggum hook: Waiting for '{task_file}' to be marked done...")

    while time.time() - start_time < timeout:
        if is_task_done(task_file):
            safe_print(f"✅ Task '{task_file}' is done!")
            return True

        time.sleep(poll_interval)
        elapsed = int(time.time() - start_time)
        safe_print(f"⏳ Still waiting... ({elapsed}s elapsed)")

    safe_print(f"⏰ Timeout: '{task_file}' not marked done within {timeout}s")
    return False


# =============================================================================
# SKILL: Process Inbox File
# =============================================================================

def process_inbox_file(filename: str) -> Dict[str, Any]:
    """
    Process a file from the Inbox folder and create appropriate vault entries.
    
    Args:
        filename: Name of file in Inbox folder
        
    Returns:
        Dictionary with processing results
    """
    result = {
        "success": False,
        "filename": filename,
        "action_taken": None,
        "error": None
    }
    
    inbox_path = INBOX_FOLDER / filename
    
    if not inbox_path.exists():
        result["error"] = f"File not found in Inbox: {filename}"
        return result
    
    # Read the file content
    content = inbox_path.read_text(encoding='utf-8')
    
    # Extract title from first line or filename
    title_match = re.match(r'^#\s*(.+)$', content)
    if title_match:
        title = title_match.group(1)
    else:
        title = Path(filename).stem
    
    # Determine action based on content
    needs_action_keywords = ['task', 'todo', 'action', 'review', 'pending']
    is_action_item = any(keyword in content.lower() for keyword in needs_action_keywords)
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    if is_action_item:
        # Create entry in Needs_Action
        action_content = f"""---
created: {timestamp}
source: Inbox/{filename}
status: pending
---

# {title}

{content}

## Actions
- [ ] Review and process
"""
        action_file = f"Needs_Action/{Path(filename).stem}.md"
        if write_vault_file(action_file, action_content):
            result["action_taken"] = f"Created {action_file}"
            result["success"] = True
            
            # Add to Dashboard
            append_to_section("Needs Action", f"- [[{Path(filename).stem}]] - {title}")
            
            # Move original from Inbox to Done
            done_content = f"""---
processed: {timestamp}
original: Inbox/{filename}
---

# {title} (Processed)

Original content archived. See Needs_Action/{Path(filename).stem}.md for action items.
"""
            (DONE_FOLDER / f"processed_{filename}").write_text(done_content, encoding='utf-8')
            inbox_path.unlink()
    else:
        # Just archive in Done
        archive_content = f"""---
archived: {timestamp}
source: Inbox/{filename}
---

# {title}

{content}
"""
        (DONE_FOLDER / filename).write_text(archive_content, encoding='utf-8')
        inbox_path.unlink()
        result["action_taken"] = f"Archived to Done/{filename}"
        result["success"] = True
        
        # Add to Dashboard
        append_to_section("Done", f"- [[{filename}]] - {title}")
    
    return result


# =============================================================================
# Main execution for testing
# =============================================================================

def safe_print(msg):
    """Print with UTF-8 fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        # Replace emojis with ASCII equivalents
        ascii_msg = msg.replace('📖', '[READ]').replace('📋', '[PARSE]').replace('✍️', '[WRITE]')
        ascii_msg = ascii_msg.replace('🔍', '[CHECK]').replace('📥', '[INBOX]').replace('✅', '[OK]').replace('❌', '[FAIL]')
        print(ascii_msg.encode('ascii', errors='replace').decode('ascii'))

if __name__ == "__main__":
    print("=" * 60)
    safe_print("AI Employee Vault - Agent Reader/Writer Test")
    print("=" * 60)

    # Test 1: Read Dashboard
    safe_print("\n📖 Test 1: Reading Dashboard.md")
    dashboard = read_vault_file("Dashboard.md")
    print(f"Dashboard content:\n{dashboard[:200]}..." if dashboard else "Not found")

    # Test 2: Parse Dashboard
    safe_print("\n📋 Test 2: Parsing Dashboard sections")
    sections = parse_dashboard()
    for section, items in sections.items():
        print(f"  {section}: {len(items)} items")

    # Test 3: Write test note
    safe_print("\n✍️ Test 3: Writing test note to Needs_Action")
    test_content = f"""---
created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
status: pending
---

# Test Task

This is a test task created by agent_reader_writer.py

## Actions
- [ ] Verify this works
"""
    success = write_vault_file("Needs_Action/test_task.md", test_content)
    safe_print(f"\nWrite result: {'[OK] Success' if success else '[FAIL] Failed'}")

    # Test 4: Check task status
    safe_print("\n🔍 Test 4: Checking task status")
    is_done = is_task_done("test_task.md")
    print(f"Is test_task.md done? {is_done}")

    # Test 5: Process inbox files
    safe_print("\n📥 Test 5: Processing Inbox files")
    for inbox_file in INBOX_FOLDER.glob("*.md"):
        print(f"Processing: {inbox_file.name}")
        result = process_inbox_file(inbox_file.name)
        print(f"  Result: {result}")

    print("\n" + "=" * 60)
    safe_print("Tests complete!")
    print("=" * 60)
