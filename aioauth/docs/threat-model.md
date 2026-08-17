# AioAuth Threat Model (STRIDE Framework)

This document analyzes security threats, potential impacts, likelihood, implemented mitigations, and residual risks for the AioAuth production platform.

---

## 1. Threat Matrix Summary

| Threat Category | Specific Threat | Impact | Likelihood | Mitigation Strategy | Residual Risk |
|---|---|---|---|---|---|
| **Spoofing** | Credential Stuffing / Brute Force | High | High | Progressive IP + Account rate limiting, Argon2id slow memory-hard hashing, Account lockout after 5 failures | Low (Mitigated) |
| **Spoofing** | OAuth State Bypass / CSRF | High | Medium | Random cryptographically secure `state` parameter generated & verified via Redis key challenge | Low (Mitigated) |
| **Tampering** | JWT Algorithm Confusion (`none` / HS256 vs RS256) | High | Medium | Explicit algorithm verification in PyJWT decode options. Rejection of untrusted header algs | Low (Mitigated) |
| **Tampering** | MFA Secret Alteration at Rest | High | Low | AES-256-GCM authenticated encryption of MFA TOTP secrets in database | Very Low |
| **Repudiation** | Unlogged Privileged Action / Admin Tampering | Medium | Medium | Structured audit logging & security event logs (`audit_logs`, `security_events`) with Request ID | Low |
| **Information Disclosure** | User Account Enumeration via Login / Password Reset | Medium | High | Generic error responses ("Invalid email/username or password") & uniform execution delay | Low |
| **Information Disclosure** | Secret / Token Leakage in Application Logs | Critical | Medium | Sensitive log filter (`SensitiveDataFilter`) automatically masking `password`, `token`, `secret`, `authorization` | Low |
| **Denial of Service** | Lockout DoS Attack (Locking victim accounts deliberately) | Medium | Medium | Time-bound lockouts (15 min exponential backoff), email unlock mechanism | Medium (Acceptable) |
| **Elevation of Privilege** | Refresh Token Theft & Replay | High | High | Short Access Token TTL (15m), Refresh Token Rotation + **Family Revocation on Reuse** | Low |
| **Elevation of Privilege** | Horizontal / Vertical Privilege Escalation (IDOR) | High | Medium | Server-side RBAC dependency injection (`@require_permission()`), session bound to user ID | Low |

---

## 2. In-Depth Technical Security Mitigations

### A. Refresh Token Rotation & Family Tracking
- Every refresh operation burns the old refresh token (`is_used=True`) and issues a new token in the same `family_id`.
- **Reuse Detection**: If an attacker steals an old refresh token and attempts to use it after the victim has already refreshed, the system detects double-spending, revokes the entire `family_id`, terminates all active sessions, and logs a `TOKEN_REUSE_DETECTED` security event.

### B. Argon2id Password Storage
- Uses `argon2-cffi` configured with:
  - `time_cost` = 3
  - `memory_cost` = 65,536 KB (64 MB)
  - `parallelism` = 4
- Protects against hardware-accelerated GPU/ASIC cracking dictionary attacks.

### C. MFA Security Model
- TOTP secrets are encrypted using AES-256-GCM before write to PostgreSQL.
- Initial QR code setup requires explicit 6-digit code confirmation before `is_enabled=True`.
- 10 single-use recovery codes are stored as Argon2id hashes.
