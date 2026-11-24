import json

path = "notebooks/AI_Game_Demo.ipynb.ipynb"

with open(path, "r", encoding="utf-8") as file:
    notebook = json.load(file)

for i, cell in enumerate(notebook["cells"], start=1):
    if cell["cell_type"] == "code":
        print(f"\n--- CELL {i} ---")
        print("".join(cell["source"]))
