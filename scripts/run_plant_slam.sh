#!/usr/bin/env bash
set -euo pipefail

# 任意の上書き（環境変数で調整可能）
TOPIC_PREFIX="${TOPIC_PREFIX:-/camera}"
FPS="${FPS:-15}"
MIN_DEPTH="${MIN_DEPTH:-0.15}"
MAX_DEPTH="${MAX_DEPTH:-1.5}"
GRID_CELL="${GRID_CELL:-0.02}"
INLIERS="${INLIERS:-15}"
KPS="${KPS:-2500}"
RVIZ="${RVIZ:-true}"

echo "[run_plant_slam] prefix=$TOPIC_PREFIX fps=$FPS depth=[$MIN_DEPTH,$MAX_DEPTH] grid=$GRID_CELL inliers>=$INLIERS kps<=$KPS rviz=$RVIZ"

# 必要ならここで RealSense JSON の存在チェック等
# [[ -f "/home/fujino/realsense_small_object.json" ]] || echo "JSON missing (optional)"

# 起動
exec ros2 launch my_slam_bringup plant_slam.launch.py \
  topic_prefix:="$TOPIC_PREFIX" \
  fps:="$FPS" \
  min_depth:="$MIN_DEPTH" \
  max_depth:="$MAX_DEPTH" \
  grid_cell:="$GRID_CELL" \
  vis_min_inliers:="$INLIERS" \
  kp_max_features:="$KPS" \
  rtabmap_viz:="$RVIZ"
