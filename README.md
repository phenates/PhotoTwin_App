 # PhotoTwinApp Help

## Overview
PhotoTwinApp is designed to help you identify and manage similar images within a folder. It uses image hashes to compare files and detect duplicates or highly similar images, which can then be moved to an archive folder.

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

Vous pouvez maintenant copier ce texte et l'utiliser dans votre projet.