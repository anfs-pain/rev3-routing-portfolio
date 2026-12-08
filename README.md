# Rev3 Routing · Portfolio Edition

Adaptation of the original routing decision engine. It can use a default route, record a simulated panel escalation, preserve a protected domain's route in normal operation, or record a simulated outage fallback.

## Architecture

```mermaid
flowchart TD
  A[Text and mock policy] --> B{Injected outage?}
  B -->|Yes| C[Mock fallback]
  B -->|No| D{Protected domain?}
  D -->|Yes| E[Hold designated route]
  D -->|No| F{Escalation requested?}
  F -->|Yes| G[Record panel and manual suggestion]
  F -->|No| H[Default decision]
```

## Run locally

Python 3.10 or newer. From this directory:

```sh
python demo.py "summarize this"
python demo.py "explain variance" --escalate
python demo.py "policy review"
```

## Tests

```sh
python -m unittest -v
```

## Scope

No model calls or premium actions are executed. Providers, policy keywords and rates are synthetic. Outage fallback is injected, not a production resilience claim.
