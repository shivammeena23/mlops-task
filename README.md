# MLOps Technical Assessment

## Overview

This project demonstrates a minimal MLOps-style batch processing pipeline.

Features:

- YAML-based configuration
- Deterministic execution using seed
- Rolling mean computation
- Binary signal generation
- Structured metrics output
- Detailed logging
- Dockerized deployment

---

## Configuration

config.yaml

```yaml
seed: 42
window: 5
version: "v1"
```

---

## Local Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Local Run

```bash
python run.py \
--input data.csv \
--config config.yaml \
--output metrics.json \
--log-file run.log
```

---

## Docker Build

```bash
docker build -t mlops-task .
```

---

## Docker Run

```bash
docker run --rm mlops-task
```

---

## Output Files

### metrics.json

Generated on every run.

Example:

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 120,
    "seed": 42,
    "status": "success"
}
```

### run.log

Contains:

- Job start timestamp
- Config validation
- Dataset loading
- Rolling mean computation
- Signal generation
- Metrics summary
- Errors (if any)

---

## Signal Logic

Rolling Mean:

```
rolling_mean = close.rolling(window).mean()
```

Signal:

```
signal = 1 if close > rolling_mean
signal = 0 otherwise
```

For the first window−1 rows, rolling mean is NaN and signal evaluates to 0.

This behavior is deterministic and consistent.