#!/usr/bin/env bash
# Compile-verify all Arduino sketches in the monorepo (no IDE sync, no upload).
#
# Usage:
#   bash bash/check_all.sh           # verify all ESP32 and Mega 2560 sketches
#   bash bash/check_all.sh esp32     # verify ESP32 sketches only
#   bash bash/check_all.sh mega      # verify Mega 2560 sketches only

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if ! command -v arduino-cli >/dev/null 2>&1; then
  if [[ -x "/home/kanine/arduino-local/bin/arduino-cli" ]]; then
    export PATH="${PATH}:/home/kanine/arduino-local/bin"
  fi
fi

FILTER="${1:-all}"
case "${FILTER}" in
  all|esp32|mega) ;;
  -h|--help)
    echo "Usage: bash bash/check_all.sh [all|esp32|mega]"
    exit 0
    ;;
  *)
    echo "Unknown filter: ${FILTER} (expected: all | esp32 | mega)" >&2
    exit 1
    ;;
esac

declare -a TEMP_SECRETS=()
cleanup() {
  for f in "${TEMP_SECRETS[@]}"; do
    rm -f "${f}"
  done
}
trap cleanup EXIT INT TERM

PASS=0
FAIL=0
declare -a FAILED_SKETCHES=()

while IFS= read -r ino_file; do
  dir="$(dirname "${ino_file}")"
  rel="${dir#"${REPO_ROOT}/"}"
  name="$(basename "${dir}")"

  case "${rel}" in
    ESP32_dev/*) [[ "${FILTER}" == "mega"  ]] && continue ;;
    Mega_2560/*) [[ "${FILTER}" == "esp32" ]] && continue ;;
    *) continue ;;
  esac

  # If a sketch has secrets.h.example but no local secrets.h, create a temporary
  # copy for compile verification and remove it on exit.
  if [[ ! -f "${dir}/secrets.h" && -f "${dir}/secrets.h.example" ]]; then
    cp "${dir}/secrets.h.example" "${dir}/secrets.h"
    TEMP_SECRETS+=("${dir}/secrets.h")
  fi

  printf "[check] %-28s ... " "${rel}"
  if output=$(bash "${SCRIPT_DIR}/deploy.sh" "${name}" --no-sync --no-upload 2>&1); then
    echo "PASS"
    PASS=$((PASS + 1))
  else
    echo "FAIL"
    echo "${output}" | sed 's/^/  /'
    FAIL=$((FAIL + 1))
    FAILED_SKETCHES+=("${rel}")
  fi
done < <(find "${REPO_ROOT}" \
  -not -path "${REPO_ROOT}/.git/*" \
  -not -path "${REPO_ROOT}/bash/*" \
  -name "*.ino" | sort)

echo ""
echo "Summary: ${PASS} passed, ${FAIL} failed."
if ((FAIL > 0)); then
  printf 'Failed:\n'
  printf '  - %s\n' "${FAILED_SKETCHES[@]}"
  exit 1
fi
