import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict
from fastapi import WebSocket

logger = logging.getLogger(__name__)

class WebSocketBroadcaster:
    """
    Singleton broadcaster that manages WebSocket connections for threads.
    Agent nodes use this to send real-time updates to the frontend.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(WebSocketBroadcaster, cls).__new__(cls)
            cls._instance._connections = {}
        return cls._instance
    
    def register(self, thread_id: str, websocket: WebSocket):
        """Register a new websocket connection for a thread_id."""
        self._connections[thread_id] = websocket
        logger.info(f"WebSocket registered for thread: {thread_id}")
        
    def unregister(self, thread_id: str):
        """Unregister a websocket connection."""
        if thread_id in self._connections:
            del self._connections[thread_id]
            logger.info(f"WebSocket unregistered for thread: {thread_id}")
            
    async def send_event(self, thread_id: str, event: dict):
        """Serialize event to JSON and send to registered WebSocket."""
        # Ensure timestamp is present if not provided
        if "timestamp" not in event:
            event["timestamp"] = datetime.now(timezone.utc).isoformat()
            
        websocket = self._connections.get(thread_id)
        if websocket:
            try:
                await websocket.send_json(event)
            except Exception as e:
                logger.error(f"Failed to send event to thread {thread_id}: {e}")
                self.unregister(thread_id)
        else:
            # Stub logic: if no websocket is registered, just log the event in debug
            logger.debug(f"Event for thread {thread_id} ignored (no listener): {event.get('type')}")

# Shared instance
broadcaster = WebSocketBroadcaster()
