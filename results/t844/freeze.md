# T844 frozen configuration

- Plan: plan.md, approved 588c86aa; gate: gate.md (dad35b9f, reproduced).
- Binary: solver_t844/target/release/anneal_t844, sha256 d5bc1f2037bac00d1cd4f5c62b652a9199e0c5877959149f2300d29d09f14e51.
- Reference origin/main binary sha256 d8fc1fab54e88bfd7429f541286727ac1ae4538044e3634479df275f75956154 (byte-identical baseline, gate "main").
- Frozen config: temper [R=8, swap=10000, spacing=1.5], no joint move. Highest blind objective on the tune cipher (obj -247,656.66, acc .0946); the plan tunes by blind objective only.
- Budget: <= 512,000,000 move-attempts = 128 restarts x 500,000 sweeps x 8 replicas. R=8 consumes 8 move-attempts per sweep, so the cold anneal runs 500,000 sweeps (half of T618's 1,000,000) to stay inside the cap.
- Model: order 5, lambda 1.0, t0 2.0, t1 0.01, init noise 0.001, split-move share 0.1.
- Fitted on own ciphers only; no Voynich text is solved.
