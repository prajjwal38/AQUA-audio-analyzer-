#!/usr/bin/env python3
"""
Audio Visualization Module
Visualizes waveforms, spectrograms before and after transformations
"""

import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

class AudioVisualizer:
    def __init__(self, sample_rate=16000):
        self.sr = sample_rate
        
    def plot_waveform_comparison(self, audio_original, audio_transformed, 
                                 transformations_list, save_path=None):
        """Plot before and after waveforms"""
        fig, axes = plt.subplots(2, 1, figsize=(14, 8))
        
        # Time axis
        time_original = np.arange(len(audio_original)) / self.sr
        time_transformed = np.arange(len(audio_transformed)) / self.sr
        
        # Original waveform
        axes[0].plot(time_original, audio_original, color='#667eea', linewidth=0.5)
        axes[0].set_title('Original Audio Waveform', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Time (seconds)')
        axes[0].set_ylabel('Amplitude')
        axes[0].grid(True, alpha=0.3)
        axes[0].set_ylim([-1.1, 1.1])
        
        # Transformed waveform
        axes[1].plot(time_transformed, audio_transformed, color='#28a745', linewidth=0.5)
        transformations_text = ' → '.join(transformations_list)
        axes[1].set_title(f'Transformed Audio: {transformations_text}', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Time (seconds)')
        axes[1].set_ylabel('Amplitude')
        axes[1].grid(True, alpha=0.3)
        axes[1].set_ylim([-1.1, 1.1])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Waveform comparison saved to: {save_path}")
        
        return fig
    
    def plot_spectrogram_comparison(self, audio_original, audio_transformed,
                                   transformations_list, save_path=None):
        """Plot before and after spectrograms"""
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # Original spectrogram
        D_original = librosa.stft(audio_original)
        S_db_original = librosa.amplitude_to_db(np.abs(D_original), ref=np.max)
        
        img1 = librosa.display.specshow(S_db_original, sr=self.sr, x_axis='time', 
                                       y_axis='hz', ax=axes[0], cmap='viridis')
        axes[0].set_title('Original Audio Spectrogram', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Frequency (Hz)')
        fig.colorbar(img1, ax=axes[0], format='%+2.0f dB')
        
        # Transformed spectrogram
        D_transformed = librosa.stft(audio_transformed)
        S_db_transformed = librosa.amplitude_to_db(np.abs(D_transformed), ref=np.max)
        
        img2 = librosa.display.specshow(S_db_transformed, sr=self.sr, x_axis='time',
                                       y_axis='hz', ax=axes[1], cmap='viridis')
        transformations_text = ' → '.join(transformations_list)
        axes[1].set_title(f'Transformed Audio Spectrogram: {transformations_text}', 
                         fontsize=14, fontweight='bold')
        axes[1].set_ylabel('Frequency (Hz)')
        axes[1].set_xlabel('Time (seconds)')
        fig.colorbar(img2, ax=axes[1], format='%+2.0f dB')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Spectrogram comparison saved to: {save_path}")
        
        return fig
    
    def plot_frequency_response(self, audio_original, audio_transformed,
                               transformations_list, save_path=None):
        """Plot frequency response comparison"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # FFT
        fft_original = np.fft.fft(audio_original)
        fft_transformed = np.fft.fft(audio_transformed)
        
        # Frequency bins
        freqs = np.fft.fftfreq(len(audio_original), 1/self.sr)
        
        # Only positive frequencies
        positive_freqs = freqs[:len(freqs)//2]
        magnitude_original = np.abs(fft_original[:len(freqs)//2])
        magnitude_transformed = np.abs(fft_transformed[:len(freqs)//2])
        
        # Convert to dB
        magnitude_original_db = 20 * np.log10(magnitude_original + 1e-10)
        magnitude_transformed_db = 20 * np.log10(magnitude_transformed + 1e-10)
        
        # Plot
        ax.plot(positive_freqs, magnitude_original_db, color='#667eea', 
                linewidth=1.5, label='Original', alpha=0.7)
        ax.plot(positive_freqs, magnitude_transformed_db, color='#28a745',
                linewidth=1.5, label='Transformed', alpha=0.7)
        
        ax.set_xlabel('Frequency (Hz)', fontsize=12)
        ax.set_ylabel('Magnitude (dB)', fontsize=12)
        transformations_text = ' → '.join(transformations_list)
        ax.set_title(f'Frequency Response Comparison: {transformations_text}', 
                    fontsize=14, fontweight='bold')
        ax.set_xlim([20, self.sr/2])
        ax.set_xscale('log')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=11)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Frequency response saved to: {save_path}")
        
        return fig
    
    def plot_all_comparisons(self, audio_original, audio_transformed,
                            transformations_list, output_prefix='comparison'):
        """Generate all comparison plots"""
        print("Generating visualizations...")
        
        # Waveform
        self.plot_waveform_comparison(
            audio_original, audio_transformed, transformations_list,
            save_path=f"{output_prefix}_waveform.png"
        )
        
        # Spectrogram
        self.plot_spectrogram_comparison(
            audio_original, audio_transformed, transformations_list,
            save_path=f"{output_prefix}_spectrogram.png"
        )
        
        # Frequency response
        self.plot_frequency_response(
            audio_original, audio_transformed, transformations_list,
            save_path=f"{output_prefix}_frequency.png"
        )
        
        print("All visualizations generated!")
