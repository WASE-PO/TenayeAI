import sys
import os

# Add the directory to sys.path
sys.path.append(r'c:\Users\aaa\Desktop\hel py\data\src\dashboard')

try:
    from app import TRANSLATIONS
    en_keys = set(TRANSLATIONS['English'].keys())
    for lang in TRANSLATIONS:
        if lang == 'English': continue
        lang_keys = set(TRANSLATIONS[lang].keys())
        missing = en_keys - lang_keys
        extra = lang_keys - en_keys
        print(f"--- {lang} ---")
        if missing:
            print(f"  Missing keys: {sorted(list(missing))}")
        else:
            print("  No missing keys")
        if extra:
            print(f"  Extra keys: {sorted(list(extra))}")
except Exception as e:
    print(f"Error: {e}")
