#!/usr/bin/env python3
"""
Interactive Tracking Agent
Allows you to chat with the project tracking agent in real-time.
"""

import os
from dotenv import load_dotenv
from agent import get_llm_agent

# Load environment variables
load_dotenv()

def main():
    print("=" * 70)
    print("🤖 INTERACTIVE TRACKING AGENT")
    print("=" * 70)
    print("Type your queries about projects. Type 'exit' or 'quit' to stop.")
    print("Examples:")
    print("  - What is the status of Mobile App Redesign?")
    print("  - Analyze risk for proj_003")
    print("  - Generate a report for Data Pipeline Migration")
    print("  - Show me all projects")
    print("=" * 70)

    # Initialize the agent
    try:
        agent = get_llm_agent(debug=False)
        print("✅ Agent initialized successfully!")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        return

    # Interactive loop
    while True:
        try:
            # Get user input
            user_input = input("\n📝 Your query: ").strip()

            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("👋 Goodbye!")
                break

            # Skip empty input
            if not user_input:
                continue

            # Process the query
            response = agent.respond(user_input)

            # Display response
            print(response)

        except KeyboardInterrupt:
            print("\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error processing query: {e}")
            print("Try again or type 'exit' to quit.")

if __name__ == "__main__":
    main()