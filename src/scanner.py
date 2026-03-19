import cv2
import numpy as np


class Scanner:
    """Handles webcam capture and card image detection for MTG cards."""

    def __init__(self):
        self.camera = None
        self.fps = 30
        self.frame_width = 1280
        self.frame_height = 720

    def start_camera(self):
        """Initialize and return the webcam capture object."""
        self.camera = cv2.VideoCapture(0)

        if not self.camera.isOpened():
            raise RuntimeError(
                "Failed to open webcam. Ensure your camera is connected."
            )

        # Set camera resolution
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        self.camera.set(cv2.CAP_PROP_FPS, self.fps)

        return self.camera

    def capture_frame(self):
        """
        Capture a single frame from the webcam.
        Returns the frame or None if capture fails.
        """
        if self.camera is None:
            raise RuntimeError("Camera not initialized. Call start_camera() first.")

        ret, frame = self.camera.read()
        if not ret:
            return None

        return frame

    def detect_card_boundary(self, frame):
        """
        Detect card boundary in the frame using edge detection.
        Returns the largest rectangular contour representing the card.
        """
        if frame is None:
            return None

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Edge detection
        edges = cv2.Canny(blurred, 50, 150)

        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None

        # Find the largest rectangular contour
        largest_contour = None
        largest_area = 0

        for contour in contours:
            area = cv2.contourArea(contour)

            # Filter by area (card should be reasonably sized)
            if area < 5000:  # Minimum area
                continue

            # Approximate the contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Check if it's a quadrilateral (4 corners)
            if len(approx) == 4 and area > largest_area:
                largest_contour = approx
                largest_area = area

        return largest_contour

    def extract_card_image(self, frame, contour):
        """
        Extract the card image from the frame using the detected contour.
        Returns the extracted and perspective-corrected card image.
        """
        if frame is None or contour is None:
            return None

        # Get the bounding rectangle
        pts = contour.reshape(4, 2)

        # Order points: top-left, top-right, bottom-right, bottom-left
        rect = self._order_points(pts)

        # Calculate the width and height of the new image
        width_a = np.sqrt(
            ((rect[2][0] - rect[3][0]) ** 2) + ((rect[2][1] - rect[3][1]) ** 2)
        )
        width_b = np.sqrt(
            ((rect[1][0] - rect[0][0]) ** 2) + ((rect[1][1] - rect[0][1]) ** 2)
        )
        max_width = max(int(width_a), int(width_b))

        height_a = np.sqrt(
            ((rect[1][0] - rect[2][0]) ** 2) + ((rect[1][1] - rect[2][1]) ** 2)
        )
        height_b = np.sqrt(
            ((rect[0][0] - rect[3][0]) ** 2) + ((rect[0][1] - rect[3][1]) ** 2)
        )
        max_height = max(int(height_a), int(height_b))

        # Destination points for perspective transform
        dst = np.array(
            [
                [0, 0],
                [max_width - 1, 0],
                [max_width - 1, max_height - 1],
                [0, max_height - 1],
            ],
            dtype=np.float32,
        )

        # Get perspective transform matrix
        M = cv2.getPerspectiveTransform(rect.astype(np.float32), dst)

        # Apply perspective transform
        warped = cv2.warpPerspective(frame, M, (max_width, max_height))

        # Resize to standard card size (Magic cards are roughly 3.5" x 2.5")
        # Using approximate ratio of 2.5:1.7 (width:height)
        standard_width = 350
        standard_height = 240
        card_image = cv2.resize(warped, (standard_width, standard_height))

        return card_image

    @staticmethod
    def _order_points(pts):
        """Order points in clockwise order starting from top-left."""
        rect = np.zeros((4, 2), dtype=np.float32)

        # Sum of coordinates to find top-left and bottom-right
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]  # Top-left
        rect[2] = pts[np.argmax(s)]  # Bottom-right

        # Difference of coordinates to find top-right and bottom-left
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]  # Top-right
        rect[3] = pts[np.argmax(diff)]  # Bottom-left

        return rect

    def stop_camera(self):
        """Clean up webcam resources."""
        if self.camera is not None:
            self.camera.release()
            cv2.destroyAllWindows()

    def draw_crosshairs(self, frame):
        """Draw crosshairs at the center of the frame."""
        height, width = frame.shape[:2]
        center_x, center_y = width // 2, height // 2

        # Vertical line
        cv2.line(
            frame, (center_x, center_y - 50), (center_x, center_y + 50), (0, 255, 0), 2
        )
        # Horizontal line
        cv2.line(
            frame, (center_x - 50, center_y), (center_x + 50, center_y), (0, 255, 0), 2
        )

        return frame

    def draw_card_outline(self, frame, contour):
        """Draw the detected card outline on the frame."""
        if contour is None:
            return frame

        cv2.drawContours(frame, [contour], 0, (0, 255, 0), 2)
        return frame
