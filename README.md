# MTG Card Scanner

A Python application that scans MTG cards using your webcam and stores the results in a CSV file. Uses image recognition to identify cards and the Scryfall API for card details.

## Features

- **Real-time card detection** using edge detection and contour analysis
- **Image recognition** using ORB feature matching against Scryfall card images
- **Automatic card lookup** via Scryfall API
- **Foiling detection** via user input (Yes/No prompt)
- **CSV export** with timestamp, card name, set, rarity, and foiling status
- **Fallback by name** - if image recognition fails, enter the card name manually
- **Image caching** - downloaded card images are cached locally for faster recognition

## How It Works

1. **Card Detection**: The scanner uses OpenCV edge detection and contour analysis to detect MTG cards in the camera frame
2. **Image Extraction**: When a card is detected, the image is extracted and perspective-corrected
3. **Feature Matching**: ORB (Oriented FAST and Rotated BRIEF) features are compared against Scryfall card images
4. **Card Lookup**: The best matching card's details are fetched from Scryfall API
5. **Foil Confirmation**: User confirms if the card is foiled or regular
6. **Storage**: Results are saved to a CSV file in the `scanned/` folder

## Requirements

- Python 3.8 or higher
- Webcam
- Internet connection (for Scryfall API)
- Windows, macOS, or Linux

## Installation

1. Clone or navigate to the project directory:
```bash
cd "c:\Users\lpjko\Documents\Coding\MTG Card scanner\MTG-Card-Scanner"
```

2. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

Note: On Linux, you may need to install additional system dependencies:
```bash
sudo apt-get install python3-tk python3-dev libatlas-base-dev libjasper-dev libtiff5 libjasper1 libharfbuzz0b libwebp6 libopenjp2-7 libtiff5
```

## Usage

1. Start the scanner:
```bash
python main.py
```

2. The application will open a window with your webcam feed

3. **Position the card**: Hold an MTG card in front of the camera
   - The card edges will be highlighted in green when detected
   - The card should be well-lit and fill a good portion of the frame

4. **Wait for recognition**:
   - The scanner detects the card boundary
   - Extracts and analyzes the card image
   - Attempts to match it against known cards
   - If successful, card details appear on screen

5. **Manual card entry** (if recognition fails):
   - Type the card name when prompted
   - Press Enter to search
   - The card will be looked up in Scryfall

6. **Confirm foiling status**:
   - When a card is found, you'll see: "Is this card FOIL? (Y/N)"
   - Press Y for foil cards, N for regular cards
   - The scan will be saved to `scanned/cards.csv`

7. **Continue or quit**:
   - The scanner returns to card detection mode
   - Press Q to quit the application

## Output

Results are saved to `scanned/cards.csv` with the following columns:

- **timestamp**: When the card was scanned (ISO format)
- **card_name**: Name of the MTG card
- **set_name**: Full name of the set
- **set_code**: Three-letter set code
- **collector_number**: Card number within the set
- **foil**: Whether the card is foiled (Yes/No)
- **card_id**: Unique Scryfall card ID
- **rarity**: Card rarity (common, uncommon, rare, mythic, special)

## Tips for Best Results

### Card Detection
- **Lighting**: Ensure good lighting on both the card and background
- **Contrast**: Best results with clear contrast between card and background
- **Distance**: Hold the card 6-12 inches from the camera
- **Angle**: Try different angles - the card doesn't need to be perfectly straight
- **Exposure**: Avoid reflections and glares on the card

### Recognition
- **Card clarity**: The more of the card artwork visible, the better
- **Popular cards**: Modern cards match better than very old cards
- **First attempt**: If recognition fails, try rotating or adjusting lighting
- **Manual fallback**: When in doubt, you can always type the card name

### Performance
- The scanner checks for cards every 5 frames to reduce CPU usage
- Detected cards have a 30-frame cooldown to avoid re-detection
- Card images are cached locally for faster repeated recognition

## Troubleshooting

### Camera not detected
- Ensure your webcam is connected and not in use by another application
- Check your webcam permissions in system settings

### Card not detected
- Ensure the card is well-lit and clearly visible
- Try adjusting the camera distance and angle
- The card should fill a reasonable portion of the frame
- Reduce background clutter

### Card not recognized
- Image recognition is not perfect - use manual entry
- Try different lighting or card angles
- Very old cards may not have good Scryfall images
- The fallback name search allows manual lookup

### Recognition is slow
- This is normal - feature matching takes a few seconds
- The scanner samples every 5 frames to balance speed and accuracy
- First-time downloads of card images may be slower

### Scryfall API errors
- Check your internet connection
- The API may be temporarily down (check https://scryfall.com/docs/api)
- Try again in a few moments

## File Structure

```
MTG-Card-Scanner/
├── main.py              # Main application entry point
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore file
├── README.md           # This file
├── src/
│   ├── __init__.py
│   ├── scanner.py      # Card detection and image extraction
│   ├── card_recognition.py  # Feature matching and card identification
│   ├── scryfall.py     # Scryfall API integration
│   └── storage.py      # CSV storage functionality
├── card_cache/         # Cached card images (created on first run)
└── scanned/            # Output folder (created on first run)
    └── cards.csv       # Scan results
```

## API Reference

### Scanner Class
- `start_camera()` - Initialize the webcam
- `capture_frame()` - Capture a single frame
- `detect_card_boundary(frame)` - Find card edges in frame
- `extract_card_image(frame, contour)` - Extract perspective-corrected card image
- `draw_card_outline(frame, contour)` - Draw card boundary on frame
- `stop_camera()` - Clean up resources

### CardRecognition Class
- `search_card_by_image(card_image)` - Identify card using image matching
- `search_card_by_name(card_name)` - Search for card by name (fallback)
- `_match_card_image(card_name, image, kp, des)` - Compare features with a specific card
- `_get_card_image(image_url, card_name)` - Download and cache card image

### CSVStorage Class
- `save_scan(card_data, is_foil)` - Save a scan to CSV
- `load_existing_scans()` - Read all existing scans
- `get_scan_count()` - Get total number of scans

## Known Limitations

- Recognition works best with cards from modern sets with high-quality artwork
- Very worn or damaged cards may not recognize well
- Foiling is determined by user input, not automatic visual detection
- Recognition is slower than barcode scanning but works with any MTG card format
- Performance varies with computer CPU speed
- Caching uses disk space (approximately 50KB per cached card image)

## Future Enhancements

- Neural network-based card recognition for higher accuracy
- Pre-loading popular card database
- Batch scanning mode for rapid entry
- Duplicate detection to prevent duplicate scans
- Statistics and analytics dashboard
- Web UI version
- Support for multiple sets database
- Real-time confidence score display

## License

This project is provided as-is for personal use.

## Support

For issues related to:
- **Scryfall API**: Visit https://scryfall.com/docs/api
- **OpenCV**: See https://docs.opencv.org/
- **Python**: See https://www.python.org/

## Version

Version 2.0 - Image Recognition Edition
