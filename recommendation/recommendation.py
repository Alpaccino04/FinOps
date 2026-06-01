import os
import json
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

def download_blob(blob_service_client, container_name, blob_name):
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )
    return json.loads(blob_client.download_blob().readall())

def upload_blob(blob_service_client, container_name, blob_name, data):
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )

    blob_client.upload_blob(
        json.dumps(data, indent=4),
        overwrite=True
    )

    print(f"✅ Uploaded recommendations to blob: {container_name}/{blob_name}")

def main():
    storage_account_url = os.environ.get("AZURE_STORAGE_ACCOUNT_URL")
    container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "cost-data")

    if not storage_account_url:
        raise ValueError("❌ AZURE_STORAGE_ACCOUNT_URL not set.")

    credential = DefaultAzureCredential()

    blob_service = BlobServiceClient(
        account_url=storage_account_url,
        credential=credential
    )

    # Download analysis results
    analysis = download_blob(
        blob_service,
        container_name,
        "analysis.json"
    )

    anomalies = analysis.get("anomalies", {})
    recommendations = []

    # Generate recommendations from anomalies
    for service, events in anomalies.items():

        for anomaly in events:

            recommendation = {
                "service": service,
                "date": anomaly.get("date"),
                "timestamp": anomaly.get("timestamp"),
                "cost": anomaly.get("cost"),
                "type": "sudden_spike",
                "priority": "MEDIUM",
                "action": "",
                "reason": ""
            }

            if service == "Virtual Machines":
                recommendation["priority"] = "HIGH"
                recommendation["action"] = "STOP_HIGH_COST_VM"
                recommendation["reason"] = "VM cost spike detected"

            elif service == "Storage":
                recommendation["action"] = "APPLY_LIFECYCLE_POLICY"
                recommendation["reason"] = "Storage cost anomaly detected"

            elif service == "Bandwidth":
                recommendation["priority"] = "HIGH"
                recommendation["action"] = "INVESTIGATE_TRAFFIC"
                recommendation["reason"] = "Unexpected bandwidth spike"

            elif service == "Virtual Network":
                recommendation["action"] = "REVIEW_NETWORK_USAGE"
                recommendation["reason"] = "Network usage spike detected"

            else:
                recommendation["action"] = "REVIEW_SERVICE"
                recommendation["priority"] = "LOW"
                recommendation["reason"] = "General cost anomaly detected"

            recommendations.append(recommendation)

    # Baseline recommendation even if no anomalies exist
    recommendations.append({
        "service": "Virtual Machines",
        "action": "STOP_IDLE_RESOURCES",
        "priority": "HIGH",
        "reason": "Check for idle VMs using CPU metrics"
    })

    # Handle empty anomaly scenarios
    if not anomalies:
        recommendations.append({
            "service": "SYSTEM",
            "action": "NO_ANOMALIES_DETECTED",
            "priority": "INFO",
            "reason": "No abnormal cloud spending detected"
        })

    # Upload recommendations
    upload_blob(
        blob_service,
        container_name,
        "recommendations.json",
        recommendations
    )

    print("✅ Recommendation engine complete")
    print(json.dumps(recommendations, indent=4))

if __name__ == "__main__":
    main()