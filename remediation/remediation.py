import os
import json
from datetime import datetime, timedelta
from azure.identity import DefaultAzureCredential
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.monitor import MonitorManagementClient
from azure.mgmt.resource import ResourceManagementClient
from azure.storage.blob import BlobServiceClient

def download_blob(blob_service_client, container_name, blob_name):
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)
    return json.loads(blob_client.download_blob().readall())

def upload_blob(blob_service_client, container_name, blob_name, data):
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)
    blob_client.upload_blob(json.dumps(data, indent=4), overwrite=True)
    print(f"✅ Uploaded remediation log to blob: {container_name}/{blob_name}")

def stop_vm(compute_client, resource_group, vm_name):
    try:
        print(f"⏹ Stopping & deallocating VM: {vm_name} in {resource_group}")
        poller = compute_client.virtual_machines.begin_deallocate(resource_group, vm_name)
        poller.wait()
        print(f"✅ VM fully deallocated: {vm_name}")
    except Exception as e:
        print(f"❌ Failed to stop/deallocate VM {vm_name}: {str(e)}")

def is_vm_idle(monitor_client, resource_id, threshold=5):
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=2)
    metrics_data = monitor_client.metrics.list(
        resource_id,
        timespan=f"{start_time}/{end_time}",
        interval='PT1H',
        metricnames='Percentage CPU',
        aggregation='Average'
    )
    for item in metrics_data.value:
        for ts in item.timeseries:
            data_points = [dp.average for dp in ts.data if dp.average is not None]
            if not data_points:
                print("⚠️ No CPU data — skipping")
                return False
            avg_cpu = sum(data_points)/len(data_points)
            if avg_cpu < threshold:
                return True
    return False

def main():
    subscription_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
    storage_account_url = os.environ.get("AZURE_STORAGE_ACCOUNT_URL")
    container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "cost-data")
    if not subscription_id or not storage_account_url:
        raise ValueError("❌ AZURE_SUBSCRIPTION_ID or AZURE_STORAGE_ACCOUNT_URL not set.")

    credential = DefaultAzureCredential()
    compute_client = ComputeManagementClient(credential, subscription_id)
    monitor_client = MonitorManagementClient(credential, subscription_id)
    resource_client = ResourceManagementClient(credential, subscription_id)
    blob_service = BlobServiceClient(account_url=storage_account_url, credential=credential)

    recommendations = download_blob(blob_service, container_name, "recommendations.json")
    actions_taken = []

    # Get all VMs
    all_vms = []
    for rg in resource_client.resource_groups.list():
        for vm in compute_client.virtual_machines.list(rg.name):
            all_vms.append({"name": vm.name, "resource_group": rg.name, "id": vm.id})

    for rec in recommendations:
        service = rec.get("service")
        action = rec.get("action")

        # Idle VM shutdown
        if service == "Virtual Machines" and action == "STOP_IDLE_RESOURCES":
            for vm in all_vms:
                if is_vm_idle(monitor_client, vm["id"]):
                    stop_vm(compute_client, vm["resource_group"], vm["name"])
                    actions_taken.append({"vm": vm["name"], "action": action, "status": "executed"})
        # High-cost VM shutdown
        elif service == "Virtual Machines" and action == "STOP_HIGH_COST_VM":
            for vm in all_vms:
                stop_vm(compute_client, vm["resource_group"], vm["name"])
                actions_taken.append({"vm": vm["name"], "action": action, "status": "executed"})
        elif action == "INVESTIGATE_TRAFFIC":
            print("⚠️ Investigate bandwidth usage manually")
        elif action == "APPLY_LIFECYCLE_POLICY":
            print("⚠️ Apply storage lifecycle policy manually")
        elif action == "REVIEW_NETWORK_USAGE":
            print("⚠️ Review network usage manually")

    # Upload log
    upload_blob(blob_service, container_name, "remediation_log.json", actions_taken)
    print("✅ Remediation complete")

if __name__ == "__main__":
    main()