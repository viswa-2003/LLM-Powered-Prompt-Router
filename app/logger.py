import json
import os
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

class RouteLogger:
    """Handles logging of routing decisions to JSON Lines file."""
    
    def __init__(self, log_file: str = "route_log.jsonl"):
        self.log_file = log_file
        # Ensure log directory exists
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    def log_entry(self, 
                  intent: str, 
                  confidence: float, 
                  user_message: str, 
                  final_response: str,
                  metadata: Dict[str, Any] = None):
        """
        Log a single routing decision to the JSON Lines file.
        
        Args:
            intent: Classified intent label
            confidence: Confidence score
            user_message: Original user message
            final_response: Final response sent to user
            metadata: Additional metadata to log
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "intent": intent,
            "confidence": confidence,
            "user_message": user_message,
            "final_response": final_response,
            "metadata": metadata or {}
        }
        
        # Append to log file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def read_logs(self, limit: int = None):
        """Read logs from file for testing/debugging."""
        logs = []
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f):
                    if limit and i >= limit:
                        break
                    try:
                        logs.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue
        return logs