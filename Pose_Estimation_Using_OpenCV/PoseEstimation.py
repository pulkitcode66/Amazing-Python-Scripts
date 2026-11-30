"""Display MediaPipe pose landmarks from a camera feed.

``landmark_to_pixel`` is the small, testable part of the script: normalized
landmark coordinates are truncated to the image's pixel grid. For example, a
landmark at ``(0.5, 0.25)`` in an image shaped ``(100, 200, 3)`` maps to
``(100, 25)``.
"""


def landmark_to_pixel(landmark, image_shape):
    """Return ``(x, y)`` for a landmark with normalized ``x`` and ``y`` fields.

    The supported input is a positive-height, positive-width image shape and a
    landmark whose coordinates are normalized to that image. Coordinates are
    converted with Python's ``int`` truncation, matching the original camera
    loop.
    """
    height, width = image_shape[:2]
    return int(landmark.x * width), int(landmark.y * height)


def run_camera(camera_index=0):
    """Run the original webcam display loop when its optional dependencies exist."""
    import time

    import cv2
    import mediapipe as mp

    mp_draw = mp.solutions.drawing_utils
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose()
    cap = cv2.VideoCapture(camera_index)
    previous_time = 0

    while True:
        success, image = cap.read()
        if not success:
            break
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = pose.process(image_rgb)

        if results.pose_landmarks:
            mp_draw.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            for landmark_id, landmark in enumerate(results.pose_landmarks.landmark):
                pixel = landmark_to_pixel(landmark, image.shape)
                print(landmark_id, landmark)
                cv2.circle(image, pixel, 5, (255, 255, 0), cv2.FILLED)

        current_time = time.time()
        fps = 1 / (current_time - previous_time) if previous_time else 0
        previous_time = current_time
        cv2.putText(image, str(int(fps)), (70, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
        cv2.imshow("Image", image)
        cv2.waitKey(1)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_camera()
