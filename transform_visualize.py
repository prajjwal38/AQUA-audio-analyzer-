#!/usr/bin/env python3
"""
Example usage of audio transformation and visualization
Demonstrates noise removal, gain amplification, and high frequency boost
"""

from audio_transformer import AudioTransformer
from audio_visualizer import AudioVisualizer
import argparse
import sys

def example_transformation_pipeline(audio_file, output_dir='output'):
    """Complete transformation and visualization pipeline"""
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    print("="*60)
    print("Audio Transformation & Visualization Pipeline")
    print("="*60)
    
    # Initialize transformer
    print(f"\n1. Loading audio: {audio_file}")
    transformer = AudioTransformer(audio_file, sample_rate=16000)
    
    # Apply transformations
    print("\n2. Applying transformations...")
    transformer.remove_noise(stationary=True)
    transformer.amplify_gain(gain_db=6.0)
    transformer.boost_highs(cutoff_freq=3000, boost_db=6.0)
    transformer.normalize(target_db=-3.0)
    
    print(f"   Applied: {' → '.join(transformer.get_transformations())}")
    
    # Save transformed audio
    output_audio = f"{output_dir}/transformed_audio.wav"
    transformer.save(output_audio)
    
    # Visualize
    print("\n3. Generating visualizations...")
    visualizer = AudioVisualizer(sample_rate=16000)
    
    visualizer.plot_all_comparisons(
        transformer.get_original(),
        transformer.get_transformed(),
        transformer.get_transformations(),
        output_prefix=f"{output_dir}/comparison"
    )
    
    print("\n" + "="*60)
    print("Pipeline Complete!")
    print("="*60)
    print(f"\nOutput files:")
    print(f"  - Audio: {output_audio}")
    print(f"  - Waveform: {output_dir}/comparison_waveform.png")
    print(f"  - Spectrogram: {output_dir}/comparison_spectrogram.png")
    print(f"  - Frequency: {output_dir}/comparison_frequency.png")

def custom_transformation(audio_file, noise=True, gain=0, boost=0, output_dir='output'):
    """Custom transformation with user parameters"""
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Processing: {audio_file}")
    transformer = AudioTransformer(audio_file, sample_rate=16000)
    
    # Apply selected transformations
    if noise:
        print("Applying noise reduction...")
        transformer.remove_noise()
    
    if gain != 0:
        print(f"Applying gain: {gain}dB")
        transformer.amplify_gain(gain_db=gain)
    
    if boost != 0:
        print(f"Boosting highs: +{boost}dB")
        transformer.boost_highs(cutoff_freq=3000, boost_db=boost)
    
    transformer.normalize()
    
    # Save and visualize
    output_audio = f"{output_dir}/transformed_audio.wav"
    transformer.save(output_audio)
    
    visualizer = AudioVisualizer(sample_rate=16000)
    visualizer.plot_all_comparisons(
        transformer.get_original(),
        transformer.get_transformed(),
        transformer.get_transformations(),
        output_prefix=f"{output_dir}/comparison"
    )
    
    print(f"\nDone! Check {output_dir}/ for results")

def main():
    parser = argparse.ArgumentParser(
        description='Audio Transformation & Visualization Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full pipeline (noise removal + gain + high boost)
  %(prog)s --input audio.wav
  
  # Custom transformations
  %(prog)s --input audio.wav --gain 10 --boost 8 --no-noise
  
  # Only noise removal
  %(prog)s --input audio.wav --gain 0 --boost 0
        """
    )
    
    parser.add_argument('--input', required=True, help='Input audio file')
    parser.add_argument('--output-dir', default='output', help='Output directory')
    parser.add_argument('--gain', type=float, default=6.0, help='Gain in dB (default: 6.0)')
    parser.add_argument('--boost', type=float, default=6.0, help='High frequency boost in dB (default: 6.0)')
    parser.add_argument('--no-noise', action='store_true', help='Skip noise reduction')
    parser.add_argument('--full-pipeline', action='store_true', help='Use default full pipeline')
    
    args = parser.parse_args()
    
    if args.full_pipeline:
        example_transformation_pipeline(args.input, args.output_dir)
    else:
        custom_transformation(
            args.input,
            noise=not args.no_noise,
            gain=args.gain,
            boost=args.boost,
            output_dir=args.output_dir
        )

if __name__ == "__main__":
    print("Audio Transformation & Visualization Tool")
    print("==========================================\n")
    
    if len(sys.argv) == 1:
        print("Usage: python transform_visualize.py --input <audio_file>")
        print("       python transform_visualize.py --help for more options")
        sys.exit(1)
    
    main()
