# 🔒 JWT & HMAC Signature Authentication Pattern

## Overview
This design pattern covers JWT-based user authentication and HMAC-SHA256 signature verification for inbound webhooks.

## Webhook Signature Verification Blueprint

```python
import hmac
import hashlib

def verify_webhook_signature(payload_bytes: bytes, signature_header: str, secret: str) -> bool:
    """Verifies that an incoming webhook request was signed by the valid provider secret."""
    if not signature_header or not signature_header.startswith("sha256="):
        return False
        
    expected_hash = hmac.new(
        key=secret.encode('utf-8'),
        msg=payload_bytes,
        digestmod=hashlib.sha256
    ).hexdigest()
    
    received_hash = signature_header.split("sha256=")[1]
    return hmac.compare_digest(expected_hash, received_hash)
```
