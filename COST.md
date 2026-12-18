# Monthly Cost Estimate: AKS vs Azure Container Apps

Estimated monthly Pay-As-You-Go cost in **East US** (based on the Azure Pricing Calculator for approximately 730 hours/month).

## AKS (2 Small Nodes + Load Balancer + Monitoring)

| Component | Configuration | Estimated Monthly Cost (USD) |
| --- | --- | --- |
| AKS Control Plane | Free tier or Standard Uptime SLA | $0.00 / ~$73.00 |
| Compute Nodes | 2 × Standard_B2s (2 vCPU, 4 GB RAM, ~$30.37 per node) | $60.74 |
| Azure Load Balancer | Standard Load Balancer + minimal data processing | ~$18.50 |
| Azure Monitor | Container Insights / Log Analytics (~10 GB/month, first 5 GB free) | ~$11.50 |
| **Total (AKS Free Control Plane)** | | **~$90.74 / month** |
| **Total (AKS Standard SLA Tier)** | | **~$163.74 / month** |

## Azure Container Apps (Consumption Plan, Scaled to Zero)

| Component | Configuration | Estimated Monthly Cost (USD) |
| --- | --- | --- |
| Container Apps Compute & Requests | Consumption plan (`minReplicas: 0`), low/bursty lab traffic within free monthly grants | $0.00 |
| Azure Monitor / Log Analytics | Minimal logs (< 5 GB/month free grant) | $0.00 |
| **Total (Container Apps, Scaled to Zero)** | | **~$0.00 / month** |

## When Each Choice Wins

Azure Container Apps is suitable for low-traffic, intermittent, or early-stage ML APIs because scaling to zero can eliminate idle compute charges and reduce cluster management overhead.

AKS is more suitable when running multiple always-on services, requiring full Kubernetes control (custom CRDs, Gateway API, Argo CD, Prometheus/Grafana), or maintaining steady traffic.

For a single prototype churn endpoint with sporadic requests, Container Apps may save approximately $90–$164 per month compared with the AKS estimates above. Actual costs vary by region, usage, pricing tier, and monitoring volume.
