

 
# PhotoTwin App ![](icon.ico) 

## Overview
PhotoTwin is a user-friendly application designed to help users identify and manage similar images within a given folder. By utilizing image hashes to compare files, the application detects duplicate or highly similar images and moves them to a the dedicated "archive_PhotoTwin" folder.

## How It Works
PhotoTwinApp uses image hashes to compare images in a selected folder. It calculates a similarity score between images and allows users to decide whether to archive similar images. The application provides a graphical interface for easy interaction and customization.

## Key Features
- **Graphical Interface**: Easily select the image folder through an intuitive interface.
- **Similarity Detection**: Utilizes image hashes and a similarity score to compare images.
- **Visualization and Choice**: Displays similar images side by side for informed decision-making.
- **Automated Archiving**: Moves selected images to an archive folder for better organization.
- **Customization**: Adjust the similarity threshold according to your needs.

## How to Use
1. **Select Image Folder**: Click the "Select Image Folder" button to choose the folder containing your images.
2. **Adjust Settings**: Modify the threshold and hash size as needed.
3. **Start Finding Similarity**: Click the "Start Finding Similarity" button to begin the process.
4. **Review and Archive**: Review the displayed similar images and choose to archive or skip them.

## Dependencies
- OpenCV (cv2)
- NumPy
- Pillow

## License
[License type, if applicable]

Voici le texte complet du fichier README au format Markdown, regroupé dans une seule fenêtre pour que vous puissiez le copier facilement :

```markdown
# PhotoTwin App

PhotoTwin is a user-friendly application designed to help users identify and manage similar images within a given folder. By utilizing image hashes to compare files, the application detects duplicate or highly similar images and moves them to a dedicated archive folder.

## Key Features

- **Graphical Interface**: Easily select the image folder through an intuitive interface.
- **Similarity Detection**: Utilizes image hashes and a similarity score to compare images.
- **Visualization and Choice**: Displays similar images side by side for informed decision-making.
- **Automated Archiving**: Moves selected images to an archive folder for better organization.
- **Customization**: Adjust the similarity threshold according to your needs.
- **Keyboard Shortcuts**:
  - Left Arrow: Archive the left image.
  - Right Arrow: Archive the right image.
  - Down Arrow: Skip the current operation.

## Requirements

- Python 3.x
- OpenCV (`cv2`)
- NumPy
- Pillow

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/phototwin.git
   cd phototwin
   ```

2. Install the required libraries:
   ```bash
   pip install opencv-python numpy pillow
   ```

## Usage

1. Run the application:
   ```bash
   python phototwin.py
   ```

2. Select a folder containing your images using the graphical interface.
3. Adjust the similarity threshold and comparison resolution as needed.
4. Click "Start Finding Similarity" to begin detecting similar images.
5. Review the displayed images and choose to archive one of them or skip to the next detection.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## License

This project is licensed under the [License type, if applicable].

## Contact

For any questions or issues, please refer to the documentation or contact support.

Thank you for using PhotoTwin!
```


# PhotoTwinApp User Guide

## Description

PhotoTwinApp is a user-friendly application designed to help users identify and manage similar images within a given folder. By utilizing image hashes to compare files, the application detects duplicate or highly similar images and moves them to a dedicated archive folder.

## Key Features

- **Graphical Interface**: Easily select the image folder through an intuitive interface.
- **Similarity Detection**: Utilizes image hashes and a similarity score to compare images.
- **Visualization and Choice**: Displays similar images side by side for informed decision-making.
- **Automated Archiving**: Moves selected images to an archive folder for better organization.
- **Customization**: Adjust the similarity threshold according to your needs.

## How It Works

PhotoTwinApp uses image hashes to compare images in a selected folder. It calculates a similarity score between images and allows users to decide whether to archive similar images. The application provides a graphical interface for easy interaction and customization.

## Getting Started

### Step-by-Step Guide

1. **Select a Folder**: Use the graphical interface to select the folder containing your images.
2. **Configure Settings**: Adjust the similarity threshold and comparison resolution according to your needs.
3. **Start the Process**: Click "Start Finding Similarity" to begin detecting similar images.
4. **View and Decide**: Similar images will be displayed side by side. You can choose to move one of them to the archive folder or skip to the next detection.
5. **Archive Images**: Selected images will be moved to the 'archive_PhotoTwin' folder for better organization.

## User Interface

- **Controls**:
  - **Select Image Folder**: Opens a dialog to select the folder containing images.
  - **Start Finding Similarity**: Begins the process of detecting similar images.
  - **Status**: Displays the current status of the application.

- **Settings**:
  - **Similarity Threshold**: Adjust the threshold for detecting similar images.
  - **Comparison Resolution**: Set the resolution for comparing images.
  - **Image Display Dim.**: Set the display dimensions for images.

- **Log**: Displays log messages and status updates.

- **Image Display**: Shows similar images side by side with their similarity score.

## Tips for Using PhotoTwinApp

- **Adjust the Threshold**: Start with the default similarity threshold and adjust it based on your needs. A higher threshold will result in fewer matches, while a lower threshold will detect more similar images.
- **Experiment with Resolution**: The comparison resolution affects the accuracy of similarity detection. Higher resolution may provide better accuracy but can be slower.
- **Review Images Carefully**: Before archiving, review the images to ensure they are indeed similar and not needed.

## Troubleshooting

- **Missing Libraries**: If you encounter missing libraries, install them using the command provided in the error message.
- **Performance Issues**: If the application is slow, try reducing the comparison resolution or processing fewer images at a time.

## Contact

For any questions or issues, please contact the support team at [support@phototwinapp.com](mailto:support@phototwinapp.com).