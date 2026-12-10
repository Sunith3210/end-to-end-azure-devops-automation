# End-to-End Azure DevOps Automation

An Azure DevOps engineering lab demonstrating automated testing, Docker image delivery, and multi-environment Kubernetes deployments. The sample application is QuickCart, a Python Flask web application, version 3.0.

**Implemented by Sunith** | Azure DevOps · Docker · AKS · Python

## Architecture

```mermaid
flowchart TD
    A[Developer commit to Azure Repos main] --> B[Azure Pipelines CI]
    B --> C[Pytest automated tests]
    C -->|Pass| D[Docker build and push]
    C -->|Fail| E[Skip image publishing]
    D --> F[Azure Container Registry]
    D -->|Successful CI completion| G[Azure Pipelines CD]
    G --> H[AKS dev namespace]
    F -->|Pull CI Build ID image| H
    H -->|Successful rollout| I[AKS prod namespace]
    F -->|Pull same image| I
    H --> J[Dev LoadBalancer service]
    I --> K[Prod LoadBalancer service]
```

## Technology stack

| Technology | Purpose |
|---|---|
| Azure Repos | Original Git source repository |
| Azure Pipelines | CI and CD automation |
| Python 3.12, Flask, Gunicorn | Application and web server |
| Pytest | Automated application tests |
| Docker | Container image packaging |
| Azure Container Registry (ACR) | Container image storage |
| Azure Kubernetes Service (AKS) | Container orchestration |
| Azure CLI and kubectl | Deployment and rollout validation |
| Azure ARM service connection | Workload identity federation for Azure authentication |

## CI/CD workflow

- A commit to `main` triggers the `quickcart-ci` pipeline.
- The CI pipeline runs three tests and publishes JUnit results. The Docker build and push stage runs only after successful testing.
- The image is tagged with the CI Build ID and pushed to ACR.
- Successful CI completion triggers `quickcart-cd`. It retrieves the triggering CI Build ID, renders the Deployment manifest, applies the manifests, and checks rollout status in Dev.
- After a successful Dev stage, the same image is deployed to Prod. Manual single-environment deployments are also supported.

Both environments use separate namespaces and LoadBalancer services in one AKS cluster, with two replicas each. This is a learning lab, not a claim of production-grade isolation or high availability.

## Repository structure

```text
.
├── app.py
├── test_app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── azure-pipelines.yml
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── pipelines/
│   └── cd-aks.yml
├── .gitattributes
├── LICENSE
└── README.md
```

## Run locally

Use Python 3.12 and Git Bash on Windows:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pytest -v
python app.py
```

On Linux or macOS, activate with `source .venv/bin/activate` instead.

| Endpoint | Purpose |
|---|---|
| `http://localhost:8000/` | Application homepage |
| `http://localhost:8000/health` | Health and application version |
| `http://localhost:8000/products` | Sample product API |

### Run using Docker

```bash
docker build -t quickcart:local .
docker run --rm -p 8000:8000 quickcart:local
```

## Recreate the Azure lab

This repository is a portfolio copy of the original Azure Repos project. GitHub does not automatically execute these Azure Pipelines YAML files. To reproduce the lab:

1. Create an Azure resource group, ACR and AKS cluster with permission to pull images from ACR.
2. Create an Azure DevOps project and configure an ARM service connection using workload identity federation. Grant the permissions required to publish images and deploy to AKS.
3. Replace the lab-specific resource names in `azure-pipelines.yml`, `pipelines/cd-aks.yml` and `k8s/deployment.yaml` with your own resource names. No authentication secrets belong in source control.
4. Configure Azure Pipelines to use this source (or import it into Azure Repos). Create `quickcart-ci` from `azure-pipelines.yml` and `quickcart-cd` from `pipelines/cd-aks.yml`.
5. Create the Azure DevOps environments `aks-dev` and `aks-prod`, authorize pipeline resources, and confirm that the CI and CD triggers and default branch are configured correctly.
6. Commit a source change to `main` and observe automatic CI followed by CD. For manual CD runs, select an image tag that exists in your registry.

The static image tag in the Deployment manifest is replaced at deployment time. The manual CD parameter defaults to historical image tag `6`; choose an existing image tag for a recreated lab. Automatic CD uses the triggering CI run ID instead. The original Azure resources and image tags may no longer exist after lab cleanup. AKS nodes, ACR and public LoadBalancer resources may incur charges; delete the lab resource group when finished.

## Troubleshooting demonstrated

| Issue | Resolution |
|---|---|
| AKS VM allocation or quota constraints | Selected an available VM size and zone for the one-node learning cluster. |
| Manifest rendering produced no objects to apply | Rendered the image tag using `sed` before applying the Deployment manifest. |
| Intermittent liveness probe failures and restarts | Added a startup probe, increased probe timeouts and liveness failure threshold, and raised the CPU limit from 250m to 500m. |
| Dev-to-Prod image consistency | Used the triggering CI run ID rather than the CD run ID to select the image in both stages. |

## Lab results

The final recorded lab release used application version 3.0 and CI image tag `9`. Both `dev` and `prod` deployments reported two ready replicas, for four running application pods with zero restarts in the final recorded output. This is historical lab evidence, not a live service status.

### Release history

| Application version | CI image tag | Lab milestone |
|---|---|---|
| 1.0 | `1` | Initial manual CI/CD |
| 2.0 | `6` | Automatic CI |
| 2.0 | `7` | Automatic Dev-to-Prod CD |
| 3.0 | `9` | Final end-to-end deployment |

The failure-handling condition is present in the CI YAML; a deliberate failing-test pipeline run was not recorded. Both environments share one AKS cluster and the lab uses public HTTP endpoints, not enterprise production isolation or HTTPS.

## Skills demonstrated

Azure DevOps YAML pipelines, Git, Python testing, Docker builds, ACR integration, AKS deployments, Kubernetes services and health probes, workload identity federation, pipeline completion triggers, stage dependencies, image promotion and troubleshooting.

## License

This repository is distributed under the [MIT License](LICENSE).
