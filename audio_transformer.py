#!/usr/bin/env python3
"""
Audio Transformation Module
Applies transformations: noise removal, gain, compression, parametric EQ
"""

import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import noisereduce as nr

class AudioTransformer:
    def __init__(self, audio_path, sample_rate=16000):
        self.audio_path = audio_path
        self.sr = sample_rate
        self.audio_original, _ = librosa.load(audio_path, sr=sample_rate)
        self.audio_transformed = self.audio_original.copy()
        self.transformations_applied = []
        
    def remove_noise(self, intensity=0.5, stationary=True):
        """
        Remove background noise
        
        Args:
            intensity: Noise reduction strength (0.0 to 1.0)
                      0.0 = minimal reduction
                      0.5 = moderate reduction (default)
                      1.0 = maximum reduction
            stationary: Whether noise is stationary (constant)
        """
        self.audio_transformed = nr.reduce_noise(
            y=self.audio_transformed, 
            sr=self.sr,
            stationary=stationary,
            prop_decrease=intensity  # Control strength
        )
        self.transformations_applied.append(f"Noise Reduction ({intensity*100:.0f}%)")
        return self
    
    def amplify_gain(self, gain_db=6.0):
        """Amplify audio by specified dB"""
        gain_linear = 10 ** (gain_db / 20.0)
        self.audio_transformed = self.audio_transformed * gain_linear
        
        # Prevent clipping
        max_val = np.max(np.abs(self.audio_transformed))
        if max_val > 1.0:
            self.audio_transformed = self.audio_transformed / max_val * 0.95
        
        self.transformations_applied.append(f"Gain +{gain_db}dB")
        return self
    
    def compress(self, threshold_db=-20, ratio=4.0, attack_ms=5, release_ms=50):
        """
        Dynamic range compression
        
        Args:
            threshold_db: Level above which compression starts (dB)
            ratio: Compression ratio (e.g., 4:1 means 4dB input → 1dB output above threshold)
            attack_ms: How fast compressor responds (milliseconds)
            release_ms: How fast compressor releases (milliseconds)
        """
        # Convert to linear threshold
        threshold_linear = 10 ** (threshold_db / 20.0)
        
        # Calculate attack/release coefficients
        attack_samples = int(attack_ms * self.sr / 1000)
        release_samples = int(release_ms * self.sr / 1000)
        
        # Envelope follower
        envelope = np.zeros_like(self.audio_transformed)
        gain_reduction = np.ones_like(self.audio_transformed)
        
        for i in range(len(self.audio_transformed)):
            # Calculate envelope (peak detection)
            input_level = abs(self.audio_transformed[i])
            
            # Attack/release
            if input_level > envelope[i-1] if i > 0 else 0:
                # Attack
                envelope[i] = input_level if i == 0 else envelope[i-1] + (input_level - envelope[i-1]) / attack_samples
            else:
                # Release
                envelope[i] = input_level if i == 0 else envelope[i-1] + (input_level - envelope[i-1]) / release_samples
            
            # Apply compression
            if envelope[i] > threshold_linear:
                # Calculate gain reduction
                excess_db = 20 * np.log10(envelope[i] / threshold_linear)
                reduction_db = excess_db * (1 - 1/ratio)
                gain_reduction[i] = 10 ** (-reduction_db / 20.0)
        
        # Apply gain reduction
        self.audio_transformed = self.audio_transformed * gain_reduction
        
        # Make-up gain to compensate for level loss
        makeup_gain = 1.0 / np.mean(gain_reduction)
        self.audio_transformed = self.audio_transformed * makeup_gain * 0.9  # 0.9 safety factor
        
        # Prevent clipping
        max_val = np.max(np.abs(self.audio_transformed))
        if max_val > 1.0:
            self.audio_transformed = self.audio_transformed / max_val * 0.95
        
        self.transformations_applied.append(f"Compression {ratio}:1 @ {threshold_db}dB")
        return self
    
    def parametric_eq(self, bands):
        """
        Apply parametric EQ with multiple bands
        
        Args:
            bands: List of dict with keys: 'freq' (Hz), 'gain' (dB), 'q' (quality factor)
            Example: [
                {'freq': 100, 'gain': 3, 'q': 1.0},   # Bass boost
                {'freq': 1000, 'gain': -2, 'q': 0.7}, # Mid cut (wide)
                {'freq': 8000, 'gain': 4, 'q': 2.0}   # Treble boost (narrow)
            ]
            
            Q Factor guide:
            - 0.5-0.7: Wide (affects broad frequency range)
            - 1.0: Moderate (standard parametric EQ)
            - 2.0-5.0: Narrow (surgical precision)
        """
        for band in bands:
            freq = band['freq']
            gain_db = band['gain']
            q = band.get('q', 1.0)  # Default Q=1.0 if not specified
            
            if gain_db == 0:
                continue  # Skip if no gain change
            
            # Design peaking EQ filter
            nyquist = self.sr / 2
            normalized_freq = freq / nyquist
            
            # Calculate filter coefficients using peaking filter
            gain_linear = 10 ** (gain_db / 20.0)
            w0 = 2 * np.pi * normalized_freq
            alpha = np.sin(w0) / (2 * q)
            
            if gain_db > 0:  # Boost
                A = gain_linear
                b0 = 1 + alpha * A
                b1 = -2 * np.cos(w0)
                b2 = 1 - alpha * A
                a0 = 1 + alpha / A
                a1 = -2 * np.cos(w0)
                a2 = 1 - alpha / A
            else:  # Cut
                A = 1 / gain_linear
                b0 = 1 + alpha / A
                b1 = -2 * np.cos(w0)
                b2 = 1 - alpha / A
                a0 = 1 + alpha * A
                a1 = -2 * np.cos(w0)
                a2 = 1 - alpha * A
            
            # Normalize coefficients
            b = np.array([b0/a0, b1/a0, b2/a0])
            a = np.array([1, a1/a0, a2/a0])
            
            # Apply filter
            self.audio_transformed = signal.lfilter(b, a, self.audio_transformed)
        
        band_descriptions = [f"{b['freq']}Hz: {b['gain']:+.1f}dB (Q={b.get('q', 1.0)})" for b in bands if b['gain'] != 0]
        if band_descriptions:
            self.transformations_applied.append(f"EQ [{', '.join(band_descriptions)}]")
        return self
    
    def boost_highs(self, cutoff_freq=3000, boost_db=6.0):
        """Boost high frequencies using shelving filter"""
        # Design high-shelf filter
        nyquist = self.sr / 2
        normalized_cutoff = cutoff_freq / nyquist
        
        # Shelving filter coefficients
        gain_linear = 10 ** (boost_db / 20.0)
        
        # Simple high-pass emphasis
        sos = signal.butter(4, normalized_cutoff, 'high', output='sos')
        high_freq = signal.sosfilt(sos, self.audio_transformed)
        
        # Mix original with boosted highs
        self.audio_transformed = self.audio_transformed + high_freq * (gain_linear - 1) * 0.5
        
        # Normalize
        max_val = np.max(np.abs(self.audio_transformed))
        if max_val > 1.0:
            self.audio_transformed = self.audio_transformed / max_val * 0.95
        
        self.transformations_applied.append(f"High Boost >{cutoff_freq}Hz +{boost_db}dB")
        return self
    
    def normalize(self, target_db=-3.0):
        """Normalize audio to target dB"""
        current_peak = np.max(np.abs(self.audio_transformed))
        target_peak = 10 ** (target_db / 20.0)
        
        if current_peak > 0:
            self.audio_transformed = self.audio_transformed * (target_peak / current_peak)
        
        self.transformations_applied.append(f"Normalized to {target_db}dB")
        return self
    
    def save(self, output_path):
        """Save transformed audio"""
        sf.write(output_path, self.audio_transformed, self.sr)
        print(f"Saved transformed audio to: {output_path}")
    
    def get_original(self):
        return self.audio_original
    
    def get_transformed(self):
        return self.audio_transformed
    
    def get_transformations(self):
        return self.transformations_applied
    
    def detect_silent_sections(self, threshold_db=-40, min_duration_ms=500):
        """
        Detect silent sections in audio
        
        Args:
            threshold_db: Silence threshold in dB (default: -40dB)
            min_duration_ms: Minimum silence duration to detect (ms)
        
        Returns:
            List of tuples: [(start_time, end_time), ...] in seconds
        """
        # Calculate RMS energy in frames
        frame_length = int(0.025 * self.sr)  # 25ms frames
        hop_length = int(0.010 * self.sr)    # 10ms hop
        
        rms = librosa.feature.rms(y=self.audio_original, frame_length=frame_length, hop_length=hop_length)[0]
        
        # Convert to dB
        rms_db = 20 * np.log10(rms + 1e-10)
        
        # Find silent frames
        silent_frames = rms_db < threshold_db
        
        # Convert to time segments
        min_frames = int(min_duration_ms / 10)  # 10ms per frame
        silent_sections = []
        
        in_silence = False
        silence_start = 0
        
        for i, is_silent in enumerate(silent_frames):
            if is_silent and not in_silence:
                silence_start = i
                in_silence = True
            elif not is_silent and in_silence:
                silence_duration = i - silence_start
                if silence_duration >= min_frames:
                    start_time = silence_start * hop_length / self.sr
                    end_time = i * hop_length / self.sr
                    silent_sections.append((start_time, end_time))
                in_silence = False
        
        return silent_sections
    
    def remove_silent_sections(self, threshold_db=-40, min_duration_ms=500):
        """
        Remove silent sections from audio
        
        Args:
            threshold_db: Silence threshold in dB
            min_duration_ms: Minimum silence duration to remove
        """
        silent_sections = self.detect_silent_sections(threshold_db, min_duration_ms)
        
        if not silent_sections:
            return self
        
        # Build list of audio segments to keep
        kept_segments = []
        last_end = 0
        
        for start, end in silent_sections:
            start_sample = int(start * self.sr)
            end_sample = int(end * self.sr)
            
            # Keep audio before this silence
            if start_sample > last_end:
                kept_segments.append(self.audio_transformed[last_end:start_sample])
            
            last_end = end_sample
        
        # Keep audio after last silence
        if last_end < len(self.audio_transformed):
            kept_segments.append(self.audio_transformed[last_end:])
        
        # Concatenate
        if kept_segments:
            self.audio_transformed = np.concatenate(kept_segments)
            removed_duration = sum(end - start for start, end in silent_sections)
            self.transformations_applied.append(f"Removed {len(silent_sections)} silent sections ({removed_duration:.1f}s)")
        
        return self
    
    def auto_detect_noise_profile(self, noise_duration_s=1.0):
        """
        Automatically detect noise profile from quietest sections
        
        Args:
            noise_duration_s: Duration of audio to use for noise profile (seconds)
        
        Returns:
            Estimated noise level in dB
        """
        # Calculate RMS energy in short windows
        frame_length = int(0.025 * self.sr)
        hop_length = int(0.010 * self.sr)
        
        rms = librosa.feature.rms(y=self.audio_original, frame_length=frame_length, hop_length=hop_length)[0]
        rms_db = 20 * np.log10(rms + 1e-10)
        
        # Find quietest sections (likely just noise)
        num_frames = int(noise_duration_s / 0.010)
        sorted_indices = np.argsort(rms_db)[:num_frames]
        
        noise_level_db = np.mean(rms_db[sorted_indices])
        
        return noise_level_db
    
    def auto_noise_removal(self):
        """
        Automatically detect and remove noise without user parameters
        Uses adaptive noise profiling
        """
        # Detect noise level
        noise_level_db = self.auto_detect_noise_profile()
        
        # Determine intensity based on noise level
        # More noise = higher intensity
        if noise_level_db > -30:  # High noise
            intensity = 0.8
        elif noise_level_db > -40:  # Moderate noise
            intensity = 0.6
        else:  # Low noise
            intensity = 0.4
        
        # Apply noise reduction with calculated intensity
        self.audio_transformed = nr.reduce_noise(
            y=self.audio_transformed,
            sr=self.sr,
            stationary=True,
            prop_decrease=intensity
        )
        
        self.transformations_applied.append(f"Auto Noise Removal (detected: {noise_level_db:.1f}dB, intensity: {intensity*100:.0f}%)")
        return self
