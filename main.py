#!/usr/bin/env python3
"""
MTG Card Scanner
Scan MTG cards using a webcam and store results in CSV format.
Uses image recognition to identify cards from Scryfall database.
"""

import cv2
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from scanner import Scanner
from card_recognition import CardRecognition
from storage import CSVStorage


def draw_text(
    frame, text, position, font_scale=0.7, color=(255, 255, 255), thickness=2
):
    """Helper function to draw text on frame."""
    cv2.putText(
        frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness
    )
    return frame


def display_card_info(frame, card_data, is_checking=False):
    """Display card information on the frame."""
    height, width = frame.shape[:2]

    # Semi-transparent overlay for text background
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (width - 10, 200), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    # Card information
    y_offset = 40
    draw_text(frame, f"Card: {card_data['name']}", (20, y_offset), color=(0, 255, 0))
    draw_text(
        frame,
        f"Set: {card_data['set_name']} ({card_data['set_code']})",
        (20, y_offset + 30),
    )
    draw_text(
        frame,
        f"#{card_data['collector_number']} - {card_data['rarity']}",
        (20, y_offset + 60),
    )

    if is_checking:
        draw_text(
            frame,
            "Is this card FOIL? (Y/N)",
            (20, y_offset + 90),
            color=(0, 255, 255),
            font_scale=0.9,
        )

    return frame


def run_scanner():
    """Main application loop."""
    scanner = Scanner()
    recognizer = CardRecognition()
    storage = CSVStorage("scanned")

    print("=" * 60)
    print("MTG Card Scanner - Image Recognition")
    print("=" * 60)
    print("Controls:")
    print("  - Point camera at MTG card")
    print("  - Wait for card detection")
    print("  - Press Y for foil or N for non-foil")
    print("  - Type card name if recognition fails")
    print("  - Press Q to quit")
    print(f"\nResults will be saved to: {os.path.abspath('scanned/cards.csv')}")
    print("=" * 60)

    try:
        # Initialize camera
        print("\nStarting camera...")
        scanner.start_camera()

        looking_for_foil = False
        current_card = None
        detection_cooldown = 0
        frame_count = 0

        while True:
            # Capture frame
            frame = scanner.capture_frame()
            if frame is None:
                continue

            frame_count += 1

            # Detect card boundary
            if (
                not looking_for_foil and frame_count % 5 == 0
            ):  # Check every 5 frames for performance
                contour = scanner.detect_card_boundary(frame)

                # Draw outline if card detected
                if contour is not None:
                    frame = scanner.draw_card_outline(frame, contour)

                # Try to extract and recognize card
                if contour is not None and detection_cooldown <= 0:
                    print("\n[CARD DETECTED] Extracting image...")
                    card_image = scanner.extract_card_image(frame, contour)

                    if card_image is not None and card_image.size > 0:
                        print("Recognizing card from image...")
                        card_info = recognizer.search_card_by_image(card_image)

                        if card_info:
                            current_card = card_info
                            detection_cooldown = 30  # Cooldown to prevent re-detection
                            looking_for_foil = True

                            print(
                                f"✓ Found: {card_info['name']} ({card_info['set_code']})"
                            )
                        else:
                            print(
                                "✗ Card not recognized. Type card name (case-insensitive):"
                            )
                            try:
                                card_name = input("Card name: ").strip()
                                if card_name:
                                    card_info = recognizer.search_card_by_name(
                                        card_name
                                    )
                                    if card_info:
                                        current_card = card_info
                                        detection_cooldown = 30
                                        looking_for_foil = True
                                        print(
                                            f"✓ Found: {card_info['name']} ({card_info['set_code']})"
                                        )
                                    else:
                                        print(
                                            f"✗ Card '{card_name}' not found in Scryfall"
                                        )
                            except KeyboardInterrupt:
                                pass

            # Add instruction text
            if not looking_for_foil:
                cv2.putText(
                    frame,
                    "Point at MTG card (Q to quit)",
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2,
                )
            else:
                frame = display_card_info(frame, current_card, is_checking=True)

            # Decrement cooldown
            if detection_cooldown > 0:
                detection_cooldown -= 1

            # Display frame
            cv2.imshow("MTG Card Scanner", frame)

            # Handle key presses
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                print("\nQuitting...")
                break

            elif key == ord("y") and looking_for_foil:
                # Save as foil
                success = storage.save_scan(current_card, is_foil=True)
                if success:
                    print(f"✓ Saved: {current_card['name']} (FOIL)")
                looking_for_foil = False
                current_card = None
                detection_cooldown = 0

            elif key == ord("n") and looking_for_foil:
                # Save as non-foil
                success = storage.save_scan(current_card, is_foil=False)
                if success:
                    print(f"✓ Saved: {current_card['name']} (Regular)")
                looking_for_foil = False
                current_card = None
                detection_cooldown = 0

        # Cleanup
        scanner.stop_camera()
        print(f"\nTotal scans recorded: {storage.get_scan_count()}")
        print(f"Results saved to: {os.path.abspath('scanned/cards.csv')}")

    except KeyboardInterrupt:
        print("\nInterrupted by user")
        scanner.stop_camera()
    except Exception as e:
        print(f"Error: {e}")
        scanner.stop_camera()
        sys.exit(1)


if __name__ == "__main__":
    run_scanner()
