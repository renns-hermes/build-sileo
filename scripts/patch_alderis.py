import os
import glob

# Find and patch the Alderis ColorPickerInnerViewController.swift
base_paths = [
    os.path.expanduser("~/Library/Developer/Xcode/DerivedData/Sileo-*/SourcePackages/checkouts/Alderis"),
    "build/SourcePackages/checkouts/Alderis"
]

for base in base_paths:
    matches = glob.glob(os.path.join(base, "**/ColorPickerInnerViewController.swift"), recursive=True)
    for alderis_path in matches:
        print(f"Patching {alderis_path}")
        with open(alderis_path, "r") as f:
            content = f.read()
        
        # Fix the 'tab' property override issue by renaming it
        content = content.replace("var tab: ColorPickerTab {", "var colorPickerTab: ColorPickerTab {")
        content = content.replace(".tab", ".colorPickerTab")
        
        with open(alderis_path, "w") as f:
            f.write(content)
        print("Alderis patched successfully")
        break
    else:
        continue
    break
else:
    print("WARNING: Could not find Alderis ColorPickerInnerViewController.swift")