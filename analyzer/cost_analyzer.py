import os
import json
import statistics
from collections import defaultdict
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

# === Blob helpers ===
def download_blob(blob_service_client, container_name, blob_name):
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)
    data = blob_client.download_blob().readall()
    return json.loads(data)

def upload_blob(blob_service_client, container_name, blob_name, data):
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)
    blob_client.upload_blob(json.dumps(data, indent=4), overwrite=True)
    print(f"✅ Uploaded analysis to blob: {container_name}/{blob_name}")

# === Main ===
def main():
    storage_account_url = os.environ.get("AZURE_STORAGE_ACCOUNT_URL")
    container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "cost-data")

    if not storage_account_url:
        raise ValueError("❌ AZURE_STORAGE_ACCOUNT_URL not set")

    credential = DefaultAzureCredential()
    blob_service = BlobServiceClient(account_url=storage_account_url, credential=credential)

    # Load full time-series dataset
    data = download_blob(blob_service, container_name, "cost_data.json")

    # === Build time-series per service ===
    service_time_series = defaultdict(list)

    for item in data:
        service_time_series[item["service"]].append({
            "timestamp": item.get("timestamp"),
            "date": item.get("date"),
            "cost": float(item["cost"])
        })

    anomalies = {}
    service_stats = {}

    # === Time-series anomaly detection ===
    for service, entries in service_time_series.items():

        # sort by time (important for real trend analysis)
        entries.sort(key=lambda x: x["timestamp"] or "")

        costs = [e["cost"] for e in entries]

        if len(costs) < 2:
            continue

        mean_cost = statistics.mean(costs)
        std_dev = statistics.stdev(costs)
        threshold = mean_cost + (1.5 * std_dev)

        service_stats[service] = {
            "mean": mean_cost,
            "std_dev": std_dev,
            "threshold": threshold
        }

        for entry in entries:
            if entry["cost"] > threshold:
                anomalies.setdefault(service, []).append({
                    "timestamp": entry["timestamp"],
                    "date": entry["date"],
                    "cost": entry["cost"],
                    "threshold": threshold,
                    "issue": "Spike detected"
                })

    total_cost = sum(item["cost"] for item in data)

    analysis = {
        "total_cost": total_cost,
        "services_analyzed": len(service_time_series),
        "service_statistics": service_stats,
        "anomalies": anomalies
    }

    upload_blob(blob_service, container_name, "analysis.json", analysis)

    print("✅ Time-series anomaly analysis complete")
    print(json.dumps(analysis, indent=4))


if __name__ == "__main__":
    main()