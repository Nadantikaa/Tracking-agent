#!/usr/bin/env python3
import os
os.environ['GEMINI_API_KEY'] = 'AIzaSyC-9kukvAFhRet-xgXj4May0Nmk5DPPsOk'

import google.generativeai as genai

genai.configure(api_key='AIzaSyC-9kukvAFhRet-xgXj4May0Nmk5DPPsOk')

print("Available models:")
models = genai.list_models()
for m in models:
    if 'generateContent' in m.supported_generation_methods:
        print(f"  ✓ {m.name}")
