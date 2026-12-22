# k8s manifests

`demo/kind-demo.yaml` is the only proven deploy path (validated by local kind deploy + ZAP baseline evidence against it).

Everything else in this directory is reference material (RBAC, networkpolicy, resourcequota, vault injector, monitoring manifests) and is not validated in a running cluster.
