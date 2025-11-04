"""
Tests for Routing Analytics

Unit tests for RoutingAnalytics logging and statistics.
"""

import json
import pytest
import tempfile
from datetime import datetime, timedelta, UTC
from pathlib import Path

from src.logging.analytics import RoutingAnalytics, create_routing_analytics


class TestAnalyticsInitialization:
    """Test RoutingAnalytics initialization."""
    
    def test_analytics_creates_directory(self):
        """Test that RoutingAnalytics creates log directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "logs"
            analytics = RoutingAnalytics(log_dir=str(log_path))
            
            assert log_path.exists()
            assert log_path.is_dir()
    
    def test_create_routing_analytics_factory(self):
        """Test factory function creates RoutingAnalytics."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = create_routing_analytics(log_dir=tmpdir)
            
            assert isinstance(analytics, RoutingAnalytics)
            assert analytics.log_dir == Path(tmpdir)


class TestRoutingEventLogging:
    """Test logging routing events."""
    
    def test_log_routing_event(self):
        """Test logging a routing event."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            analytics.log_routing_event(
                session_id="test-session",
                user_query="What are your pricing plans?",
                selected_agent="billing",
                confidence=0.95,
                routing_rationale="Query relates to pricing",
                response_time_ms=1250.5,
            )
            
            # Verify log file exists
            log_file = Path(tmpdir) / "routing.jsonl"
            assert log_file.exists()
    
    def test_log_entry_structure(self):
        """Test that log entries have correct structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            analytics.log_routing_event(
                session_id="test-session",
                user_query="Test query",
                selected_agent="technical",
                confidence=0.88,
                routing_rationale="Test rationale",
                response_time_ms=1000.0,
                metadata={"test": "data"},
            )
            
            # Read log file
            log_file = Path(tmpdir) / "routing.jsonl"
            with open(log_file, "r") as f:
                line = f.readline()
                entry = json.loads(line)
            
            # Verify structure
            assert "timestamp" in entry
            assert entry["session_id"] == "test-session"
            assert entry["user_query"] == "Test query"
            assert entry["selected_agent"] == "technical"
            assert entry["confidence"] == 0.88
            assert entry["routing_rationale"] == "Test rationale"
            assert entry["response_time_ms"] == 1000.0
            assert "metadata" in entry
            assert entry["metadata"]["test"] == "data"
    
    def test_log_multiple_events(self):
        """Test logging multiple events."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log multiple events
            for i in range(5):
                analytics.log_routing_event(
                    session_id=f"session-{i}",
                    user_query=f"Query {i}",
                    selected_agent="billing" if i % 2 == 0 else "technical",
                    confidence=0.9 + (i * 0.01),
                    routing_rationale=f"Rationale {i}",
                )
            
            # Read log file
            log_file = Path(tmpdir) / "routing.jsonl"
            with open(log_file, "r") as f:
                lines = f.readlines()
            
            assert len(lines) == 5


class TestLogReading:
    """Test reading log entries."""
    
    def test_read_log_entries(self):
        """Test reading all log entries."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log some events
            for i in range(3):
                analytics.log_routing_event(
                    session_id=f"session-{i}",
                    user_query=f"Query {i}",
                    selected_agent="policy",
                    confidence=0.9,
                    routing_rationale="Test",
                )
            
            # Read entries
            entries = analytics._read_log_entries()
            
            assert len(entries) == 3
            assert all("session_id" in entry for entry in entries)
    
    def test_read_log_entries_with_date_filter(self):
        """Test reading log entries with date filtering."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log events
            analytics.log_routing_event(
                session_id="test",
                user_query="Test",
                selected_agent="billing",
                confidence=0.9,
                routing_rationale="Test",
            )
            
            # Read with future date filter (should return no results)
            future_date = datetime.now(UTC) + timedelta(days=1)
            entries = analytics._read_log_entries(start_date=future_date)
            
            assert len(entries) == 0


class TestRoutingStatistics:
    """Test routing statistics calculation."""
    
    def test_get_routing_statistics_empty(self):
        """Test getting statistics when no events logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            stats = analytics.get_routing_statistics()
            
            assert stats["total_queries"] == 0
            assert stats["queries_by_agent"] == {}
            assert stats["average_confidence"] == {}
            assert stats["average_response_time_ms"] == 0.0
    
    def test_get_routing_statistics_with_data(self):
        """Test calculating statistics from logged events."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log events for different agents
            analytics.log_routing_event(
                session_id="s1",
                user_query="Q1",
                selected_agent="billing",
                confidence=0.90,
                routing_rationale="R1",
                response_time_ms=1000.0,
            )
            analytics.log_routing_event(
                session_id="s2",
                user_query="Q2",
                selected_agent="billing",
                confidence=0.95,
                routing_rationale="R2",
                response_time_ms=1200.0,
            )
            analytics.log_routing_event(
                session_id="s3",
                user_query="Q3",
                selected_agent="technical",
                confidence=0.88,
                routing_rationale="R3",
                response_time_ms=1500.0,
            )
            
            # Get statistics
            stats = analytics.get_routing_statistics()
            
            assert stats["total_queries"] == 3
            assert stats["queries_by_agent"]["billing"] == 2
            assert stats["queries_by_agent"]["technical"] == 1
            assert stats["average_confidence"]["billing"] == 0.925  # (0.90 + 0.95) / 2
            assert stats["average_confidence"]["technical"] == 0.88
            assert stats["average_response_time_ms"] == 1233.33  # (1000 + 1200 + 1500) / 3
    
    def test_get_routing_statistics_rounds_response_time(self):
        """Test that response time is rounded to 2 decimal places."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            analytics.log_routing_event(
                session_id="s1",
                user_query="Q1",
                selected_agent="billing",
                confidence=0.90,
                routing_rationale="R1",
                response_time_ms=1234.56789,
            )
            
            stats = analytics.get_routing_statistics()
            
            assert stats["average_response_time_ms"] == 1234.57


class TestRecentEvents:
    """Test retrieving recent events."""
    
    def test_get_recent_events(self):
        """Test getting recent events."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log 10 events
            for i in range(10):
                analytics.log_routing_event(
                    session_id=f"s{i}",
                    user_query=f"Q{i}",
                    selected_agent="billing",
                    confidence=0.9,
                    routing_rationale="Test",
                )
            
            # Get recent events (default limit 100)
            events = analytics.get_recent_events()
            
            assert len(events) == 10
    
    def test_get_recent_events_with_limit(self):
        """Test getting recent events with limit."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics = RoutingAnalytics(log_dir=tmpdir)
            
            # Log 10 events
            for i in range(10):
                analytics.log_routing_event(
                    session_id=f"s{i}",
                    user_query=f"Q{i}",
                    selected_agent="billing",
                    confidence=0.9,
                    routing_rationale="Test",
                )
            
            # Get only 3 most recent
            events = analytics.get_recent_events(limit=3)
            
            assert len(events) == 3
            # Should be the last 3 events
            assert events[0]["session_id"] == "s7"
            assert events[1]["session_id"] == "s8"
            assert events[2]["session_id"] == "s9"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

