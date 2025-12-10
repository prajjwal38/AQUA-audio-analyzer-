#!/usr/bin/env python3
"""
Example usage of enhanced audio transformer with compression and parametric EQ
"""

from audio_transformer import AudioTransformer
from audio_visualizer import AudioVisualizer
import argparse
import sys

def example_full_processing(audio_file):
    """Example with all features: noise, gain, compression, and EQ"""
    
    print("="*60)
    print("Full Audio Processing Pipeline")
    print("="*60)
    
    transformer = AudioTransformer(audio_file, sample_rate=16000)
    
    # 1. Noise Reduction
    print("\n1. Removing noise...")
    transformer.remove_noise()
    
    # 2. Gain Control
    print("2. Applying gain...")
    transformer.amplify_gain(gain_db=3.0)
    
    # 3. Compression
    print("3. Applying compression...")
    transformer.compress(threshold_db=-20, ratio=4.0, attack_ms=5, release_ms=50)
    
    # 4. Parametric EQ
    print("4. Applying parametric EQ...")
    eq_bands = [
        {'freq': 100, 'gain': 2.0, 'q': 1.0},    # Bass boost
        {'freq': 400, 'gain': -1.0, 'q': 1.0},   # Low-mid cut
        {'freq': 1000, 'gain': 0.5, 'q': 0.7},   # Mid slight boost
        {'freq': 3000, 'gain': 1.5, 'q': 1.0},   # High-mid boost
        {'freq': 8000, 'gain': 3.0, 'q': 1.0}    # Treble boost
    ]
    transformer.parametric_eq(eq_bands)
    
    # 5. Normalize
    print("5. Normalizing...")
    transformer.normalize()
    
    # Save
    output_file = "output/full_processed.wav"
    transformer.save(output_file)
    
    # Visualize
    print("\n6. Generating visualizations...")
    visualizer = AudioVisualizer(sample_rate=16000)
    visualizer.plot_all_comparisons(
        transformer.get_original(),
        transformer.get_transformed(),
        transformer.get_transformations(),
        output_prefix="output/full_comparison"
    )
    
    print("\n" + "="*60)
    print("Processing Complete!")
    print(f"Output: {output_file}")
    print("="*60)

def example_podcast_preset(audio_file):
    """Podcast optimization preset"""
    print("Applying Podcast Preset...")
    
    transformer = AudioTransformer(audio_file, sample_rate=16000)
    
    transformer.remove_noise()
    transformer.compress(threshold_db=-25, ratio=3.0, attack_ms=10, release_ms=100)
    
    # EQ for voice clarity
    eq_bands = [
        {'freq': 100, 'gain': -3.0, 'q': 1.0},   # Reduce rumble
        {'freq': 400, 'gain': -1.0, 'q': 0.7},   # Reduce muddiness
        {'freq': 2000, 'gain': 2.0, 'q': 1.0},   # Boost presence
        {'freq': 5000, 'gain': 1.5, 'q': 1.0},   # Add air
        {'freq': 8000, 'gain': -1.0, 'q': 1.0}   # Tame harshness
    ]
    transformer.parametric_eq(eq_bands)
    transformer.normalize()
    
    transformer.save("output/podcast_optimized.wav")
    print("Saved: output/podcast_optimized.wav")

def example_music_preset(audio_file):
    """Music enhancement preset"""
    print("Applying Music Enhancement Preset...")
    
    transformer = AudioTransformer(audio_file, sample_rate=16000)
    
    transformer.compress(threshold_db=-15, ratio=2.5, attack_ms=5, release_ms=50)
    
    # EQ for music
    eq_bands = [
        {'freq': 60, 'gain': 3.0, 'q': 1.0},     # Deep bass
        {'freq': 250, 'gain': -1.0, 'q': 0.7},   # Clean low-mid
        {'freq': 1000, 'gain': 0.0, 'q': 0.7},   # Neutral mid
        {'freq': 4000, 'gain': 2.0, 'q': 1.0},   # Presence
        {'freq': 10000, 'gain': 2.5, 'q': 1.0}   # Sparkle
    ]
    transformer.parametric_eq(eq_bands)
    transformer.normalize()
    
    transformer.save("output/music_enhanced.wav")
    print("Saved: output/music_enhanced.wav")

def custom_processing(args):
    """Custom processing with user parameters"""
    
    import os
    os.makedirs("output", exist_ok=True)
    
    print(f"Processing: {args.input}")
    transformer = AudioTransformer(args.input, sample_rate=16000)
    
    if args.noise:
        print("- Noise reduction")
        transformer.remove_noise()
    
    if args.gain != 0:
        print(f"- Gain: {args.gain}dB")
        transformer.amplify_gain(args.gain)
    
    if args.compress:
        print(f"- Compression: {args.ratio}:1 @ {args.threshold}dB")
        transformer.compress(threshold_db=args.threshold, ratio=args.ratio)
    
    # Build EQ bands from arguments
    eq_bands = []
    if args.bass != 0:
        eq_bands.append({'freq': 100, 'gain': args.bass, 'q': 1.0})
    if args.mid != 0:
        eq_bands.append({'freq': 1000, 'gain': args.mid, 'q': 0.7})
    if args.treble != 0:
        eq_bands.append({'freq': 8000, 'gain': args.treble, 'q': 1.0})
    
    if eq_bands:
        print(f"- EQ: {len(eq_bands)} bands")
        transformer.parametric_eq(eq_bands)
    
    transformer.normalize()
    
    output_file = args.output or "output/processed.wav"
    transformer.save(output_file)
    
    if args.visualize:
        visualizer = AudioVisualizer(sample_rate=16000)
        visualizer.plot_all_comparisons(
            transformer.get_original(),
            transformer.get_transformed(),
            transformer.get_transformations(),
            output_prefix="output/comparison"
        )
    
    print(f"\nDone! Output: {output_file}")

def main():
    parser = argparse.ArgumentParser(
        description='Audio Transformer with Compression and Parametric EQ',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Presets:
  --preset podcast  : Optimize for podcast/voice
  --preset music    : Enhance music
  --preset full     : Full processing demo

Custom:
  --input <file> --noise --gain 6 --compress --bass 3 --treble 4
        """
    )
    
    parser.add_argument('--input', help='Input audio file')
    parser.add_argument('--output', help='Output audio file')
    parser.add_argument('--preset', choices=['podcast', 'music', 'full'], help='Use preset')
    
    # Processing options
    parser.add_argument('--noise', action='store_true', help='Apply noise reduction')
    parser.add_argument('--gain', type=float, default=0, help='Gain in dB')
    parser.add_argument('--compress', action='store_true', help='Apply compression')
    parser.add_argument('--threshold', type=float, default=-20, help='Compression threshold (dB)')
    parser.add_argument('--ratio', type=float, default=4.0, help='Compression ratio')
    
    # EQ options
    parser.add_argument('--bass', type=float, default=0, help='Bass gain (dB)')
    parser.add_argument('--mid', type=float, default=0, help='Mid gain (dB)')
    parser.add_argument('--treble', type=float, default=0, help='Treble gain (dB)')
    
    parser.add_argument('--visualize', action='store_true', help='Generate visualizations')
    
    args = parser.parse_args()
    
    if not args.input and not args.preset:
        parser.print_help()
        return
    
    # Handle presets
    if args.preset == 'podcast':
        example_podcast_preset(args.input)
    elif args.preset == 'music':
        example_music_preset(args.input)
    elif args.preset == 'full':
        example_full_processing(args.input)
    else:
        custom_processing(args)

if __name__ == "__main__":
    main()
