#!/usr/bin/env bash
# Chromium and what it needs from Ubuntu (action.yml beside this file, D-596).
#   install.sh key   the name of the saved copy in GitHub's cache
#   install.sh       install: from the saved packages in ~/wm-debs if they cover everything Playwright asks for, otherwise download as before and keep what came
# No "set -e": whatever goes wrong with the saved copy, the download below still runs. Only Playwright's own install can fail the job.
store="$HOME/wm-debs"

if [ "${1:-}" = key ]; then
  older="wm-debs-${ImageOS:-linux}-"
  version=$(python -m playwright --version 2>/dev/null | tr -cd '0-9.')   # another Playwright may ask for other packages
  echo "key=${older}${ImageVersion:-0}-${version:-0}" >> "$GITHUB_OUTPUT"
  echo "older=${older}" >> "$GITHUB_OUTPUT"
  exit 0
fi

# is every package Playwright asks for installed? Playwright's own dry run says so (it rehearses with apt: it changes nothing and asks no server).
# Anything else it prints, a changed wording too, means: download as before.
complete() {
  local said
  said=$(python -m playwright install-deps --dry-run chromium 2>&1) && grep -q "All system dependencies are installed" <<< "$said" && return 0
  echo "$said"
  return 1
}

# apt reads and writes the saved folder as its own download folder. It needs a "partial" folder inside, and it leaves that and a lock file that are
# root's, which the cache could not read: both are taken away after apt has run.
ready() { sudo mkdir -p "$store/partial"; }
tidy() { sudo rm -rf "$store/partial" "$store/lock"; }

mkdir -p "$store"
names=""
for f in "$store"/*.deb; do
  [ -e "$f" ] || continue
  if name=$(dpkg-deb -f "$f" Package 2>/dev/null); then names="$names $name"; else rm -f "$f"; fi
done
if [ -n "$names" ]; then
  echo "Installing from the saved copy:$names"
  # --no-download: apt takes the files that are there or does nothing at all (a newer version on Ubuntu's side, say). Given the files by their paths instead,
  # it goes to the server for its own copy of each.
  ready
  if ! sudo apt-get install -y --no-install-recommends --no-download -o Dir::Cache::archives="$store/" $names; then
    echo "::warning::The saved font packages did not install; downloading instead."
    rm -f "$store"/*.deb
  fi
  tidy
fi

if complete; then
  echo "Nothing is missing: Ubuntu's server is not asked."
  python -m playwright install chromium
  exit $?
fi

echo "Something Playwright asks for is not here: downloading."
# apt is told to download into the saved folder itself: some machines empty apt's usual folder as soon as they have installed from it
keep=/etc/apt/apt.conf.d/99zz-warmapper-keep
ready
printf 'Dir::Cache::archives "%s/";\nAPT::Keep-Downloaded-Packages "true";\n' "$store" | sudo tee "$keep" > /dev/null
python -m playwright install --with-deps chromium
status=$?
sudo rm -f "$keep"
tidy
if [ $status -eq 0 ] && compgen -G "$store/*.deb" > /dev/null; then
  echo "downloaded=true" >> "$GITHUB_OUTPUT"
  echo "Kept for later runs: $(ls "$store"/*.deb | wc -l) files"
fi
exit $status
