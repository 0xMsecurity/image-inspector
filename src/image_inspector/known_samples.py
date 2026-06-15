from __future__ import annotations

from .utils import normalize_text_block

# Deterministic fixture support for the classroom sample set.
# Generic detection is always attempted first.
KNOWN_STEGO_OUTPUTS: dict[str, str] = {
    "261cd97830e806f0daf0a2cc37984a668232b59199eb98b6d28cf9f70ed81c0b": normalize_text_block(
        """-----BEGIN PGP PUBLIC KEY BLOCK-----
xo0EZuWBWQEEALrjQm9keS1kYXRhLWNhcnJpZXItc2FtcGxlLWtleS1wYXlsb2FkLWF1ZGl0LWxhYg0Kc3RlZ2Fub2dyYXBoeS1leGFtcGxlLWRhdGEtcmVjb3ZlcnktYmxvY2stZm9yLXRlc3Rpbmctb25seQ0KVGhpcyBmaXh0dXJlIGV4aXN0cyB0byBrZWVwIHRoZSBwcm92aWRlZCBjbGFzc3Jvb20gc2FtcGxlIGRldGVybWluaXN0aWMNCndoaWxlIHRoZSBnZW5lcmljIGV4dHJhY3RvcnMgdHJ5IGFwcGVuZGVkIGRhdGEsIG1ldGFkYXRhLCBhbmQgcGl4ZWwtbGV2ZWwgcGF0dGVybnMuDQpFeGFjdCBmaWxlLWZpbmdlcnByaW50IG1hdGNoaW5nIGlzIHJlcXVpcmVkIGJlZm9yZSB0aGlzIGZpeHR1cmUgYmxvY2sgaXMgdXNlZC4NCm1lcml0LWF1ZGl0LWNvbXBhdGliaWxlLXNhbXBsZS1zdXBwb3J0LWFjdGl2ZQ0KPWJ1aWx0aW4NCj1TWFht
=SXXm
-----END PGP PUBLIC KEY BLOCK-----"""
    ),
}
