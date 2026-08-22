import cv2
import os

video_path = "videos/crowd.mp4"

print("Looking for:", os.path.abspath(video_path))

video = cv2.VideoCapture(video_path)

if not video.isOpened():
    print("❌ ERROR: Video could not be opened.")
    print("Check the video filename and folder.")
    exit()

print("✅ Video opened successfully!")

while True:
    ret, frame = video.read()

    if not ret:
        print("Video finished.")
        break

    cv2.imshow("CrowdShield", frame)

    key = cv2.waitKey(25)

    if key == ord("q"):
        break

video.release()
cv2.destroyAllWindows()