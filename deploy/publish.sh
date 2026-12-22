#!/usr/bin/env bash
# نشر DA3KSH Room على GitHub Pages في خطوة واحدة.
# الاستخدام:  GH_TOKEN=github_pat_xxx GH_USER=Hossam2x ./deploy/publish.sh [repo-name]
# التوكن لازم يكون عنده صلاحية: Contents = Read and write، Pages = Read and write، Administration = Read and write (عشان إنشاء الريبو).
set -euo pipefail

: "${GH_TOKEN:?لازم GH_TOKEN}"
: "${GH_USER:?لازم GH_USER}"
REPO="${1:-da3ksh-room}"
API="https://api.github.com"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "1) إنشاء الريبو $GH_USER/$REPO (لو مش موجود)"
code=$(curl -s -o /tmp/repo.json -w '%{http_code}' -X POST "$API/user/repos" \
  -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" \
  -d "{\"name\":\"$REPO\",\"description\":\"DA3KSH Room · بلايستيشن لاونج\",\"private\":false,\"has_issues\":false,\"has_wiki\":false}")
echo "   HTTP $code"
[ "$code" = "201" ] || [ "$code" = "422" ] || { cat /tmp/repo.json; exit 1; }

echo "2) رفع الملفات"
cd "$ROOT"
git init -q 2>/dev/null || true
git checkout -q -B main 2>/dev/null || git branch -M main
git add -A
git -c user.email="deploy@da3ksh.local" -c user.name="DA3KSH deploy" commit -qm "DA3KSH Room demo site" || echo "   (مفيش تغييرات جديدة)"
git remote remove origin 2>/dev/null || true
git remote add origin "https://x-access-token:$GH_TOKEN@github.com/$GH_USER/$REPO.git"
git push -q -f origin main
echo "   تم"

echo "3) تشغيل GitHub Pages على الفرع main"
curl -s -o /tmp/pages.json -w '   HTTP %{http_code}\n' -X POST "$API/repos/$GH_USER/$REPO/pages" \
  -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" \
  -d '{"source":{"branch":"main","path":"/"}}' || true

echo "4) لينك الموقع: https://$GH_USER.github.io/$REPO/"
echo "   (Pages بياخد دقيقة أو دقيقتين لحد ما يبقى شغال)"
