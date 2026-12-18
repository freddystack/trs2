"""Upload image and video files to Firebase Storage using Firebase Auth REST."""

from __future__ import annotations

import mimetypes
import os
from pathlib import Path
from typing import BinaryIO
from urllib.parse import quote, urlparse
from uuid import uuid4

import requests
from dotenv import load_dotenv

load_dotenv()

_STORAGE_URL = "https://firebasestorage.googleapis.com/v0/b"
_AUTH_URL = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword"


def _firebase_config() -> tuple[str, str, str, str, str]:
    storage_path = os.getenv("FIREBASE_STORAGE_PATH", "").strip()
    email = os.getenv("FIREBASE_EMAIL", "").strip()
    password = os.getenv("FIREBASE_PASSWORD", "")
    api_key = os.getenv("FIREBASE_API_KEY", "").strip()

    missing = [
        name
        for name, value in (
            ("FIREBASE_STORAGE_PATH", storage_path),
            ("FIREBASE_EMAIL", email),
            ("FIREBASE_PASSWORD", password),
            ("FIREBASE_API_KEY", api_key),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing Firebase environment variables: {', '.join(missing)}")

    parsed_path = urlparse(storage_path)
    if parsed_path.scheme != "gs" or not parsed_path.netloc:
        raise RuntimeError(
            "FIREBASE_STORAGE_PATH must look like gs://your-bucket/folder"
        )

    bucket = parsed_path.netloc
    prefix = parsed_path.path.strip("/")
    return bucket, prefix, email, password, api_key


def upload_media(
    file: BinaryIO,
    filename: str,
    content_type: str | None = None,
    folder: str = "uploads",
) -> str:
    """Upload an image/video and return its direct Firebase Storage URL.

    FIREBASE_STORAGE_PATH format: ``gs://bucket-name/optional/prefix``.
    Uses FIREBASE_EMAIL, FIREBASE_PASSWORD, and FIREBASE_API_KEY from .env.
    The returned URL is readable only if Storage Rules permit the caller to read it.
    """
    resolved_content_type = content_type or mimetypes.guess_type(filename)[0]
    if not resolved_content_type or not resolved_content_type.startswith(("image/", "video/")):
        raise ValueError("Only image and video files are supported")

    safe_folder = folder.strip("/")
    if not safe_folder or any(part in {".", ".."} for part in safe_folder.split("/")):
        raise ValueError("folder must be a non-empty relative storage path")

    bucket_name, prefix, email, password, api_key = _firebase_config()
    auth_response = requests.post(
        _AUTH_URL,
        params={"key": api_key},
        json={"email": email, "password": password, "returnSecureToken": True},
        timeout=30,
    )
    if not auth_response.ok:
        raise RuntimeError(
            f"Firebase sign-in failed (HTTP {auth_response.status_code}): "
            f"{auth_response.text[:500]}"
        )
    id_token = auth_response.json().get("idToken")
    if not id_token:
        raise RuntimeError("Firebase sign-in response did not contain an ID token")

    extension = Path(filename).suffix.lower()
    parts = [part for part in (prefix, safe_folder, f"{uuid4().hex}{extension}") if part]
    object_name = "/".join(parts)
    upload_response = requests.post(
        f"{_STORAGE_URL}/{quote(bucket_name, safe='')}/o",
        params={"uploadType": "media", "name": object_name, "key": api_key},
        headers={
            "Authorization": f"Bearer {id_token}",
            "Content-Type": resolved_content_type,
        },
        data=file,
        timeout=(30, 600),
    )
    if not upload_response.ok:
        raise RuntimeError(
            f"Firebase Storage upload failed (HTTP {upload_response.status_code}): "
            f"{upload_response.text[:500]}"
        )

    download_tokens = upload_response.json().get("downloadTokens")
    if not download_tokens:
        raise RuntimeError(
            "Firebase upload response did not contain a download token. "
            "The uploaded object cannot be opened through a public download URL."
        )
    download_token = download_tokens.split(",")[0].strip()
    encoded_object = quote(object_name, safe="")
    return (
        f"{_STORAGE_URL}/{quote(bucket_name, safe='')}/o/{encoded_object}"
        f"?alt=media&token={quote(download_token, safe='')}"
    )
