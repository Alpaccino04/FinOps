# Azure Cloud Cost Analyst

A **Kubernetes-native FinOps and cloud governance platform** built on Microsoft Azure and AKS that continuously:

* Collects Azure billing telemetry
* Detects cloud cost anomalies
* Generates optimization recommendations
* Automates remediation workflows
* Visualizes cloud spend intelligence in real time

---

## Built With

* Azure Kubernetes Service (AKS)
* Azure Workload Identity
* Azure Managed Identities
* Azure Cost Management APIs
* Azure Monitor APIs
* Azure Blob Storage
* Kubernetes CronJobs
* Streamlit
* Python

---

## Project Overview

Modern cloud environments often suffer from:

* Uncontrolled infrastructure spending
* Idle resources
* Poor cost visibility
* Delayed anomaly detection
* Manual optimization processes

This platform addresses these challenges by creating an automated cloud cost intelligence pipeline capable of:

* Monitoring Azure spending continuously
* Detecting abnormal infrastructure costs
* Recommending optimization actions
* Automatically remediating idle infrastructure
* Providing real-time operational dashboards

---

## Architecture Overview

![Architecture Overview](images/architecture.png)

### End-to-End Pipeline

```text
Azure Cost Management API
        ↓
Collector CronJob (AKS)
        ↓
Azure Blob Storage
        ↓
Analyzer CronJob
        ↓
Recommendation Engine
        ↓
Remediation CronJob
        ↓
Streamlit Dashboard
```

---

## Core Components

### 1. Cost Collector

The collector CronJob:

* Queries Azure Cost Management APIs
* Retrieves daily service-level billing data
* Collects Month-to-Date spending telemetry
* Uploads structured JSON datasets into Azure Blob Storage

**Technologies Used**

* Azure Cost Management SDK
* Azure Workload Identity
* AKS CronJobs
* Azure Blob Storage

---

### 2. Time-Series Analyzer

The analyzer service:

* Processes historical cloud spending data
* Builds service-based time-series datasets
* Calculates statistical baselines
* Detects abnormal spending spikes

**Anomaly Detection Logic**

* Mean + standard deviation thresholding

---

### 3. Recommendation Engine

Converts anomalies into actionable optimization guidance.

| Service          | Recommendation              |
| ---------------- | --------------------------- |
| Virtual Machines | Stop idle resources         |
| Storage          | Apply lifecycle policies    |
| Bandwidth        | Investigate unusual traffic |
| Virtual Network  | Review network usage        |

---

### 4. Automated Remediation Engine

The remediation layer:

* Uses Azure Monitor metrics
* Detects idle virtual machines
* Automatically deallocates unused VMs
* Uploads remediation logs into Blob Storage

This introduces **closed-loop cloud optimization**, where the system detects and responds automatically.

---

### 5. Real-Time Dashboard

The Streamlit dashboard provides:

* Total cloud spend visualization
* Service-level cost breakdowns
* Time-series charts
* Anomaly visibility
* Recommendation tracking
* Remediation reporting

---

## Security Architecture

The platform uses **Azure Workload Identity** instead of:

* Secrets
* Storage keys
* Hardcoded credentials

### Benefits

* Secretless authentication
* Managed Identity integration
* Enterprise-grade identity architecture
* RBAC-controlled Azure API access

---

## Kubernetes Workloads

| Workload              | Type                 |
| --------------------- | -------------------- |
| Collector             | CronJob              |
| Analyzer              | CronJob              |
| Recommendation Engine | CronJob              |
| Remediation Engine    | CronJob              |
| Dashboard             | Deployment           |
| Dashboard Exposure    | LoadBalancer Service |

---

## Key Features

### FinOps Automation

* Automated cloud spend analysis
* Cost anomaly detection
* Cost governance workflows

### Cloud Governance

* Identity-based API access
* RBAC enforcement
* Infrastructure visibility
* Operational monitoring

### Cloud-Native Design

* Fully containerized workloads
* Kubernetes-native scheduling
* AKS-native deployment model

### Automated Operations

* VM idle detection
* Automated deallocation
* Remediation logging

---

## Technical Skills Demonstrated

* Kubernetes
* AKS
* Azure Managed Identity
* Azure Workload Identity
* Cloud Automation
* Azure Cost Management APIs
* Azure Monitor APIs
* Blob Storage Integration
* Streamlit Dashboarding
* FinOps Concepts
* Cloud Governance
* Automated Remediation
* Observability Engineering

---

## Current Limitations

### Statistical Anomaly Detection Only

Current anomaly logic uses simple statistical thresholds.

Missing:

* ML forecasting
* Seasonality analysis
* Predictive analytics

---

### Broad Remediation Scope

Current remediation actions may affect multiple virtual machines.

Missing:

* Approval workflows
* Environment awareness
* Production safeguards

---

### No Authentication on Dashboard

The dashboard is currently publicly accessible.

---

### Azure-Only Scope

Currently limited to Microsoft Azure.

---

## Planned Upgrades

* AI-powered optimization recommendations
* OpenAI integration
* Slack / Teams alerting
* Terraform remediation workflows
* Prometheus + Grafana integration
* Predictive cost forecasting
* Multi-cloud support
* CI/CD pipelines
* Infrastructure as Code (Terraform)
* Approval-based remediation workflows

---

## Dashboard Overview

![Dashboard Overview](images/streamlit1.png)

---

## Deployment Overview

### Kubernetes Deployment Flow

```bash
kubectl apply -f collector-cronjob.yaml
kubectl apply -f analyzer-cronjob.yaml
kubectl apply -f recommendation-cronjob.yaml
kubectl apply -f remediation-cronjob.yaml
kubectl apply -f dashboard-deployment.yaml
kubectl apply -f service.yaml
```

---

## Why This Project Matters

This project demonstrates the intersection of:

* Cloud Engineering
* DevOps
* FinOps
* Kubernetes Operations
* Cloud Governance
* Automation Engineering
* Observability
* Secure Identity Architecture

It is not just a dashboard project.
It is a **cloud operations intelligence platform**.
