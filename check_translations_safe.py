import re

file_path = r'c:\Users\aaa\Desktop\hel py\data\src\dashboard\app.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Extract TRANSLATIONS dictionary using a simple parser
# This is a bit hacky but safer than importing streamlit
start_match = re.search(r'TRANSLATIONS = \{', content)
if not start_match:
    print("Could not find TRANSLATIONS")
    exit(1)

# Find the end of the dictionary by matching braces
start_index = start_match.start()
brace_count = 0
end_index = -1
for i in range(start_index + len('TRANSLATIONS = '), len(content)):
    if content[i] == '{':
        brace_count += 1
    elif content[i] == '}':
        brace_count -= 1
        if brace_count == -1: # The closing brace of TRANSLATIONS = { ... }
            end_index = i + 1
            break

if end_index == -1:
    print("Could not find end of TRANSLATIONS")
    exit(1)

trans_str = content[start_index:end_index]
# Use eval with a safe context or just extract keys using regex
# Let's extract languages first
langs = re.findall(r"['\"](\w+[\w\s\(\)]*)['\"]\s*:\s*\{", trans_str)
print(f"Languages found: {langs}")

# Extract keys for each language
lang_blocks = re.split(r"['\"](\w+[\w\s\(\)]*)['\"]\s*:\s*\{", trans_str)[1:]
translations = {}
for i in range(0, len(lang_blocks), 2):
    lang = lang_blocks[i]
    block = lang_blocks[i+1]
    # Extract keys in this block
    keys = re.findall(r"['\"](\w+)['\"]\s*:", block)
    translations[lang] = set(keys)

if 'English' in translations:
    en_keys = translations['English']
    for lang in translations:
        if lang == 'English': continue
        lang_keys = translations[lang]
        missing = en_keys - lang_keys
        extra = lang_keys - en_keys
        print(f"--- {lang} ---")
        if missing:
            print(f"  Missing keys: {sorted(list(missing))}")
        else:
            print("  No missing keys")
        if extra:
            print(f"  Extra keys: {sorted(list(extra))}")
else:
    print("English keys not found")
