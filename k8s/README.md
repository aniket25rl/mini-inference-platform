# Kubernetes manifests — Phase 3 scaffold

The gateway Deployment and Service below are the starting point for the
Phase 3 deployment. The model server itself (vLLM on a GPU node) is not
deployed here yet — that lands with Phase 2's EC2 work, then moves into
this folder as a GPU Deployment with node affinity, resource limits, and
an HPA on queue depth.

Apply once the model server exists:

```
kubectl apply -f gateway-deployment.yaml
```

The gateway reads `MODEL_API_URL` from the environment, so it points at
the in-cluster vLLM Service (`http://vllm:8000/v1`) with no code change.
