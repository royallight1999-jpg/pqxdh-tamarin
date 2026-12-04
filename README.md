# A Faithful Tamarin Analysis of Signal's PQXDH
### Real Diffie–Hellman · Harvest-Now-Decrypt-Later · KEM Binding


[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24835041.svg)](https://doi.org/10.5281/zenodo.24835041)

**Author:** Najieb Tarhouni (AI-assisted; every claim is a machine-checked Tamarin result)
**Tooling:** tamarin-prover 1.12.0 · Maude 3.5.1
**Paper:** [`paper/pqxdh_tamarin.pdf`](paper/pqxdh_tamarin.pdf) · **ORCID:** [0009-0006-0682-8011](https://orcid.org/0009-0006-0682-8011)

## Why this exists

PQXDH has already been verified with ProVerif and CryptoVerif (Bhargavan, Jacomme, Kiefer, Schmidt — USENIX Security 2024). The existing Tamarin models leave gaps:

* Futivić (MSc thesis, Zagreb 2024) replaced the Diffie–Hellman operations with KEMs because verification with DH was too slow.
* Said, Naska, Morio, Künnemann (CCS 2026) extend X3DH models with ML-KEM keys. Their Signal authentication result does not cover a DH break before the responder completes.

This model keeps the protocol's real structure:

* **Real DH**, using Tamarin's built-in theory.
* **XEdDSA dual-use identity keys**: one secret serves both DH and signing.
* **All four PQXDH modes.**
* **A malicious key server.**
* **A harvest-now-decrypt-later (HNDL) adversary.** After `QBreak` it can take the discrete log of *every* curve key, which also lets it forge signatures.
* **Three KEM configurations**, selected with preprocessor flags:

| Config | Flags | Shared secret |
|---|---|---|
| `binding` | — | `kss(<m, pk>)` (ML-KEM: K = G(m ‖ H(ek))) |
| `nonbinding` | `-D=NONBINDING` | `kss(m)` |
| `nonbinding_kdfpk` | `-D=NONBINDING -D=KDFPK` | `kss(m)`, and the PQ public key is added to the KDF |

## Results (26 lemmas × 3 configurations, fully automatic)

✅ proved · ❌ counterexample · 🔎 trace exists (attack witness) · — no such trace

| Lemma | Meaning | binding | non-binding | non-binding + pk in KDF |
|---|---|:-:|:-:|:-:|
| `hndl_secrecy_A` | HNDL, Alice's view: if the quantum break comes after the session, only her PQ prekey matters | ✅ | ✅ | ✅ |
| `hndl_secrecy_B` | HNDL, Bob's view: only Bob's own PQ prekey matters | ✅ | ❌ | ✅ |
| `auth_B_pqkey` | Bob agrees with Alice on *which* PQ prekey was used | ✅ | ❌ | ✅ |
| `reencapsulation_attack` | Same SK, different PQ prekeys; only Alice's prekey is compromised | — | 🔎 | — |
| `hndl_reencapsulation_attack` | … plus a later quantum break: SK leaks although Bob's prekey was never compromised | — | 🔎 | — |
| `secrecy_A_classical`, `secrecy_B`, `auth_B`, `prekeys_authentic` | Classical secrecy (with KCI) and authentication | ✅ | ✅ | ✅ |
| `fs_A`, `fs_A_honest_opk` | Forward secrecy against an untrusted server and against an honest one | ✅ | ✅ | ✅ |
| `opk_substitution_fs_loss` | The unsigned OPK can be swapped by the server | 🔎 | 🔎 | 🔎 |
| `no_replay_with_opk`, `no_replay_with_pqopk` | Injective agreement holds when any one-time key is used | ✅ | ✅ | ✅ |
| `replay_without_onetime_keys` | Replay when no one-time key is used | 🔎 | 🔎 | 🔎 |
| `active_quantum_attack` | Quantum break before the session (a stated non-goal) | 🔎 | 🔎 | 🔎 |

The exact per-lemma output is in `results/SUMMARY.txt`. The full proof trees are in `results/proved_*.spthy`.

## Making real DH tractable (the methodological point)
Before these changes, precomputation took more than 15 minutes and proofs ran out of memory. After them, precomputation takes about 5 seconds:
1. **One variable-base exponentiation per rule** (`Alice_1…4`, `Bob_1…4`), with fresh-annotated state variables.
2. **Fresh-typed reveal rules** (`Out(~k)`) plus `[reuse]` typing lemmas.
3. **Signature checks by pattern matching** on `sign(<'ec', SPK>, ~ik)` instead of `Eq(verify(…))`.
4. **`'fresh'`/`'leaked'` flags** on one-time-key facts, so that the reveal rules cannot loop.

## Reproduce
```bash
# Linux / WSL
nix profile install nixpkgs#tamarin-prover nixpkgs#maude   # or the official releases
./run_all.sh                     # ≈ 15 min total, < 4 GB RAM
python3 paper/gen_paper.py       # rebuild the paper's results table from the logs
cd paper && latexmk -pdf pqxdh_tamarin.tex
```
To prove a single lemma: `CFG="-D=NONBINDING" ./run.sh hndl_secrecy_B 600`

## Not covered
Ephemeral-key/state reveal · the Double Ratchet / SPQR triple-ratchet continuation · deniability · the finer KEM binding notions of Cremers–Dax–Medinger.

## License
Model and scripts: MIT. Paper: CC BY 4.0.
