#!/usr/bin/env python3
"""
Quick test script to debug the extraction logic
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.agents.langgraph_agent import tool_extract_and_log_interaction
from app.db.database import SessionLocal

message = "Met Dr. Patel at City Hospital today at 2pm, discussed Cardivex efficacy data with her team, shared 3 product brochures and 10 samples, she was very interested and asked for a follow-up."

db = SessionLocal()
result = tool_extract_and_log_interaction(message, db)
db.close()

import json
print("Extracted fields:")
print(json.dumps(result['extracted_fields'], indent=2, default=str))
