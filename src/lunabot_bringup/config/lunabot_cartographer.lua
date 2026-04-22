-- lunabot_cartographer.lua
-- Cartographer 2D SLAM configuration for Lunabot on the moon.
-- Sensor setup: 1× 2D LiDAR on /scan, odometry from Gazebo on /odom.
-- No IMU (use_imu_data = false).

include "map_builder.lua"
include "trajectory_builder.lua"

options = {
  map_builder                            = MAP_BUILDER,
  trajectory_builder                     = TRAJECTORY_BUILDER,

  -- TF frames
  map_frame                              = "map",
  tracking_frame                         = "base_footprint",  -- matches diff drive robot_base_frame
  published_frame                        = "odom",   -- publish map→odom
  odom_frame                             = "odom",
  provide_odom_frame                     = false,    -- Gazebo already provides odom TF

  publish_frame_projected_to_2d          = true,     -- keep robot on 2D plane

  use_pose_extrapolator                  = true,
  use_odometry                           = true,     -- use /odom topic
  use_nav_sat                            = false,
  use_landmarks                          = false,

  -- Sensor counts
  num_laser_scans                        = 1,        -- 1 × /scan
  num_multi_echo_laser_scans             = 0,
  num_subdivisions_per_laser_scan        = 1,
  num_point_clouds                       = 0,

  -- Timing
  lookup_transform_timeout_sec           = 0.5,
  submap_publish_period_sec              = 0.3,
  pose_publish_period_sec                = 5e-3,
  trajectory_publish_period_sec          = 30e-3,

  -- Sampling ratios
  rangefinder_sampling_ratio             = 1.0,
  odometry_sampling_ratio                = 1.0,
  fixed_frame_pose_sampling_ratio        = 1.0,
  imu_sampling_ratio                     = 1.0,
  landmarks_sampling_ratio               = 1.0,
}

-- ── 2D Map builder ──────────────────────────────────────────────────────────
MAP_BUILDER.use_trajectory_builder_2d   = true

-- ── 2D Trajectory builder ───────────────────────────────────────────────────
TRAJECTORY_BUILDER_2D.min_range                              = 0.1
TRAJECTORY_BUILDER_2D.max_range                              = 20.0
TRAJECTORY_BUILDER_2D.missing_data_ray_length                = 20.5
TRAJECTORY_BUILDER_2D.use_imu_data                           = false
TRAJECTORY_BUILDER_2D.use_online_correlative_scan_matching   = true

TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.linear_search_window     = 0.15
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.translation_delta_cost_weight = 10.0
TRAJECTORY_BUILDER_2D.real_time_correlative_scan_matcher.rotation_delta_cost_weight    = 1e-1

-- ── Pose graph ──────────────────────────────────────────────────────────────
POSE_GRAPH.optimize_every_n_nodes            = 20
POSE_GRAPH.constraint_builder.min_score      = 0.55
POSE_GRAPH.optimization_problem.huber_scale  = 1e2

return options
