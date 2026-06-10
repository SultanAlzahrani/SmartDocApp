import os
import shutil
import random
import string
from app.utils.paths import CLASSIFIED_DIR

def generate_random_suffix(length=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def get_unique_filename(folder, filename):
    base, ext = os.path.splitext(filename)
    unique_filename = filename
    while os.path.exists(os.path.join(folder, unique_filename)):
        suffix = generate_random_suffix()
        unique_filename = f"{base}_{suffix}{ext}"
    return unique_filename

def store_locally(file_path, label):
    folder = os.path.join(CLASSIFIED_DIR, label)
    os.makedirs(folder, exist_ok=True)
    filename = os.path.basename(file_path)
    unique_filename = get_unique_filename(folder, filename)
    dest_path = os.path.join(folder, unique_filename)
    shutil.copy(file_path, dest_path)
    return unique_filename  # Return the actual stored name
