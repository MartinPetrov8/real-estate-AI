# Infrastructure Reference

## File System Paths

### Primary Workspace
- **Path:** `/host-workspace/`
- **Usage:** All file operations
- **Note:** `/home/node/.openclaw/workspace/` points to the same location, but prefer `/host-workspace/` for consistency

### Voice Files
- **Path:** `/media/inbound/`
- **Usage:** Incoming audio/voice files

## Path Equivalents
| Preferred | Alternative | Notes |
|-----------|-------------|-------|
| `/host-workspace/` | `/home/node/.openclaw/workspace/` | Same location, use /host-workspace/ |

## Gateway Configuration
- Gateway token and URL configured in environment
- Default workspace: `/home/node/.openclaw/workspace/`

## Port Rules
- **Primary:** 3001 (Martin accessible)
- **Fallback:** 45943
- Never use other ports

---
*Updated: 2026-02-10*
