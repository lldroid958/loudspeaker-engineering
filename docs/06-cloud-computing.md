# 06 · On-demand compute

Default to local CPU execution. This specification creates no resources and authorizes no spending.

## Escalation

Run fixtures, enclosure sweeps and cached crossover work locally. Estimate dense complex128 storage as 16 N² bytes per square operator. At N = 50,000 one operator occupies 40 GB before solver workspace. Measure resident memory on a coarse case. Consider fast multipole methods or domain reduction before increasing memory.

For jobs exceeding local capacity, benchmark a 16 vCPU / 64 GiB class worker against a 32 vCPU / 256 GiB class worker. Try a single L4 only when a supported OpenCL path is active. Verify the selected device and compare accuracy with a CPU double-precision reference. Measure full wall time including provisioning, transfers, assembly and solve. Rank by cost per converged case. Treat sizes as proposals pending current availability.

## Planned Google Cloud Batch workflow

1. Check project, region (prefer asia-southeast1), quotas, capacity and current prices. Use a dedicated least-privilege job identity. Stage immutable inputs and a pinned container with hashes.
2. Require an explicit spend ceiling, timeout, retry count and parallelism cap. Refuse submission if prices or bounds are missing. Reserve conservative costs for workers, retries, disks, logs, storage and transfers. Billing alerts can lag.
3. Partition by geometry and frequency block. Use Spot only for resumable tasks. Write checksummed outputs before marking a block complete. Avoid duplicate work on retries.
4. Verify expected block IDs, convergence, solver metadata and hashes before merging. Test cancellation and recovery with a mock backend first.
5. Retrieve results and confirm VM and disk cleanup after success, failure or cancellation. Apply defined storage retention and reconcile actual charges by job label before expanding a sweep.

See [Batch jobs](https://docs.cloud.google.com/batch/docs/create-run-job), [pricing](https://cloud.google.com/batch/pricing) and [GPU locations](https://docs.cloud.google.com/compute/docs/regions-zones/gpu-regions-zones).
