# 15-commit GitHub publishing plan

Repository: `mmuneebazam/vendormind-ai`

1. `chore: scaffold VendorMind AI Odoo 19 addon` — manifest and package layout.
2. `feat: add vendor assessment model` — core assessment fields and sequence.
3. `feat: implement explainable vendor risk scoring` — formula, bands and validation.
4. `feat: extend supplier records with risk metrics` — latest score summary.
5. `feat: add vendor risk event register` — risk signal model.
6. `feat: add vendor quotation offer model` — offers and total calculation.
7. `feat: implement weighted quotation scoring` — price, lead time and quality.
8. `feat: add quotation comparison wizard` — best offer and explanation.
9. `feat: add vendor assessment views` — list/form/chatter.
10. `feat: add quotation and risk event views` — procurement screens.
11. `feat: add menus access rights and sequences` — app navigation and ACL.
12. `feat: add optional AI narrative service` — compatible endpoint and fallback.
13. `test: cover vendor risk and quote scoring` — TransactionCase tests.
14. `docs: document setup architecture and governance` — README and limitations.
15. `chore: prepare 19.0.1.0.0 release` — final review and release notes.

Make each commit after the corresponding milestone is implemented and reviewed. Do not create empty commits to simulate activity.

```powershell
git init
git branch -M main
git add __manifest__.py __init__.py models/__init__.py README.md
git commit -m "chore: scaffold VendorMind AI Odoo 19 addon"
# Stage each milestone's files and use the matching messages above.
git remote add origin https://github.com/mmuneebazam/vendormind-ai.git
git push -u origin main
```
If the GitHub repo already exists, check `git remote -v` before adding a remote.
