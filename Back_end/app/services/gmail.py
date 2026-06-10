import os
import base64
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

from app.utils.paths import TEMP_DIR
from app.services.metadata import log_file_metadata
from app.core.database import SessionLocal
from app.models.file import FileMeta


def authenticate_gmail(access_token: str):
    """
    Create Gmail API service using a provided OAuth access token.
    """
    creds = Credentials(token=access_token)
    return build('gmail', 'v1', credentials=creds)


def scan_attachments(from_date: datetime, to_date: datetime, access_token: str, user):
    os.makedirs(TEMP_DIR, exist_ok=True)

    service = authenticate_gmail(access_token)
    db = SessionLocal()

    query = f'has:attachment filename:pdf after:{from_date.strftime("%Y/%m/%d")} before:{to_date.strftime("%Y/%m/%d")}'
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])

    new_files = []

    for msg in messages:
        msg_id = msg['id']

        # Skip if already scanned for this user
        existing = db.query(FileMeta).filter_by(gmail_message_id=msg_id, user_id=user.id).first()
        if existing:
            continue

        msg_detail = service.users().messages().get(userId='me', id=msg_id).execute()
        parts = msg_detail.get('payload', {}).get('parts', [])

        for part in parts:
            if part.get('filename') and part['filename'].lower().endswith('.pdf'):
                attachment_id = part['body'].get('attachmentId')
                if not attachment_id:
                    continue

                attachment = service.users().messages().attachments().get(
                    userId='me', messageId=msg_id, id=attachment_id).execute()
                data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))

                filename = f"{msg_id}_{part['filename']}"
                file_path = os.path.join(TEMP_DIR, filename)
                with open(file_path, 'wb') as f:
                    f.write(data)

                new_files.append(filename)


    db.close()
    return new_files
