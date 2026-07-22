import os
import shutil
from pathlib import Path

# =====================================================
# Folder to organize
# Change this to the folder you want to organize
# =====================================================
SOURCE_FOLDER = r"C:\Users\lenovo\Downloads"

# =====================================================
# File Categories
# =====================================================

FILE_TYPES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp",
        ".tiff", ".svg", ".webp", ".ico"
    ],

    "Documents": [
        ".pdf", ".doc", ".docx", ".txt", ".rtf",
        ".xls", ".xlsx", ".ppt", ".pptx",
        ".csv", ".odt"
    ],

    "Videos": [
        ".mp4", ".avi", ".mkv", ".mov",
        ".wmv", ".flv", ".mpeg", ".webm"
    ],

    "Music": [
        ".mp3", ".wav", ".aac", ".ogg",
        ".flac", ".m4a"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar",
        ".gz", ".iso"
    ],

    "Code": [
        ".py", ".java", ".cpp", ".c",
        ".cs", ".js", ".ts", ".php",
        ".html", ".css", ".json",
        ".xml", ".sql", ".ipynb",
        ".sh", ".bat"
    ],

    "Executables": [
        ".exe", ".msi", ".apk", ".deb",
        ".rpm"
    ]
}

OTHER_FOLDER = "Others"

# =====================================================
# Create destination folders
# =====================================================

for folder in FILE_TYPES.keys():
    Path(os.path.join(SOURCE_FOLDER, folder)).mkdir(exist_ok=True)

Path(os.path.join(SOURCE_FOLDER, OTHER_FOLDER)).mkdir(exist_ok=True)

# =====================================================
# Organize files
# =====================================================

moved = 0

for item in os.listdir(SOURCE_FOLDER):

    item_path = os.path.join(SOURCE_FOLDER, item)

    if os.path.isdir(item_path):
        continue

    extension = Path(item).suffix.lower()

    destination_folder = OTHER_FOLDER

    for folder, extensions in FILE_TYPES.items():
        if extension in extensions:
            destination_folder = folder
            break

    destination = os.path.join(SOURCE_FOLDER, destination_folder)

    new_path = os.path.join(destination, item)

    # Handle duplicate filenames
    if os.path.exists(new_path):

        filename = Path(item).stem
        ext = Path(item).suffix

        counter = 1

        while True:
            new_name = f"{filename}_{counter}{ext}"
            new_path = os.path.join(destination, new_name)

            if not os.path.exists(new_path):
                break

            counter += 1

    shutil.move(item_path, new_path)
    moved += 1
    print(f"Moved: {item}")

print("\n--------------------------------")
print(f"Finished! {moved} files organized.")
print("--------------------------------")