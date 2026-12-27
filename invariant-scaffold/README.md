# invariant-scaffold

Anchor/Solidity invariant test scaffolds for the checks small teams skip: signer, PDA/ownership, CPI/external-call target, upgrade authority, oracle staleness. Generates spec JSON plus Anchor `.invariant.spec.ts` or Foundry `.t.sol` templates.

```bash
git clone https://github.com/Growther99/auditagent && cd auditagent
python3 invariant-scaffold/invariant_scaffold.py --stack anchor --name Vault --outdir /tmp/inv
```
