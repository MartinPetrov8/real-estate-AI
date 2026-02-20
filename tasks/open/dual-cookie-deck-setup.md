---
id: dual-cookie-deck-setup
status: open
priority: medium
created: 2026-02-20
owner: cookie
project: openclaw-ops
tags: [ui, multi-agent, infrastructure]
estimate: 2h
---
# Dual Cookie Deck Setup (WSL + Mac)

Implement OpenClaw Deck as an operator UI for two separate Cookie gateways:
- Cookie A on WSL
- Cookie B on Mac

## Goal
Run and manage both Cookie instances with a clear, low-friction UI workflow.

## Scope
- Run one Deck instance per gateway (or equivalent clean dual-instance pattern)
- Separate env/token config per instance
- Clear naming, ports, and startup commands
- Validation checklist for connectivity and session control

## Acceptance Criteria
- Can open Deck for WSL Cookie and send/receive successfully
- Can open Deck for Mac Cookie and send/receive successfully
- No token/config mixups between instances
- Short runbook documented in project notes
