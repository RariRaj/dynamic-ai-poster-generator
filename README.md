# Dynamic AI Personalized Poster Generator

A Python-based application for generating personalized event posters, invitations and greeting cards using dynamic user inputs, optional reference photographs and AI image generation through FreeLLMAPI.

The application combines a Gradio interface, MediaPipe background removal, Pillow image preprocessing and Cloudflare FLUX.2 image generation models. Users can create different posters without modifying the source code.

## 1. Project objective

The original application generated personalized posters using a hardcoded prompt, a fixed reference photograph, fixed output dimensions and a predefined filename. This enhancement converts that implementation into a reusable, modular application with runtime configuration and a graphical user interface.

## 2. Features

- Dynamic event name, person or organizer name, date, time, venue and contact information.
- Custom greeting messages, color themes, design styles and additional instructions.
- Optional reference photograph upload (PNG, JPEG or WebP).
- Optional automatic portrait background removal using MediaPipe Selfie Segmenter.
- Preservation of existing image transparency and aspect-ratio-preserving resizing.
- Dynamic prompt construction with empty optional fields omitted.
- Text-only and reference-guided generation through the enhanced FreeLLMAPI gateway.
- Selectable image model and portrait, square or landscape dimensions.
- Prompt preview without consuming image generation quota.
- Generated poster preview, download and PNG output with automatically generated filenames.
- Input validation, API error handling and generation duration reporting.
- Modular Python backend with automated test scripts.

## 3. Previous implementation vs. current implementation

| Feature | Previous implementation | Dynamic implementation |
| --- | --- | --- |
| Event information | Hardcoded prompt | User-provided fields |
| Reference image | Fixed local path | Optional uploaded photograph |
| Background removal | Separate manual script | Integrated optional preprocessing |
| Prompt | Manually edited | Generated at runtime |
| Image model | Configuration only | User-selectable with configured default |
| Dimensions | Fixed configuration | User-selectable sizes |
| Output filename | Fixed | Sanitized event/name, timestamp and random ID |
| Interface | Command-line script | Gradio web interface |
| Backend | Individual functions | Reusable orchestration pipeline |
| Validation | Basic checks | Event, model, size and image validation |
| Testing | Individual preprocessing and API tests | Additional module and mocked integration tests |

No additional TypeScript gateway changes were required for this dynamic enhancement. It reuses the reference-image support implemented in the earlier FreeLLMAPI development phase.

## 4. Architecture

```mermaid
flowchart TD
    A[Gradio user interface] --> B[Poster pipeline]
    B --> C[Input validation]
    C --> D[Dynamic prompt builder]
    C --> E{Reference image supplied?}
    E -->|Yes| F[Optional MediaPipe background removal]
    F --> G[Pillow resizing and Base64 encoding]
    E -->|No| H[Text-only request]
    D --> I[Poster generation service]
    G --> I
    H --> I
    I --> J[Enhanced FreeLLMAPI gateway]
    J --> K[Cloudflare image generation model]
    K --> J
    J --> L[Decode image response]
    L --> M[Unique filename and PNG output]
    M --> N[Preview and download in Gradio]
```

The Python application communicates with the gateway using `POST /v1/images/generations`. The enhanced gateway authenticates the unified API key, selects an eligible route and converts reference-image requests into the provider-specific format. Cloudflare performs the actual image generation remotely; a local GPU is not required for this workflow.

## 5. Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.11 | Application and orchestration |
| Gradio | Local web interface |
| MediaPipe | Portrait segmentation |
| NumPy | Confidence-mask processing |
| Pillow | Image decoding, alpha channels, resizing and PNG output |
| Requests | HTTP communication with the gateway |
| python-dotenv | Environment configuration |
| FreeLLMAPI | Unified API authentication, routing and provider forwarding |
| Cloudflare Workers AI / FLUX.2 | Remote image generation |
| unittest.mock | Mocking external API requests in tests |
| Git and GitHub | Version control |

OpenCV is not directly required by the implemented Python image-processing pipeline.

## 6. Project structure

```text
reference_poster_generation/
├── app.py
├── main.py
├── config.py
├── check_transparency.py
├── services/
│   ├── __init__.py
│   ├── prompt_builder.py
│   ├── input_validation.py
│   ├── background_removal.py
│   ├── image_preprocessing.py
│   ├── poster_generator.py
│   ├── output_manager.py
│   └── poster_pipeline.py
├── test_prompt_builder.py
├── test_input_validation.py
├── test_background_removal.py
├── test_dynamic_poster_generator.py
├── test_output_manager.py
├── test_poster_pipeline.py
├── test_poster_generator.py
├── test_preprocessing.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Local runtime directories/files (excluded from Git): `.env`, `.venv/`, `models/`, `inputs/` and `outputs/`. Create or restore these during setup.

## 7. Installation and configuration

### Prerequisites

- Python 3.11 (developed with Python 3.11.9).
- Git.
- An authorized, running FreeLLMAPI instance containing the earlier reference-image enhancement (branch `feature/reference-image-generation` in the development environment).
- A valid unified gateway API key and configured Cloudflare Workers AI credentials with available quota.
- MediaPipe Selfie Segmenter model file for automatic background removal.

**Gateway dependency:** An unmodified FreeLLMAPI installation is not assumed to support the custom `input_image` field. The Python repository does not contain the modified gateway source. Obtain the approved enhanced gateway separately before attempting reference-guided generation.

### Clone the repository

Copy the clone URL from this repository's **Code** button and run the following, replacing the placeholder with the actual URL:

```powershell
git clone <repository-url> reference_poster_generation
cd reference_poster_generation
```

If you already have the project locally, skip cloning.

### Create a virtual environment (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The requirements file should include `pillow`, `requests`, `python-dotenv`, `mediapipe`, `numpy` and `gradio`. For reproducibility, record the tested dependency versions from the working environment before distributing a pinned requirements file.

### Configure environment variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` locally:

```dotenv
GATEWAY_BASE_URL=http://127.0.0.1:3001/v1
GATEWAY_API_KEY=your_gateway_api_key
IMAGE_MODEL=@cf/black-forest-labs/flux-2-klein-4b
OUTPUT_WIDTH=576
OUTPUT_HEIGHT=1024
MAX_REFERENCE_SIZE=511
REQUEST_TIMEOUT=180
```

Replace the placeholder with your authorized unified gateway key. Never commit the actual `.env` file. `REQUEST_TIMEOUT` is in seconds; the model and dimensions are defaults that the UI can override.

### Set up the segmentation model

```powershell
New-Item -ItemType Directory -Force models, inputs, outputs
```

Obtain the compatible MediaPipe Selfie Segmenter `.tflite` model from the approved existing background-removal project or the [official MediaPipe Image Segmenter documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter). Place the compatible model at:

```text
models/selfie_segmenter.tflite
```

The implementation expects the single foreground-confidence mask of the selfie segmentation model, not an arbitrary multi-class segmentation model. In `config.py`, the default segmentation threshold is `0.5`.

For the existing background-removal and legacy preprocessing tests, restore the authorized sample images expected by those scripts, including `inputs/person.jpg` and, where required, `inputs/person_no_bg.png`. Personal photographs are intentionally not included in this repository.

### Start the gateway

Start the approved enhanced FreeLLMAPI instance using its own setup instructions. Confirm that Cloudflare is connected and that the selected model has available quota.

```powershell
Test-NetConnection 127.0.0.1 -Port 3001
```

A successful TCP check confirms connectivity only, not authentication or provider availability.

### Launch the application

```powershell
python app.py
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860) in your browser. The application is configured for local use (`share=False`).

## 8. How to use the application

1. Optionally upload a reference photograph and choose whether to remove its background.
2. Enter the event name (required) and any relevant optional event information.
3. Choose a design style, color theme, model and poster dimensions.
4. Click **Preview Prompt** and expand **View Generated Prompt** to review the instructions.
5. Click **Generate Poster** to submit the request to FreeLLMAPI.
6. Inspect the generated image and verify all text and reference-image quality.
7. Download the poster. A PNG copy is also saved in `outputs/`.

### Example inputs (illustrative)

| Field | Example |
| --- | --- |
| Event name | International Yoga Day |
| Name | Trainer: Alex |
| Date | 21 June 2027 |
| Time | 7:00 AM to 8:30 AM |
| Venue | Green Wellness Studio, Gurgaon |
| Message | Breathe, Stretch and Balance |
| Theme | Natural green and beige |
| Style | Elegant |
| Model | FLUX.2 Klein 4B |
| Dimensions | Portrait (576 × 1024) |
| Reference image | An authorized portrait |
| Background removal | Enabled |

For a greeting card without a photograph, leave the image and unnecessary date, time or venue fields empty. These are example inputs, not verified live output results.

## 9. Implementation details

### Dynamic prompt builder — `services/prompt_builder.py`

`build_prompt()` accepts event details, design preferences and a reference-image flag. It strips whitespace, excludes empty optional fields and constructs the prompt using Python f-strings. It instructs the image model to preserve supplied wording and avoid inventing missing information.

### Input validation — `services/input_validation.py`

Validates the required event name, application-level text-length limits, model and size allowlists, and optional image files. Image validation checks actual format, file size (10 MiB maximum), dimensions (up to 4096 × 4096), animation and decodability using Pillow. These are local application policies, not universal provider limits. Date and time are free-text fields, not calendar-validated values.

### Background removal — `services/background_removal.py`

Uses the pretrained MediaPipe Selfie Segmenter on CPU. Converts the image to RGB, prepares a contiguous NumPy array and obtains the foreground-confidence mask. A threshold of 0.5 converts the confidence mask into an alpha mask:

```python
binary_mask = np.where(confidence_mask > threshold, 255, 0).astype(np.uint8)
```

Alpha 255 represents opaque foreground; alpha 0 represents transparent pixels. The module rejects fully transparent images and skips segmentation if transparency is already present. Existing transparency alone does not prove that a background has been removed correctly.

### Image preprocessing — `services/image_preprocessing.py`

Validates the uploaded file, applies EXIF orientation correction, converts to RGBA, optionally removes the background and resizes using Pillow's LANCZOS resampling while preserving aspect ratio. The configured maximum reference side is 511 pixels in this project. It then encodes PNG bytes as a Base64 data URI:

```text
data:image/png;base64,...
```

This is a project preprocessing setting rather than a claim that every model has the same input-size requirement.

### Poster generation — `services/poster_generator.py`

Accepts a dynamic prompt, optional reference image, model, width and height. Sends a JSON request with the unified gateway key in the Authorization header, handles failures and decodes the returned `data[0].b64_json` into image bytes. `save_poster()` validates that the returned image can be decoded and saves it as PNG.

### Output manager — `services/output_manager.py`

Sanitizes event/person names for filenames and combines them with a timestamp and eight hexadecimal characters from a random UUID. This reduces the likelihood of overwriting previous posters; it does not provide an absolute collision guarantee.

Example:

```text
outputs/international_yoga_day_alex_20261207_180530_a4b82c91.png
```

### Integrated pipeline — `services/poster_pipeline.py`

`create_personalized_poster()` orchestrates validation, prompt construction, optional image preprocessing, generation, filename creation and saving. It returns the output path, generated prompt, requested model/size, reference-image flag, background-removal request flag and elapsed time.

### Gradio interface — `app.py`

Uses `gr.Blocks`, input components and button callbacks. The preview callback builds a prompt without an image generation request. The generation callback calls the reusable pipeline and returns a poster preview, downloadable file, prompt and status summary. Generation concurrency is limited to one execution at a time for this event.

`main.py` is retained as the earlier command-line workflow. Its legacy fixed-image configuration may require local sample files.

## 10. Supported generation settings

The application's initial model allowlist is:

| Model | Identifier |
| --- | --- |
| FLUX.2 Klein 4B | `@cf/black-forest-labs/flux-2-klein-4b` |
| FLUX.2 Klein 9B | `@cf/black-forest-labs/flux-2-klein-9b` |
| FLUX.2 Dev | `@cf/black-forest-labs/flux-2-dev` |
| Automatic routing | `auto` |

| Orientation | Requested dimensions |
| --- | --- |
| Portrait | 576 × 1024 |
| Square | 1024 × 1024 |
| Landscape | 1024 × 576 |

The available provider routes and actual accepted/returned dimensions depend on the gateway, model and quota. The allowlist and mocked request tests do not prove that every combination works live. `auto` delegates model selection to the gateway; the UI reports the requested model, not a verified actual model identity.

## 11. API integration

**Method:** `POST`
**Local endpoint:** `http://127.0.0.1:3001/v1/images/generations`
**Authentication:** `Authorization: Bearer <unified-gateway-key>`
**Content type:** `application/json`

Illustrative request with a reference image (Base64 placeholder is not a valid executable image):

```json
{
  "model": "@cf/black-forest-labs/flux-2-klein-4b",
  "prompt": "Create a personalized International Yoga Day poster...",
  "input_image": "data:image/png;base64,...",
  "size": "576x1024",
  "n": 1,
  "response_format": "b64_json"
}
```

For text-only generation, omit `input_image`. This field is a custom extension to the earlier gateway's image-generation endpoint, not a standard OpenAI image-generation parameter. The enhanced Cloudflare FLUX.2 adapter forwards the prompt and binary reference image using multipart form data (`input_image_0`). The Python client uses only the unified gateway key; provider credentials remain in the gateway.

## 12. Automated testing

Run the following commands from the activated virtual environment:

```powershell
python test_prompt_builder.py
python test_input_validation.py
python test_background_removal.py
python test_dynamic_poster_generator.py
python test_output_manager.py
python test_poster_pipeline.py
```

| Test script | Checks | Recorded status |
| --- | ---: | --- |
| `test_prompt_builder.py` | 4 | Results not recorded here |
| `test_input_validation.py` | 13 | Results not recorded here |
| `test_background_removal.py` | 6 | Passed (reported) |
| `test_dynamic_poster_generator.py` | 8 | Passed (reported) |
| `test_output_manager.py` | 7 | Results not recorded here |
| `test_poster_pipeline.py` | 10 | Results not recorded here |
| **Total** | **48** | **14 explicitly confirmed passing checks** |

The integrated pipeline import and Gradio interface operation were also confirmed during development. Mocked API tests validate request construction and response handling without consuming provider quota; they do not validate live provider output. Background-removal tests include local model inference and require the model and sample portrait. The older `test_poster_generator.py` and `test_preprocessing.py` are retained as additional regression scripts; they are not included in the 48-check total.

### Live acceptance testing

With the enhanced gateway running, verify an event poster with a portrait, a different event with changed dimensions, and a text-only poster. Check the returned image dimensions, reference-image resemblance, spelling, date/time accuracy, output filenames and download functionality. Record actual results before marking these checks as passed.

## 13. Troubleshooting

| Issue | Suggested action |
| --- | --- |
| HTTP 401 | Verify the unified gateway key and authentication settings. |
| HTTP 429 | Check available provider quota or rate limits; retry after capacity becomes available. |
| Connection refused | Ensure the gateway is running and the configured port is correct. |
| Request timeout | Check gateway/provider logs and connectivity; avoid unnecessary repeated requests. |
| Segmentation model not found | Restore `models/selfie_segmenter.tflite`. |
| No foreground detected | Try a clear portrait or disable automatic background removal. |
| Incorrect text in generated poster | Inspect the prompt and verify the output; regenerate only if appropriate. |
| Gradio port in use | Stop the other instance or configure a different local port. |

## 14. Security and privacy

- Keep actual API keys, tokens, `.env`, private input photographs and generated personal images out of Git history.
- Use authorized reference photographs only. Generation sends the event details and processed photograph to the external image provider through the gateway.
- The Gradio app is intended for local use, not public or multi-tenant deployment. File-upload limits and blocked paths are configured, but they do not constitute a complete production security review.
- Keep internship-related source code in an approved private repository and share it only with authorized reviewers.
- Review staged files and previous commits for credentials before pushing. Rotate any credentials that have been exposed.

## 15. Current status and future improvements

The dynamic Python backend and Gradio interface have been implemented during the development walkthrough. The original static reference-guided generation was successful. Live verification of the new dynamic workflow across all supported settings is not documented as completed here.

Future improvements:

- Complete and record live generation and remaining automated test results.
- Add deterministic Pillow text rendering for critical names, dates, times and contact information.
- Improve portrait mask edges and evaluate segmentation quality.
- Report the actual routed model and returned image dimensions in the UI.
- Integrate the reusable Python pipeline with VS Code Chat through an MCP tool (proposed, not implemented).
- Add dependency pinning, automated CI testing and stronger production security controls.

AI-generated text and facial resemblance are not guaranteed. Always review the final poster before publication.

## 16. References

- [Gradio documentation](https://www.gradio.app/docs)
- [MediaPipe Image Segmenter](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter)
- [Pillow documentation](https://pillow.readthedocs.io/)
- [Cloudflare Workers AI documentation](https://developers.cloudflare.com/workers-ai/)

## 17. Project access

Developed as part of an AI infrastructure and Agentic AI internship project. Intended for authorized development and mentor review. Repository access and redistribution are subject to the applicable project confidentiality and organizational requirements.

## Cloud Deployment

The Dynamic AI Poster Generator is deployed on Render using a two-service architecture.

### Live Application

https://dynamic-ai-poster-generator-ooaa.onrender.com

The application requires authentication for authorized access.

### Deployment Architecture

```text
User / Browser
      |
      v
Gradio Application (Render)
      |
      |-- Dynamic Prompt Builder
      |-- MediaPipe Background Removal
      |-- Reference Image Preprocessing
      |
      v
Enhanced FreeLLMAPI Gateway (Render)
      |
      |-- Authentication
      |-- Model Routing
      |-- Quota Management
      |
      v
Cloudflare Workers AI
      |
      v
Generated Poster
```

### Deployment Configuration

- Hosting platform: Render
- Deployment method: Docker
- Instance type: Free
- Python version: 3.11.9
- MediaPipe version: 0.10.21
- NumPy version: 1.26.4
- OpenCV Contrib version: 4.11.0.86
- Gradio version: 6.33.0
- Deployment branch: `feature/render-deployment`

### Deployment Challenges and Solutions

| Challenge | Solution |
|---|---|
| Gateway connectivity failure | Configured the remote Render gateway URL |
| HTTP 401 authentication error | Configured the correct unified API key |
| Provider content-safety rejection | Implemented custom exception handling |
| Missing Linux library `libGLESv2.so.2` | Migrated to Docker and installed Linux system dependencies |
| MediaPipe native CPU detection crash | Used compatible MediaPipe, NumPy and OpenCV versions |
| Model unavailable in GitHub | Automated official model download with SHA-256 verification |

### Security Measures

- Environment-based credential configuration
- Gradio login authentication
- Restricted gateway endpoints
- Reference-image validation
- Request size and concurrency restrictions
- Automatic cache cleanup
- Exclusion of secrets and personal images from version control
- Cloudflare quota management

### Testing Results

- Six automated Python service tests passed.
- Local end-to-end poster generation succeeded.
- Cloud gateway authentication was verified.
- Cloud-based text-to-image generation succeeded.
- Cloud-based reference-image generation succeeded.
- Complete poster generation through the deployed Gradio application succeeded.

### Known Limitations

- Free Render instances may experience cold-start delays.
- Image generation depends on available Cloudflare inference quota.
- AI-generated text may contain spelling or typography errors.
- Provider safety filters may reject certain image and prompt combinations.
- The deployment is intended for a controlled demonstration rather than large-scale production use.

### Future Enhancements

- Hybrid AI artwork generation with Pillow-based accurate text rendering.
- Custom font selection and poster layout controls.
- Improved typography and text placement.
