import os
import re
def remove_comments_from_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith('
            new_lines.append(line)
    content = '\n'.join(new_lines)
    content = re.sub(r'
    lines = content.split('\n')
    new_lines = [line for line in lines if line.strip()]
    content = '\n'.join(new_lines)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
def process_directory(directory):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                print(f"Processing {filepath}")
                remove_comments_from_file(filepath)
if __name__ == "__main__":
    process_directory('.')