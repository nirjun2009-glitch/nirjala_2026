# AutoDRIVE F1TENTH Autonomous Racing — Track 5 (`Track5_F1Tenth.fbx`)

Single-vehicle ROS 2 Humble autonomous racing pipeline for **Track 5 (`Track5_F1Tenth.fbx`)** in AutoDRIVE Simulator, covering:
- **Mapping** (`slam_toolbox` + zero-drift `map`-frame occupancy grid)
- **Global Path Planning** (Wall-distance-weighted 8-connected Dijkstra)
- **Path Smoothing** (Douglas-Peucker simplification + $C^1$ PCHIP spline + clearance refinement)
- **Closed-Loop Control** (Pure Pursuit + Smith command-history delay prediction + feedforward speed PID)
- **Verified Evidence** (10-lap collision-free stability run, sub-21 s fastest-lap run, videos, and ROSBags)
Youtube video link[https://youtu.be/C8lhlDAX_Gs]
---

## Single-Car Benchmark Results

| Evaluation | Laps Completed | Recorded Lap Times (s) | Best Lap | Safety / Accuracy | Artifacts |
|---|---:|---|---:|---|---|
| **Test 1 — 10-Lap Stability** | **10 / 10** | `28.450`, `28.300`, `28.300`, `28.500`, `28.500`, `28.200`, `28.300`, `28.300`, **`28.150`**, `28.250` | **`28.150 s`** | **0 collisions** (`0.177 m` min clearance, `0.106 m` RMS CTE) | [`results/test1_10laps_run.log`](results/test1_10laps_run.log) · [`videos/06_screencast_1car_10laps_hud.mp4`](videos/06_screencast_1car_10laps_hud.mp4) · [`rosbags/track5_test1_10laps_20261215_015528/`](rosbags/track5_test1_10laps_20261215_015528/) |
| **Test 2 — Fastest Lap** | **5 / 5** | `21.250`, **`20.900`**, `20.950`, `20.950`, `21.000` | **`20.900 s`** | **0 collisions** (`0.138 m` min clearance, `0.126 m` RMS CTE) | [`results/test2_fastest_lap_run.log`](results/test2_fastest_lap_run.log) · [`videos/05_test2_fastest_lap.mp4`](videos/05_test2_fastest_lap.mp4) · [`rosbags/track5_test2_fastest_lap_20261214_234545/`](rosbags/track5_test2_fastest_lap_20261214_234545/) |

---

## Video Walkthroughs

1. [`videos/01_mapping.mp4`](videos/01_mapping.mp4) — Progressive LiDAR occupancy mapping of Track 5 (`0.05 m/px`)
2. [`videos/02_path_planning.mp4`](videos/02_path_planning.mp4) — Euclidean distance transform wall-clearance field and Dijkstra centerline extraction
3. [`videos/03_path_smoothing.mp4`](videos/03_path_smoothing.mp4) — Douglas-Peucker + PCHIP spline smoothing vs raw discrete path
4. [`videos/04_test1_10laps_stability.mp4`](videos/04_test1_10laps_stability.mp4) — Full 10-lap stability telemetry plot replay (`28.150 s` best, 0 collisions)
5. [`videos/05_test2_fastest_lap.mp4`](videos/05_test2_fastest_lap.mp4) — Speed, steering, throttle, and fastest-lap replay (`20.900 s`)
6. [`videos/06_screencast_1car_10laps_hud.mp4`](videos/06_screencast_1car_10laps_hud.mp4) — Full 10-lap live AutoDRIVE Simulator screen recording (cropped cleanly to simulator viewport) with synced live speed (`m/s`), all 10 lap times, and fastest lap (`28.150 s`) HUD

---

## Repository Structure

```text
├── config/
│   ├── track5_pid_test1.yaml              # 10-lap stability tuning (base_speed 1.25 m/s)
│   └── track5_pid_test2.yaml              # Fastest-lap tuning (base_speed 1.95 m/s)
├── maps/
│   ├── Track5_Map.{pgm,yaml}              # slam_toolbox occupancy map (218 x 359 @ 0.05 m/px)
│   ├── Track5_ExactMap*.{pgm,yaml}        # Zero-drift map-frame occupancy grid (260 x 400 @ 0.05 m/px)
│   └── start_pose.json                    # Track 5 start/finish coordinates
├── results/
│   ├── test1_10laps_run.log               # Complete 10-lap terminal output
│   ├── test2_fastest_lap_run.log          # Fastest-lap 5-lap terminal output
│   ├── track5_exact_check.png             # LiDAR-vs-grid alignment check
│   └── track5_path_comparison.png         # Raw vs smoothed racing line comparison
├── ros2_nodes/
│   ├── global_planner_node.py             # Inflated-grid, EDT-weighted 8-connected Dijkstra
│   ├── path_smoother_node.py              # Douglas-Peucker + PCHIP + iterative clearance refinement
│   └── pid_controller_node.py             # Smith-predictor Pure Pursuit + curvature speed profiler
├── rosbags/
│   ├── README.md                               # Detailed topic counts, durations & replay guide
│   ├── track5_test1_10laps_20261215_015528/    # 22.7 MiB, 283.8 s, 41,240 msgs
│   └── track5_test2_fastest_lap_20261214_234545/ # 11.7 MiB, 118.7 s, 20,223 msgs
├── scripts/
│   ├── install_unity_hub.sh
│   ├── overlay_1car_screencast_hud.py
│   ├── render_1car_10laps_video.py
│   ├── render_videos.py
│   └── run_pid_test.sh
├── src/
│   ├── make_walled_map.py                 # Adds virtual start-line wall to ensure full-loop planning
│   └── slam_explorer.py                   # Follow-the-Gap + Disparity Extender mapping driver
├── unity_setup/
│   └── SetupTrack5.cs                     # Unity Editor scene setup for Track5_F1Tenth
├── videos/                                # All 6 demonstration MP4 videos (incl. live simulator screencast)
└── waypoints/
    ├── raw_path.csv                       # 676 Dijkstra waypoints
    └── smoothed_path.csv                  # 386 PCHIP waypoints (closed to 398 points at runtime)
```

---

## Methodology Highlights

1. **Mapping & Localization Alignment (`src/slam_explorer.py`, `src/make_walled_map.py`):**
   - Autonomous exploration via Disparity Extender + Follow-the-Gap (`half_w = 0.45 m`, safety bubble `0.48 m`) with a 3-ray minimum filter to preserve thin barrier endpoints.
   - Built both `Track5_Map` (`slam_toolbox`) and zero-drift `Track5_ExactMap` directly in the simulator `map` frame (`[-6.5, -10.0, 0]`), then placed a virtual start/finish barrier (`Track5_ExactMap_clean_walled.pgm`) to force full-circuit Dijkstra traversal.

2. **Global Planning & PCHIP Smoothing (`ros2_nodes/global_planner_node.py`, `ros2_nodes/path_smoother_node.py`):**
   - `robot_radius = 0.40 m` obstacle inflation + Euclidean Distance Transform centering cost (`centering_weight = 14.0`) generates `676` centerline waypoints from `(0.650, 7.660)` to `(-0.650, 7.660)`.
   - Douglas-Peucker (`epsilon = 0.15 m`) + `PchipInterpolator` (`10 pts/m`) + local clearance refinement (`safety_radius = 0.18 m`) creates `386` monotonic waypoints (398 closed-loop points with a `3°` bridge joint kink).

3. **Latency-Compensated Control (`ros2_nodes/pid_controller_node.py`):**
   - Compensates the AutoDRIVE ROS 2 bridge + actuator latency (`pipeline_delay_sec = 0.35 s`) by integrating a sub-stepped bicycle model across the recent steering command buffer (`_lookup_steer_at`) before computing Pure Pursuit steering (`wheelbase_m = 0.33 m`, `min_lookahead_m = 0.80–0.85 m`, `max_steering_rate = 10.0 rad/s`).
   - Longitudinal control combines curvature-lookahead target speed scheduling (`speed_lookahead_m = 1.0 m`, `curvature_gain = 0.8`) with feedforward throttle (`0.056–0.058` per m/s) and positive minimum throttle (`0.055–0.070`).

---

## Quick Run Usage

```bash
# Run Test 1 (10-lap stability + rosbag recording)
bash scripts/run_pid_test.sh config/track5_pid_test1.yaml

# Run Test 2 (Fastest lap + rosbag recording)
bash scripts/run_pid_test.sh config/track5_pid_test2.yaml
```

---

## ROSBags
Detailed per-topic message counts, sizes, durations, and replay commands are documented in [`rosbags/README.md`](rosbags/README.md):

| ROSBag | Duration | Size | Total Msgs | Key Topics Recorded | Result |
|---|---:|---:|---:|---|---|
| [`rosbags/track5_test1_10laps_20261215_015528/`](rosbags/track5_test1_10laps_20261215_015528/) | `283.8 s` | `22.7 MiB` | `41,240` | `/lidar` (`2,136`), `/ips`, `/imu`, `/throttle_command`, `/steering_command`, `/tf` | **10/10 laps**, best **`28.150 s`**, 0 collisions |
| [`rosbags/track5_test2_fastest_lap_20261214_234545/`](rosbags/track5_test2_fastest_lap_20261214_234545/) | `118.7 s` | `11.7 MiB` | `20,223` | `/lidar` (`1,106`), `/ips`, `/imu`, `/throttle_command`, `/steering_command`, `/tf` | **5/5 laps**, best **`20.900 s`**, 0 collisions |
