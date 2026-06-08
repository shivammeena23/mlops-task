import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def write_metrics(output_path, metrics):
    with open(output_path, "w") as f:
        json.dump(metrics, f, indent=4)


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure")

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    if not isinstance(config["seed"], int):
        raise ValueError("seed must be an integer")

    if not isinstance(config["window"], int):
        raise ValueError("window must be an integer")

    if config["window"] <= 0:
        raise ValueError("window must be greater than 0")

    return config


def load_dataset(csv_path):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Input file not found: {csv_path}")

    if os.path.getsize(csv_path) == 0:
        raise ValueError("Input CSV is empty")

    try:
        df = pd.read_csv(csv_path)

        # Handle quoted CSV format
        if len(df.columns) == 1:
            raw = pd.read_csv(csv_path, header=None)[0]

            rows = raw.str.strip('"').str.split(",", expand=True)

            rows.columns = rows.iloc[0]
            df = rows.iloc[1:].reset_index(drop=True)

    except Exception as e:
        raise ValueError(f"Invalid CSV format: {e}")

    if df.empty:
        raise ValueError("CSV contains no rows")

    if "close" not in df.columns:
        raise ValueError("Required column 'close' not found")

    try:
        df["close"] = pd.to_numeric(df["close"])
    except Exception:
        raise ValueError("Column 'close' contains invalid values")

    return df


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)

    start_time = time.perf_counter()
    version = "v1"

    try:
        logging.info("===== JOB STARTED =====")

        config = load_config(args.config)

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(
            f"Config validated | seed={seed} "
            f"| window={window} "
            f"| version={version}"
        )

        df = load_dataset(args.input)

        logging.info(f"Rows loaded: {len(df)}")

        logging.info("Computing rolling mean")

        df["rolling_mean"] = (
            df["close"]
            .rolling(window=window)
            .mean()
        )

        logging.info("Generating trading signals")

        df["signal"] = np.where(
            df["close"] > df["rolling_mean"],
            1,
            0
        )

        rows_processed = int(len(df))

        signal_rate = round(
            float(df["signal"].mean()),
            4
        )

        latency_ms = int(
            (time.perf_counter() - start_time) * 1000
        )

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": signal_rate,
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        write_metrics(args.output, metrics)

        logging.info(f"Metrics summary: {metrics}")
        logging.info("===== JOB SUCCESS =====")

        print(json.dumps(metrics))

        sys.exit(0)

    except Exception as e:

        logging.exception(str(e))

        metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, metrics)

        print(json.dumps(metrics))

        sys.exit(1)


if __name__ == "__main__":
    main()