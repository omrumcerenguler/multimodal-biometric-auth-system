import base64
import hashlib
import hmac
import os

from cryptography.fernet import Fernet

PASSWORD_SCHEME = "scrypt"
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_SALT_BYTES = 16
SCRYPT_KEY_LEN = 32


def _load_fernet(key_b64: str) -> Fernet:
    if not key_b64:
        # Dev mode fallback: generate ephemeral key (DON'T use in production)
        key = Fernet.generate_key()
        return Fernet(key)

    key = key_b64.encode("utf-8")
    # accept raw base64 string (urlsafe)
    try:
        base64.urlsafe_b64decode(key)
    except Exception as e:
        raise ValueError("FEATURE_ENC_KEY_B64 is not valid urlsafe base64") from e
    return Fernet(key)


def _b64encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("utf-8")


def _b64decode(raw: str) -> bytes:
    return base64.urlsafe_b64decode(raw.encode("utf-8"))


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    salt = os.urandom(SCRYPT_SALT_BYTES)
    digest = hashlib.scrypt(
        password_bytes,
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_KEY_LEN,
    )
    return "$".join(
        [
            PASSWORD_SCHEME,
            str(SCRYPT_N),
            str(SCRYPT_R),
            str(SCRYPT_P),
            _b64encode(salt),
            _b64encode(digest),
        ]
    )


def is_password_hash(value: str) -> bool:
    return isinstance(value, str) and value.startswith(f"{PASSWORD_SCHEME}$")


def verify_password(password: str, stored_value: str) -> bool:
    if not is_password_hash(stored_value):
        return hmac.compare_digest(stored_value or "", password)

    try:
        scheme, n_str, r_str, p_str, salt_b64, digest_b64 = stored_value.split("$", 5)
        if scheme != PASSWORD_SCHEME:
            return False

        digest = hashlib.scrypt(
            password.encode("utf-8"),
            salt=_b64decode(salt_b64),
            n=int(n_str),
            r=int(r_str),
            p=int(p_str),
            dklen=SCRYPT_KEY_LEN,
        )
        return hmac.compare_digest(digest, _b64decode(digest_b64))
    except Exception:
        return False


def encrypt_bytes(data: bytes, key_b64: str) -> bytes:
    f = _load_fernet(key_b64)
    return f.encrypt(data)


def decrypt_bytes(token: bytes, key_b64: str) -> bytes:
    f = _load_fernet(key_b64)
    return f.decrypt(token)
