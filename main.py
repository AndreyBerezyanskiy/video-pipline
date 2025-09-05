import cv2
import ffmpeg
import numpy as np
import os

def is_blue_frame(frame, threshold=0.6):
    """Check if frame is mostly blue."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Define blue color range
    lower_blue = np.array([100, 80, 50])  
    upper_blue = np.array([130, 255, 255])

    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    ratio = np.sum(mask > 0) / mask.size

    return ratio > threshold

def check_blue_screen(video_path, check_duration=3):
    """Check few seconds video for blue screen."""
    cap = cv2.VideoCapture(video_path)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    frames_to_check = fps * check_duration
    blue_count = 0
    total_checked = 0

    while total_checked < frames_to_check:
        ret, frame = cap.read()
        if not ret:
            break
        if is_blue_frame(frame):
            blue_count += 1
        total_checked += 1

    cap.release()
    # If most of the checked frames are blue → consider it disclaimer
    return blue_count / max(1, total_checked) > 0.7  

def cut_video(input_path, output_path, start_sec=5):
    """Cut first N seconds from video"""
    (
        ffmpeg
        .input(input_path, ss=start_sec)
        .output(output_path, c="copy")
        .run(overwrite_output=True)
    )

def add_watermark(input_path, watermark_path, output_path, scale=(150, -1)):
    (
        ffmpeg
        .input(input_path)
        .overlay(
            ffmpeg.input(watermark_path).filter("scale", scale[0], scale[1]),
            x="W-w-20",  
            y="H-h-20" 
        )
        .output(output_path)
        .run(overwrite_output=True)
    )

if __name__ == "__main__":
    input_video = "input/test.mp4"
    watermark = "assets/watermark.png"
    cut_output = "output/cut.mp4"
    final_output = "output/final.mp4"

    os.makedirs("output", exist_ok=True)

    has_disclaimer = check_blue_screen(input_video, check_duration=3)

    if has_disclaimer:
        print("Blue disclaimer detected → cutting first 5 sec")
        cut_video(input_video, cut_output, start_sec=5)
    else:
        print("No blue disclaimer → keep original video")
        cut_output = input_video

    add_watermark(cut_output, watermark, final_output)
    print(f"Final video saved: {final_output}")
