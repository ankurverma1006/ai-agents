import os

BASE_PATH = "../node-app"

def read_file(file_path):
    with open(os.path.join(BASE_PATH, file_path), "r", encoding="utf-8") as f:
        return f.read()

def write_file(file_path, content):
    with open(os.path.join(BASE_PATH, file_path), "w", encoding="utf-8") as f:
        f.write(content)