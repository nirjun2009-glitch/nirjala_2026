# ROS 2 Bags — Track 5 Single-Car (`Track5_F1Tenth.fbx`, ROS 2 Humble SQLite3 `.db3`)

Both runs were recorded live from the AutoDRIVE Simulator (`F1TENTH_Track5`) using `ros2 bag record` in ROS 2 Humble (`sqlite3` storage format) for single-vehicle (`f1tenth_1`) testing.

---

## Summary Table

| ROSBag Directory | Test / Configuration | Duration | Size | Total Messages | Best Lap / Result |
|---|---|---:|---:|---:|---|
| [`track5_test1_10laps_20261215_015528/`](track5_test1_10laps_20261215_015528/) | **Test 1 — 1-Car 10-Lap Stability** | `283.8 s` | `22.7 MiB` | `41,240` | **10/10 laps**, best **`28.150 s`**, 0 collisions (`0.177 m` min clearance, `0.106 m` RMS CTE) |
| [`track5_test2_fastest_lap_20261214_234545/`](track5_test2_fastest_lap_20261214_234545/) | **Test 2 — 1-Car Fastest Lap** | `118.7 s` | `11.7 MiB` | `20,223` | **5/5 laps**, best **`20.900 s`**, 0 collisions (`0.138 m` min clearance, `0.126 m` RMS CTE) |

---

## Detailed Topic Breakdown per Bag

### 1. `track5_test1_10laps_20261215_015528/` (`22.7 MiB`, `283.8 s`, `41,240` msgs)
Full 10-lap stability run (`config/track5_pid_test1.yaml`, `base_speed: 1.25 m/s`, 0 collisions, `2,136` LiDAR scans):
- `/autodrive/f1tenth_1/lidar` (`sensor_msgs/msg/LaserScan`): `2,136` msgs
- `/autodrive/f1tenth_1/ips` (`geometry_msgs/msg/Point`): `2,136` msgs
- `/autodrive/f1tenth_1/imu` (`sensor_msgs/msg/Imu`): `2,136` msgs
- `/autodrive/f1tenth_1/throttle_command` (`std_msgs/msg/Float32`): `5,668` msgs
- `/autodrive/f1tenth_1/steering_command` (`std_msgs/msg/Float32`): `5,668` msgs
- `/tf` (`tf2_msgs/msg/TFMessage`): `23,496` msgs

### 2. `track5_test2_fastest_lap_20261214_234545/` (`11.7 MiB`, `118.7 s`, `20,223` msgs)
High-speed 5-lap fastest-lap run (`config/track5_pid_test2.yaml`, `base_speed: 1.95 m/s`, fastest lap `20.900 s`, `1,106` LiDAR scans):
- `/autodrive/f1tenth_1/lidar` (`sensor_msgs/msg/LaserScan`): `1,106` msgs
- `/autodrive/f1tenth_1/ips` (`geometry_msgs/msg/Point`): `1,106` msgs
- `/autodrive/f1tenth_1/imu` (`sensor_msgs/msg/Imu`): `1,106` msgs
- `/autodrive/f1tenth_1/throttle_command` (`std_msgs/msg/Float32`): `2,369` msgs
- `/autodrive/f1tenth_1/steering_command` (`std_msgs/msg/Float32`): `2,370` msgs
- `/tf` (`tf2_msgs/msg/TFMessage`): `12,166` msgs

---

## How to Inspect or Replay Any Bag (ROS 2 Humble)

```bash
# Inspect topics and message statistics
ros2 bag info rosbags/track5_test1_10laps_20261215_015528

# Replay LiDAR, IPS, IMU, and control commands into RViz2
ros2 bag play rosbags/track5_test1_10laps_20261215_015528
```
