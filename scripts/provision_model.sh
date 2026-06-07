#!/usr/bin/env bash
# provision_model.sh — push the Qwen2.5-VL-7B Genie bundle into the MyAI app and wire it up.
#
# Run this AFTER (re)installing the app, whenever the model is missing from the app's
# files dir (a fresh install / uninstall wipes it). Requires: adb root (engineering device),
# the extracted bundle on the host, and QAIRT 2.45 v79 libs already pushed to the device.
#
# Usage:  bash scripts/provision_model.sh
#
# Verified working 2026-06-05 on Snapdragon 8 Elite (SM8750, Hexagon v79), QAIRT 2.45.0.260326.

set -euo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'

ADB="${ADB:-/c/Users/vsahni/AppData/Local/Android/Sdk/platform-tools/adb.exe}"
PKG="com.sparq.myai"
DEV_TMP="/data/local/tmp/genie"          # staging area (survives app reinstall)
APP_DIR="/data/data/${PKG}/files"
MODEL_DIR="${APP_DIR}/model"

echo "==> adb root"
"$ADB" root >/dev/null 2>&1; sleep 2

# 1. Ensure the staging bundle exists on device (pushed once; reused across reinstalls)
echo "==> checking staged bundle at ${DEV_TMP}/bundle"
COUNT=$("$ADB" shell "ls ${DEV_TMP}/bundle 2>/dev/null | wc -l" | tr -d '\r')
if [ "${COUNT:-0}" -lt 15 ]; then
  echo "ERROR: staged bundle missing/incomplete (${COUNT} files). Re-push it first:"
  echo "  adb push <host>/qwen_vl_bundle/qwen2_5_vl_7b_instruct-...-8_elite ${DEV_TMP}/bundle"
  exit 1
fi

# 2. Launch once so the app's files dir exists, then stop it
echo "==> ensure app files dir exists"
"$ADB" shell "monkey -p ${PKG} 1" >/dev/null 2>&1 || true; sleep 2
"$ADB" shell "am force-stop ${PKG}"

# 3. Copy bundle into app-private storage (app uid can't read /data/local/tmp at runtime)
echo "==> copying bundle into ${MODEL_DIR}"
"$ADB" shell "mkdir -p ${MODEL_DIR} && cp ${DEV_TMP}/bundle/* ${MODEL_DIR}/"

# 4. The app validates 3 config filenames; map the bundle's names to them
echo "==> creating app-expected config filenames"
"$ADB" shell "cd ${MODEL_DIR} && cp -f img-enc-htp.json imager-encoder-veg.json && cp -f text-encoder.json text-encoder-lut.json"
# text-generator.json already has the right name

# 5. Rewrite relative asset paths -> absolute (app process has no usable CWD)
echo "==> rewriting config paths to absolute"
"$ADB" shell "cd ${MODEL_DIR} && for f in imager-encoder-veg.json text-encoder-lut.json text-generator.json genie_config.json; do
  sed -i 's#\"\\([A-Za-z0-9_]*\\.bin\\)\"#\"${MODEL_DIR}/\\1\"#g; s#\"\\(tokenizer\\.json\\)\"#\"${MODEL_DIR}/\\1\"#g; s#\"\\(embedding_weights\\.raw\\)\"#\"${MODEL_DIR}/\\1\"#g; s#\"\\(htp_backend_ext_config\\.json\\)\"#\"${MODEL_DIR}/\\1\"#g' \$f
done"

# 6. Write the service config the runtime reads from the app files dir
echo "==> writing llm_service_config.json"
"$ADB" shell "cat > ${APP_DIR}/llm_service_config.json << 'EOF'
{
  \"model_type\": \"qwen\",
  \"model_config_dir\": \"${MODEL_DIR}\",
  \"prompt_builder_type\": \"chatml\"
}
EOF"

# 7. Fix ownership + SELinux context so the untrusted_app domain can read everything
echo "==> fixing ownership + SELinux context"
OWNER=$("$ADB" shell "stat -c %U /data/data/${PKG}" | tr -d '\r')
"$ADB" shell "chown -R ${OWNER}:${OWNER} ${APP_DIR} && restorecon -R ${APP_DIR} && chmod -R 755 ${APP_DIR}"

# 8. Grant the on-device tool permissions (calendar/contacts)
"$ADB" shell "pm grant ${PKG} android.permission.READ_CALENDAR" 2>/dev/null || true
"$ADB" shell "pm grant ${PKG} android.permission.READ_CONTACTS" 2>/dev/null || true

echo "==> done. Launch the app; T3 replies now run on the Qwen2.5-VL-7B NPU model."
echo "    Verify init:  adb logcat -c; (open app); adb logcat -d | grep GENIE_LMM | tail"
echo "    Expect:       'Pipeline initialized successfully'"
