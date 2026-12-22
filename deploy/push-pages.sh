#!/usr/bin/env bash
# يرفع الموقع على ريبو موجود بالفعل ويشغّل Pages ويتأكد إن اللينك بيفتح.
# الاستخدام: GH_TOKEN=xxx GH_USER=xxx ./deploy/push-pages.sh [repo] [branch]
set -euo pipefail
: "${GH_TOKEN:?لازم GH_TOKEN}"
: "${GH_USER:?لازم GH_USER}"
REPO="${1:-da3ksh-room}"
BRANCH="${2:-main}"
API="https://api.github.com"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "1) رفع الملفات على $GH_USER/$REPO ($BRANCH)"
cd "$ROOT"
git init -q 2>/dev/null || true
git checkout -q -B "$BRANCH" 2>/dev/null || git branch -M "$BRANCH"
git add -A
git -c user.email="deploy@da3ksh.local" -c user.name="DA3KSH deploy" commit -qm "DA3KSH Room demo site" || echo "   (مفيش تغييرات)"
git remote remove origin 2>/dev/null || true
git remote add origin "https://x-access-token:$GH_TOKEN@github.com/$GH_USER/$REPO.git"
git push -q -f origin "$BRANCH" && echo "   تم الرفع"

echo "2) تشغيل GitHub Pages"
code=$(curl -s -o /tmp/pages.json -w '%{http_code}' -X POST "$API/repos/$GH_USER/$REPO/pages" \
  -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" \
  -d "{\"source\":{\"branch\":\"$BRANCH\",\"path\":\"/\"}}")
echo "   HTTP $code $(head -c 200 /tmp/pages.json)"
if [ "$code" != "201" ] && [ "$code" != "409" ] && [ "$code" != "422" ]; then echo "   فشل تشغيل Pages"; fi

echo "3) استنى النشر"
URL="https://$GH_USER.github.io/$REPO/"
for i in $(seq 1 40); do
  sleep 10
  c=$(curl -s -o /tmp/site.html -w '%{http_code}' "$URL" || echo 000)
  if [ "$c" = "200" ] && grep -q "DA3KSH" /tmp/site.html; then
    echo "   اللينك شغال: $URL"
    exit 0
  fi
  echo "   محاولة $i: HTTP $c"
done
echo "   لسه مش شغال، شوف حالة Pages: $API/repos/$GH_USER/$REPO/pages"
