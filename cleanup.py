import os
import pathlib

# Remove markdown documentation files
files_to_delete = [
    '/workspaces/agentic-quiz/VECTORRAG_IMPLEMENTATION_COMPLETE.md',
    '/workspaces/agentic-quiz/QUICK_REFERENCE.md'
]

for file_path in files_to_delete:
    try:
        if pathlib.Path(file_path).exists():
            os.remove(file_path)
            print(f"✓ Deleted: {file_path}")
    except Exception as e:
        print(f"✗ Error deleting {file_path}: {e}")

print("\nDone!")
