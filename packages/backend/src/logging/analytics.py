"""
Routing Analytics Module

Structured logging and analytics for agent routing decisions.
"""

import json
import logging
from datetime import datetime, UTC, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from logging.handlers import TimedRotatingFileHandler

logger = logging.getLogger(__name__)


class RoutingAnalytics:
    """
    Manages routing event logging and analytics.
    
    Logs routing decisions to JSON Lines format with automatic rotation.
    Provides analytics aggregation for routing statistics.
    """
    
    def __init__(self, log_dir: str = "./logs"):
        """
        Initialize routing analytics.
        
        Args:
            log_dir: Directory path for log files
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.log_file = self.log_dir / "routing.jsonl"
        
        # Set up JSON Lines logger with rotation
        self.routing_logger = self._setup_logger()
        
        logger.info(f"Routing analytics initialized at: {self.log_dir}")
    
    def _setup_logger(self) -> logging.Logger:
        """
        Set up rotating file handler for JSON Lines logging.
        
        Returns:
            Configured logger instance
        """
        # Create dedicated logger for routing events
        routing_logger = logging.getLogger("routing_analytics")
        routing_logger.setLevel(logging.INFO)
        routing_logger.propagate = False  # Don't propagate to root logger
        
        # Remove existing handlers to avoid duplicates
        routing_logger.handlers = []
        
        # Create rotating file handler (daily rotation, 30-day retention)
        handler = TimedRotatingFileHandler(
            filename=str(self.log_file),
            when="midnight",
            interval=1,
            backupCount=30,  # Keep 30 days of logs
            encoding="utf-8",
        )
        
        # Use a simple formatter (we'll format JSON ourselves)
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)
        
        routing_logger.addHandler(handler)
        
        return routing_logger
    
    def log_routing_event(
        self,
        session_id: str,
        user_query: str,
        selected_agent: str,
        confidence: float,
        routing_rationale: str,
        response_time_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log a routing decision event.
        
        Args:
            session_id: Session identifier
            user_query: User's question
            selected_agent: Selected agent (billing, technical, policy)
            confidence: Routing confidence score (0.0-1.0)
            routing_rationale: Explanation for routing decision
            response_time_ms: Total response time in milliseconds
            metadata: Additional metadata
        """
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "session_id": session_id,
            "user_query": user_query,
            "selected_agent": selected_agent,
            "confidence": confidence,
            "routing_rationale": routing_rationale,
            "response_time_ms": response_time_ms,
        }
        
        if metadata:
            event["metadata"] = metadata
        
        # Log as JSON Lines (one JSON object per line)
        self.routing_logger.info(json.dumps(event))
        
        logger.debug(f"Logged routing event for session {session_id}")
    
    def _read_log_entries(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Read log entries from the routing log file.
        
        Args:
            start_date: Filter entries after this date
            end_date: Filter entries before this date
            
        Returns:
            List of log entry dictionaries
        """
        entries = []
        
        if not self.log_file.exists():
            return entries
        
        try:
            with open(self.log_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        entry = json.loads(line)
                        
                        # Apply date filtering if specified
                        if start_date or end_date:
                            entry_time = datetime.fromisoformat(entry["timestamp"])
                            
                            if start_date and entry_time < start_date:
                                continue
                            if end_date and entry_time > end_date:
                                continue
                        
                        entries.append(entry)
                        
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid JSON in log file: {line}")
                        continue
                        
        except IOError as e:
            logger.error(f"Error reading log file: {e}", exc_info=True)
        
        return entries
    
    def get_routing_statistics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Calculate routing statistics from logged events.
        
        Args:
            start_date: Include entries after this date
            end_date: Include entries before this date
            
        Returns:
            Dictionary with routing statistics
        """
        entries = self._read_log_entries(start_date, end_date)
        
        if not entries:
            return {
                "total_queries": 0,
                "queries_by_agent": {},
                "average_confidence": {},
                "average_response_time_ms": 0.0,
                "date_range": {
                    "start": start_date.isoformat() if start_date else None,
                    "end": end_date.isoformat() if end_date else None,
                },
            }
        
        # Initialize counters
        total_queries = len(entries)
        queries_by_agent: Dict[str, int] = {}
        confidence_by_agent: Dict[str, List[float]] = {}
        response_times: List[float] = []
        
        # Aggregate statistics
        for entry in entries:
            agent = entry.get("selected_agent", "unknown")
            confidence = entry.get("confidence", 0.0)
            response_time = entry.get("response_time_ms")
            
            # Count queries per agent
            queries_by_agent[agent] = queries_by_agent.get(agent, 0) + 1
            
            # Collect confidence scores per agent
            if agent not in confidence_by_agent:
                confidence_by_agent[agent] = []
            confidence_by_agent[agent].append(confidence)
            
            # Collect response times
            if response_time is not None:
                response_times.append(response_time)
        
        # Calculate averages
        average_confidence = {
            agent: sum(scores) / len(scores)
            for agent, scores in confidence_by_agent.items()
        }
        
        average_response_time_ms = (
            sum(response_times) / len(response_times)
            if response_times
            else 0.0
        )
        
        return {
            "total_queries": total_queries,
            "queries_by_agent": queries_by_agent,
            "average_confidence": average_confidence,
            "average_response_time_ms": round(average_response_time_ms, 2),
            "date_range": {
                "start": start_date.isoformat() if start_date else None,
                "end": end_date.isoformat() if end_date else None,
            },
        }
    
    def get_recent_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get most recent routing events.
        
        Args:
            limit: Maximum number of events to return
            
        Returns:
            List of recent log entries
        """
        entries = self._read_log_entries()
        
        # Return most recent entries
        return entries[-limit:] if entries else []


def create_routing_analytics(log_dir: str = "./logs") -> RoutingAnalytics:
    """
    Factory function to create a RoutingAnalytics instance.
    
    Args:
        log_dir: Directory path for log files
        
    Returns:
        Configured RoutingAnalytics instance
    """
    return RoutingAnalytics(log_dir=log_dir)

