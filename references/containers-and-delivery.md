# Containers and Delivery

Goal: every service ships the same way. A multi-stage Dockerfile, a Kubernetes Deployment and Service with probes and limits, and a progressive rollout.

```bash
python scripts/devops_tools.py init-docker                        # detects node, python, go, java
python scripts/devops_tools.py init-k8s order-service --replicas 3
python scripts/devops_tools.py init-pipeline --provider github    # or gitlab
```

Scaffolds never overwrite without `--force`. Afterwards check the base image versions, build command and entrypoint, replace `REGISTRY`, implement the two health endpoints and fill in the pipeline's test and deploy steps.

Kubernetes is not a requirement. One small service is often better on a managed container platform; the image rules below still apply.

## Images

- Tag by git SHA. `latest` is for local development only.
- Multi-stage build, non-root user, minimal runtime image.
- Pin base images to a supported version, by digest where reproducibility matters, and rebuild regularly for security fixes.
- Copy dependency manifests before the source so layers cache.
- Keep a `.dockerignore`; secrets never enter the image or the build arguments.

## Deployment

- Readiness and liveness probes on every Deployment. Liveness must not depend on the database, or an outage there restarts every pod.
- CPU and memory requests and limits from measurement; the scaffold's values are placeholders.
- `RollingUpdate` with `maxUnavailable: 0` by default. Handle `SIGTERM` and finish in-flight requests.
- Blue/green or canary only with a traffic router that supports it. Ask before assuming.
- Secrets come from the platform's secret store.
- Database changes stay compatible with the previous release (expand, then contract), otherwise rollback is not possible.

## Pipeline

Test, build, push, deploy, in that order. Deployment needs a protected environment. Give the pipeline the minimum permissions and short-lived cloud credentials (OIDC) rather than stored keys.

## Done when

The image builds, manifests apply cleanly, the pipeline runs all four stages, and the user can name the one command that rolls back.
