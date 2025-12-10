# Audio Transformation & Visualization

## New Files Added

```
audio-quality-analyzer-main/
├── audio_transformer.py      # Transformation engine
├── audio_visualizer.py       # Visualization module
├── transform_visualize.py    # Example usage script
└── requirements_updated.txt  # Updated dependencies
```

## Installation

```bash
# Install new dependencies
pip install noisereduce matplotlib

# Or install all from updated requirements
pip install -r requirements_updated.txt
```

## Quick Start

**Full pipeline (noise removal + gain + high boost):**
```bash
python transform_visualize.py --input audio.wav --full-pipeline
```

**Custom transformations:**
```bash
# High gain, moderate high boost
python transform_visualize.py --input audio.wav --gain 10 --boost 8

# Only noise removal
python transform_visualize.py --input audio.wav --gain 0 --boost 0

# Skip noise reduction
python transform_visualize.py --input audio.wav --no-noise
```

## Output

Creates `output/` directory with:
- `transformed_audio.wav` - Processed audio
- `comparison_waveform.png` - Before/after waveforms
- `comparison_spectrogram.png` - Frequency content over time
- `comparison_frequency.png` - Frequency response comparison

## Transformations Available

1. **Noise Reduction**: Removes background noise using spectral gating
2. **Gain Amplification**: Boosts volume (prevents clipping)
3. **High Frequency Boost**: Enhances brightness/clarity
4. **Normalization**: Prevents distortion, maximizes loudness

## Programmatic Usage

```python
from audio_transformer import AudioTransformer
from audio_visualizer import AudioVisualizer

# Transform
transformer = AudioTransformer("audio.wav")
transformer.remove_noise().amplify_gain(6).boost_highs(3000, 6).normalize()
transformer.save("output.wav")

# Visualize
visualizer = AudioVisualizer()
visualizer.plot_all_comparisons(
    transformer.get_original(),
    transformer.get_transformed(),
    transformer.get_transformations(),
    output_prefix="comparison"
)
```

## Parameters

- `--gain`: dB boost (default: 6.0)
- `--boost`: High frequency boost in dB (default: 6.0)
- `--no-noise`: Skip noise reduction
- `--output-dir`: Output directory (default: output/)
