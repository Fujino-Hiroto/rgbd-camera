#!/bin/bash
# ===========================================
# RealSense Align + Remap 実験スクリプト
# ===========================================

STAMP=$(date +%Y%m%d_%H%M)
OUT=~/runs/align_test_${STAMP}
mkdir -p "$OUT"
exec > >(tee "$OUT/terminal_log.txt") 2>&1


# 設定をバックアップ
cp ~/ws_slam/src/my_slam_bringup/params/*.yaml "$OUT" 2>/dev/null || true
cp ~/ws_slam/src/my_slam_bringup/launch/rtabmap_test.launch.py "$OUT" 2>/dev/null || true

echo "📁 実験フォルダ: $OUT"
echo "✅ setup.bash をsourceしていることを確認して進めてください"

# ====== 手動チェック案内 ======
echo ""
echo "① RealSense接続確認:  rs-enumerate-devices"
echo "② トピック確認:        ros2 topic list | grep camera"
echo "③ Align確認:            ros2 topic hz /camera/aligned_depth_to_color/image_raw"
echo "④ Remap確認:            ros2 topic info /rtabmap/rgbd_sync/rgb/image"
echo "⑤ 同期確認:             ros2 topic echo /rtabmap/rgbd_sync/rgbd_image"
echo ""

# ====== Launch + Bag Record 同時起動 ======
echo "🚀 RTAB-Map起動 + bag記録を開始します..."
echo "(終了するには Ctrl+C を2回)"

ros2 bag record -o "$OUT/bag" \
    /camera/color/image_raw \
    /camera/aligned_depth_to_color/image_raw \
    /camera/color/camera_info \
    /rtabmap/rgbd_sync/rgbd_image \
    /rtabmap/odom \
    /rtabmap/mapData \
    &
BAG_PID=$!

ros2 launch my_slam_bringup rtabmap_test.launch.py viz:=true

# 終了処理
kill $BAG_PID 2>/dev/null
echo "🧾 bag記録終了。保存先: $OUT"
