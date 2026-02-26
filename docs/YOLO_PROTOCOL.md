# YOLO Protocol

Every implementation task must follow:

1. Write code.
2. Testing-Agent verifies via `python3 scripts/run_yolo_verification.py`.
3. If verification fails, Testing-Agent emits a Reflection Log before retry.
4. Retry code and tests until green.
5. Commit changes to codebase.
