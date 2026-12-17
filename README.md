# Business Process Automation

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square) ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square) [![CI](https://github.com/nanarii1/business-process-automation/actions/workflows/test.yml/badge.svg)](https://github.com/nanarii1/business-process-automation/actions/workflows/test.yml)

A local workflow automation demonstration for validating fictional administrative requests, routing them into a human-review queue, and preserving an audit trail.

```mermaid
flowchart LR
    CSV --> Validation
    Validation --> Deduplication
    Validation --> Audit
    Deduplication --> Routing
    Routing --> Queue[SQLite human-review queue]
    Routing --> Audit
```

## Features

- Validate categories and positive integer-cent amounts.
- Detect repeat submissions via a stable request ID. Conflicting duplicates are rejected.
- Route higher-value or travel requests for additional review.
- Store a transactional queue and audit events in SQLite.
- Re-running the same input does not create duplicate requests or queued audit events.

```bash
python workflow.py
python workflow.py
python -m unittest discover -s tests -v
```

The first run queues five fictional requests; the second adds none. See [example report](example/report.json). No real purchases, approvals, notifications or payments are performed. All requests require human review. In production, authentication, role permissions, retention, transaction tracing and integration retry policies would be necessary. Independent learning project, initially developed with AI assistance for review and practice.

**PT-BR:** automação de fluxo administrativo com validação, regras de encaminhamento, idempotência e trilha de auditoria.
