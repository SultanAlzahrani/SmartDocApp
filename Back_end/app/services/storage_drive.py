# app/services/storage_drive.py

import os
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from app.utils.paths import DRIVE_TOP_FOLDER

LABEL_MAP = {
    "form": "Form",
    "invoice": "Invoice",
    "letter": "Letter",
    "memo": "Memo",
    "report": "Report",
    "resume": "Resume",
    "advertisement": "Advertisement",
    "questionnaire": "Questionnaire",
    "handwritten": "Handwritten",
    "email": "Email",
    "scientific report": "Scientific Report",
    "presentation": "Presentation",
    "specification": "Specification"
}

def authenticate_drive():
    gauth = GoogleAuth()
    gauth.LoadClientConfigFile("storage/client_secret_489495534943-7bvgrg99bersrirv8q8id55tukqfmbm9.apps.googleusercontent.com.json")
    creds_path = "storage/mycreds.txt"

    try:
        if os.path.exists(creds_path):
            gauth.LoadCredentialsFile(creds_path)
            if gauth.credentials is None:
                gauth.LocalWebserverAuth()
            elif gauth.access_token_expired:
                gauth.Refresh()
            else:
                gauth.Authorize()
        else:
            gauth.LocalWebserverAuth()

        gauth.SaveCredentialsFile(creds_path)

    except (KeyError, ValueError):
        print("⚠️ Warning: Corrupted credentials. Performing full re-authentication.")
        gauth.LocalWebserverAuth()
        gauth.SaveCredentialsFile(creds_path)

    return GoogleDrive(gauth)

def get_or_create_folder(drive, name, parent_id=None):
    query = f"title='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    folders = drive.ListFile({'q': query}).GetList()
    if folders:
        return folders[0]['id']

    metadata = {'title': name, 'mimeType': 'application/vnd.google-apps.folder'}
    if parent_id:
        metadata['parents'] = [{'id': parent_id}]
    folder = drive.CreateFile(metadata)
    folder.Upload()
    return folder['id']

def store_on_drive(file_path, label):
    drive = authenticate_drive()
    top_folder_id = get_or_create_folder(drive, DRIVE_TOP_FOLDER)
    normalized = label.strip().lower()
    folder_name = LABEL_MAP.get(normalized, "Others")
    folder_id = get_or_create_folder(drive, folder_name, parent_id=top_folder_id)

    file_drive = drive.CreateFile({
        'title': os.path.basename(file_path),
        'parents': [{'id': folder_id}]
    })
    file_drive.SetContentFile(file_path)
    file_drive.Upload()

def get_all_drive_files(drive):
    """Return a flat list of all filenames stored in DRIVE_TOP_FOLDER."""
    from app.utils.paths import DRIVE_TOP_FOLDER

    top_folder = None
    folders = drive.ListFile({
        'q': f"title='{DRIVE_TOP_FOLDER}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    }).GetList()

    if folders:
        top_folder = folders[0]['id']
    else:
        return []

    # Get all subfolders (labels)
    subfolders = drive.ListFile({
        'q': f"'{top_folder}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    }).GetList()

    filenames = []
    for folder in subfolders:
        files = drive.ListFile({
            'q': f"'{folder['id']}' in parents and trashed=false"
        }).GetList()
        for f in files:
            filenames.append(f['title'])

    return filenames
