# Code Inutilisé

## Fonctions et méthodes non utilisées

### `main.py`
- `PhotoTwinApp`
  - `_handle_review_stopped`
  - `stop_similarity_process`

### `version.py`
- `get_version_info`
- `get_version_history`

## Résumé

### Nombre d'appels de chaque fonction

#### `main.py`
- `PhotoTwinApp`
  - `__init__`: 1 appel
  - `_configure_app_window`: 1 appel
  - `on_app_window_closing`: 1 appel
  - `verify_required_libraries`: 1 appel
  - `start_similarity_process`: 1 appel
  - `launch_similarity_analysis_worker`: 1 appel
  - `_check_user_inputs`: 1 appel
  - `_retrieve_image_file_paths`: 1 appel
  - `_move_image_to_archive`: 1 appel
  - `_refresh_progress_display`: 3 appels
  - `_handle_progress_update`: 1 appel
  - `update_ui`: 1 appel
  - `_on_duplicate_found`: 1 appel
  - `show_images_ui`: 1 appel
  - `_on_similarity_analysis_complete`: 1 appel
  - `complete_ui`: 1 appel
  - `_launch_similarity_review`: 1 appel
  - `_display_next_duplicate`: 1 appel
  - `_on_similarity_review_complete`: 1 appel
  - `_handle_review_stopped`: 1 appel
  - `stop_similarity_process`: 1 appel
  - `_conclude_similarity_process`: 1 appel

#### `version.py`
- `get_version`: 1 appel
- `get_version_info`: 0 appels
- `get_version_history`: 0 appels
- `format_version`: 1 appel

#### `utils/metadata_viewer.py`
- `__init__`: 1 appel

#### `utils/app_notifier.py`
- `__init__`: 1 appel
- `update_ui`: 1 appel

#### `ui/app_window_manager.py`
- `__init__`: 1 appel
- `_refresh_progress_display`: 3 appels

#### `core/image_similarity_worker.py`
- `__init__`: 1 appel
- `_retrieve_image_file_paths`: 1 appel

#### `config/constants.py`
- `format_version`: 1 appel
