"""List the Gemini models your key can use, and show which one the memory picks.

    python scripts/gemini_models.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.llm_reader import GeminiClient  # noqa: E402

if __name__ == "__main__":
    c = GeminiClient()
    print("Models your key can use for text:")
    for name in c.list_models():
        print("  ", name)
    print("\nThe memory will use:", c.model)
    print("(To choose another, run:  setx GEMINI_MODEL \"model-name\"  and reopen the terminal.)")
