from pathlib import Path

lab_folder = Path(__file__).resolve().parent

print("__file__:", __file__)
print("Resolved file:", Path(__file__).resolve())
print("Lab folder:", lab_folder)