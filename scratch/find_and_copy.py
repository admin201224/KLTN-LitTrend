import os
import shutil

files = os.listdir('.')
target = None
for f in files:
    if f.endswith('.docx') and 'multi-agent' in f:
        target = f
        break

if target:
    print(f"Found: {target}")
    shutil.copy(target, 'thesis_report.docx')
    print("Copied to thesis_report.docx")
else:
    print("File not found")
