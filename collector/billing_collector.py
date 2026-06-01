import os
import json
from datetime import datetime
from azure.identity import DefaultAzureCredential
from azure.mgmt.costmanagement import CostManagementClient
from azure.mgmt.costmanagement.models import TimeframeType
from azure.storage.blob import BlobServiceClient

# === Helper functions ===
def run_query(client, scope, timeframe):
    query = {
        "type": "Usage",
        "timeframe": timeframe,
        "dataset": {
            "granularity": "Daily",
            "aggregation": {"totalCost": {"name": "Cost", "function": "Sum"}},
            "grouping": [{"type": "Dimension", "name": "ServiceName"}]
        }
    }
    return client.query.usage(scope, query)

def parse_result(result, timeframe):
    if not result.rows:
        return []

    columns = [col.name for col in result.columns]
    data = []

    timestamp = datetime.utcnow().isoformat()

    for row in result.rows:
        row_dict = dict(zip(columns, row))
        data.append({
            "timestamp": timestamp,
            "date": row_dict.get("UsageDate"),
            "service": row_dict.get("ServiceName", "Unknown"),
            "cost": float(row_dict.get("Cost", 0)),
            "timeframe": str(timeframe)
        })
    return data

# === NEW: append instead of overwrite ===
def append_to_blob(blob_service_client, container_name, blob_name, new_data):
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)

    try:
        existing = blob_client.download_blob().readall()
        existing_data = json.loads(existing)
        if not isinstance(existing_data, list):
            existing_data = []
    except:
        existing_data = []

    existing_data.extend(new_data)

    blob_client.upload_blob(
        json.dumps(existing_data, indent=4),
        overwrite=True
    )

    print(f"✅ Appended {len(new_data)} records to blob: {container_name}/{blob_name}")

# === Main ===
def main():
    subscription_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
    storage_account_url = os.environ.get("AZURE_STORAGE_ACCOUNT_URL")
    container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "cost-data")

    if not subscription_id or not storage_account_url:
        raise ValueError("❌ Missing required environment variables")

    credential = DefaultAzureCredential()
    cost_client = CostManagementClient(credential)
    blob_service = BlobServiceClient(account_url=storage_account_url, credential=credential)

    scope = f"/subscriptions/{subscription_id}"
    timeframes = [TimeframeType.MONTH_TO_DATE]

    final_data = []

    for timeframe in timeframes:
        print(f"\n🔎 Collecting timeframe: {timeframe}")
        result = run_query(cost_client, scope, timeframe)
        data = parse_result(result, timeframe)

        print(f"➡️ Rows returned: {len(result.rows)}")

        if data:
            final_data.extend(data)
            print(f"✅ Data collected ({timeframe})")
        else:
            print(f"⚠️ No data for {timeframe}")

    if not final_data:
        print("⚠️ No data collected — skipping upload")
        return

    # ✅ APPEND instead of overwrite
    append_to_blob(blob_service, container_name, "cost_data.json", final_data)

    print(f"📊 Total records collected this run: {len(final_data)}")
    print("📊 Sample:", final_data[:3])


if __name__ == "__main__":
    main()