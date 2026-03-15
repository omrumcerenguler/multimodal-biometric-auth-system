# Git Sync Notes

## Local work'u koruyarak upstream'den güncel alma

Her zaman once kendi degisikliklerini kaydet:

```bash
git status
git add .
git commit -m "WIP: local snapshot"
git push origin improve/biometric-auth
```

Sonra sadece upstream'i cek:

```bash
git fetch upstream
```

Farki once incele:

```bash
git log --oneline --left-right HEAD...upstream/improve/biometric-auth
git diff --stat HEAD..upstream/improve/biometric-auth
```

Merge edeceksen:

```bash
git merge upstream/improve/biometric-auth
```

Cakisma olursa dosyalari duzelt, sonra:

```bash
git add .
git commit
git push origin improve/biometric-auth
```

Not:

- `origin` = senin GitHub repon
- `upstream` = arkadasinin/orijinal repo
- Emin degilsen `git pull` yerine once `git fetch upstream` kullan
