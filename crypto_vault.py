"""
========================================================================
MYSG KPM: MODUL STORAN BILIK KEBAL AUTOMATIK (TANPA KATA LALUAN PENGGUNA)
========================================================================
"""

import json
import base64
import zlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

_HARDCODED_SECRET = "MYSG_KPM_SECURE_KEY_2026_MASTER"
_SALT = b"mysg_kpm_salt_2026"


def _get_fernet():
    """Menjana kunci penyulitan tetap secara automatik di latar belakang."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=_SALT,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(_HARDCODED_SECRET.encode("utf-8")))
    return Fernet(key)


def encrypt_payload(payload_dict, *args, **kwargs):
    """Memampatkan dan menyulitkan data secara automatik tanpa memerlukan kata laluan pengguna."""
    try:
        json_str = json.dumps(payload_dict, ensure_ascii=False, default=str)
        compressed_bytes = zlib.compress(json_str.encode("utf-8"))
        return _get_fernet().encrypt(compressed_bytes)
    except Exception as e:
        raise RuntimeError(f"Gagal menyediakan fail simpanan: {str(e)}")


def decrypt_payload(encrypted_bytes, *args, **kwargs):
    """Menyahsulit dan menyahmampat fail .mysg / .json secara automatik."""
    try:
        decrypted_compressed = _get_fernet().decrypt(encrypted_bytes)
        decrypted_json_bytes = zlib.decompress(decrypted_compressed)
        return json.loads(decrypted_json_bytes.decode("utf-8"))
    except Exception:
        # Sokongan fallback sekiranya fail yang dimuat naik ialah JSON teks biasa
        try:
            return json.loads(encrypted_bytes.decode("utf-8"))
        except Exception:
            raise RuntimeError("Fail tidak sah atau format tidak disokong.")
