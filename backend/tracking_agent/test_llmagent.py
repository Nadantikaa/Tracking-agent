#!/usr/bin/env python3
"""Test the TrackingAgent project parsing and routing behaviors"""

import os

os.environ['GEMINI_API_KEY'] = 'TEST'
from agent import TrackingAgent

print('=' * 70)
print('  TRACKING AGENT PARSING TESTS')
print('=' * 70)

agent = TrackingAgent(debug=False)

print('\nTEST 1: _extract_project_id handles names and IDs')
print('-' * 70)
print('Mobile App Redesign ->', agent._extract_project_id('status of Mobile App Redesign'))
print('proj_003 ->', agent._extract_project_id('proj_003'))
print('Security Audit & Compliance ->', agent._extract_project_id('Show me Security Audit & Compliance status'))

print('\nTEST 2: _select_tool fallback heuristics')
print('-' * 70)
print('list all projects ->', agent._select_tool('list all projects'))
print('status of Mobile App Redesign ->', agent._select_tool('status of Mobile App Redesign'))
print('generate report for proj_002 ->', agent._select_tool('Generate report for proj_002'))

print('\nTRACKING AGENT TESTS COMPLETE')
