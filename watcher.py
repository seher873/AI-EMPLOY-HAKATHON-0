#!/usr/bin/env python3
"""
File System Watcher for AI Employee Vault - Bronze Tier
Monitors the Inbox folder for new/modified files and triggers the Agent Reader/Writer.
"""

import time
import logging
import sys
import os
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Import agent reader/writer skills
from agent_reader_writer import process_inbox_file, is_task_done, wait_for_task_done

# Configuration
VAULT_ROOT = Path(__file__).parent.resolve()
INBOX_FOLDER = VAULT_ROOT / "Inbox"
LOG_FILE = VAULT_ROOT / "watcher.log"

# Setup logging with immediate flush
class UnbufferedStreamHandler(logging.StreamHandler):
    def emit(self, record):
        super().emit(record)
        self.flush()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.handlers = []

# File handler with flush
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
file_handler.flush = lambda: None  # Will flush on each write
logger.addHandler(file_handler)

# Console handler
console_handler = UnbufferedStreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(console_handler)


# Set to track processed files (avoid duplicate processing)
processed_files = set()


class InboxEventHandler(FileSystemEventHandler):
    """Handles file system events in the Inbox folder."""

    def __init__(self, log_func):
        super().__init__()
        self.log = log_func

    def process_file(self, filepath: Path):
        """Process a file from the Inbox using agent_reader_writer."""
        filename = filepath.name
        
        # Skip if already processed recently
        if filename in processed_files:
            return
        
        # Skip non-markdown files
        if not filename.endswith('.md'):
            self.log(f"⏭️ Skipping non-markdown file: {filename}")
            return
        
        self.log(f"🤖 Agent processing: {filename}")
        
        try:
            result = process_inbox_file(filename)
            processed_files.add(filename)
            
            if result["success"]:
                self.log(f"✅ Processed: {filename} -> {result['action_taken']}")
            else:
                self.log(f"❌ Failed to process {filename}: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            self.log(f"❌ Error processing {filename}: {e}")

    def on_created(self, event):
        """Triggered when a file or directory is created."""
        if not event.is_directory:
            filepath = Path(event.src_path)
            msg = f"📥 New item in Inbox: {filepath.name}"
            self.log(msg)
            # Trigger agent to process the file
            self.process_file(filepath)

    def on_modified(self, event):
        """Triggered when a file or directory is modified."""
        if not event.is_directory:
            filepath = Path(event.src_path)
            # Only process if not already in processed set (new file being written)
            if filepath.name not in processed_files:
                msg = f"✏️ Modified in Inbox: {filepath.name}"
                self.log(msg)
                self.process_file(filepath)

    def on_deleted(self, event):
        """Triggered when a file or directory is deleted."""
        if not event.is_directory:
            msg = f"🗑️ Deleted from Inbox: {Path(event.src_path).name}"
            self.log(msg)

    def on_moved(self, event):
        """Triggered when a file or directory is moved."""
        if not event.is_directory:
            msg = f"📤 Moved in Inbox: {Path(event.src_path).name} -> {Path(event.dest_path).name}"
            self.log(msg)


def log_message(msg):
    """Log a message to both file and console."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_line = f"{timestamp} - INFO - {msg}"

    # Write to log file with UTF-8 encoding
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_line + '\n')
        f.flush()

    # Print to console with UTF-8 encoding support
    try:
        print(log_line, flush=True)
    except UnicodeEncodeError:
        # Fallback to ASCII-safe output
        safe_msg = log_line.encode('ascii', errors='replace').decode('ascii')
        print(safe_msg, flush=True)


def process_existing_inbox_files(log_func):
    """Process any existing files in the Inbox folder on startup."""
    INBOX_FOLDER.mkdir(parents=True, exist_ok=True)
    
    for filepath in INBOX_FOLDER.glob("*.md"):
        log_func(f"📂 Found existing file: {filepath.name}")
        # Don't add to processed_files here, let the handler process them
        # This allows the watcher to pick them up naturally


def start_watcher():
    """Start the file system watcher."""
    # Ensure Inbox folder exists
    INBOX_FOLDER.mkdir(parents=True, exist_ok=True)

    log_message("=" * 50)
    log_message("🚀 AI Employee Vault - File Watcher Started")
    log_message(f"📁 Monitoring: {INBOX_FOLDER}")
    log_message(f"📄 Log file: {LOG_FILE}")
    log_message("Press Ctrl+C to stop")
    log_message("=" * 50)
    
    # Process any existing files in Inbox
    process_existing_inbox_files(log_message)

    event_handler = InboxEventHandler(log_message)
    observer = Observer()
    observer.schedule(event_handler, str(INBOX_FOLDER), recursive=False)
    observer.start()
    logger.info("Observer started successfully")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log_message("\n⏹️  Stopping watcher...")
        observer.stop()
    observer.join()
    log_message("✅ Watcher stopped successfully")


if __name__ == "__main__":
    start_watcher()
