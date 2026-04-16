#!/usr/bin/env python3

import numpy as np
import cv2
from moviepy import VideoFileClip

def analyze_flickering():
    """Analyze the processed video for flickering issues"""

    video_path = "嘟嘟看电视_anti_detect_no_flicker.mp4"

    try:
        clip = VideoFileClip(video_path)
        print(f"Analyzing video: {clip.size[0]}x{clip.size[1]}, {clip.fps}fps, {clip.duration}s")

        # Sample frames at regular intervals
        frame_times = np.arange(0, min(clip.duration, 5), 1/clip.fps)  # First 5 seconds
        frame_means = []
        frame_stds = []

        print("\nAnalyzing frame statistics...")
        for i, t in enumerate(frame_times[:30]):  # First 30 frames
            frame = clip.get_frame(t)
            mean_val = np.mean(frame)
            std_val = np.std(frame)
            frame_means.append(mean_val)
            frame_stds.append(std_val)

            if i % 10 == 0:  # Print every 10th frame
                print(f"Frame {i:2d} (t={t:.2f}s): mean={mean_val:.2f}, std={std_val:.2f}")

        frame_means = np.array(frame_means)
        frame_stds = np.array(frame_stds)

        print(f"\nOverall statistics:")
        print(f"Mean values: min={frame_means.min():.2f}, max={frame_means.max():.2f}, std={frame_means.std():.2f}")
        print(f"Std values:  min={frame_stds.min():.2f}, max={frame_stds.max():.2f}, std={frame_stds.std():.2f}")

        # Check for significant variations that might cause flickering
        if frame_means.std() > 10:
            print("WARNING: High mean variation detected - likely causing brightness flickering")
        if frame_stds.std() > 10:
            print("WARNING: High std variation detected - likely causing contrast flickering")

        # Test specific functions that might cause flickering
        print("\nTesting individual frame processing...")

        # Check if the issue is in functions that still use per-frame randomness
        for i in range(5):
            t = i * 0.1
            frame = clip.get_frame(t)
            print(f"Frame at {t:.1f}s: shape={frame.shape}, mean={np.mean(frame):.2f}, min={frame.min()}, max={frame.max()}")

        clip.close()

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_flickering()