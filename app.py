#!/usr/bin/env python3
"""
Flask backend server for Audio Quality Analyzer with Visualization
"""

from flask import Flask, request, jsonify, send_from_directory, send_file
from audio_quality_metrics import AudioQualityAnalyzer
from audio_transformer import AudioTransformer
from audio_visualizer import AudioVisualizer
import os
import tempfile
import base64
import io
from werkzeug.utils import secure_filename
import librosa
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

app = Flask(__name__, static_folder='.')

ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'flac', 'ogg', 'aac'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

@app.route('/visualize', methods=['POST'])
def visualize_audio():
    """Generate waveform visualization"""
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio_file']
    
    if audio_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, secure_filename(audio_file.filename))
            audio_file.save(audio_path)
            
            # Load audio
            audio, sr = librosa.load(audio_path, sr=16000)
            
            # Create waveform plot
            fig, ax = plt.subplots(figsize=(12, 4))
            time = np.arange(len(audio)) / sr
            ax.plot(time, audio, color='#667eea', linewidth=0.5)
            ax.set_xlabel('Time (seconds)')
            ax.set_ylabel('Amplitude')
            ax.set_title('Audio Waveform')
            ax.grid(True, alpha=0.3)
            ax.set_ylim([-1.1, 1.1])
            plt.tight_layout()
            
            # Convert to base64
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            return jsonify({'waveform': f'data:image/png;base64,{img_base64}'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/detect_silence', methods=['POST'])
def detect_silence():
    """Detect silent sections in audio"""
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio_file']
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, secure_filename(audio_file.filename))
            audio_file.save(audio_path)
            
            # Detect silence
            transformer = AudioTransformer(audio_path, sample_rate=16000)
            silent_sections = transformer.detect_silent_sections(threshold_db=-40, min_duration_ms=500)
            
            return jsonify({
                'silent_sections': silent_sections,
                'count': len(silent_sections)
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/transform', methods=['POST'])
def transform_audio():
    """Apply transformations and visualize"""
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio_file']
    
    # Check if auto noise mode
    auto_noise = request.form.get('auto_noise', 'false').lower() == 'true'
    
    if not auto_noise:
        apply_noise = request.form.get('noise_reduction', 'true').lower() == 'true'
        noise_intensity = float(request.form.get('noise_intensity', 50)) / 100.0  # Convert % to 0-1
        gain_db = float(request.form.get('gain', 6.0))
        
        # Compression parameters
        apply_compression = request.form.get('compression', 'true').lower() == 'true'
        threshold_db = float(request.form.get('threshold', -20))
        ratio = float(request.form.get('ratio', 4.0))
        
        # EQ parameters with Q factors
        eq_bass = float(request.form.get('eq_bass', 0))
        eq_low_mid = float(request.form.get('eq_low_mid', 0))
        eq_mid = float(request.form.get('eq_mid', 0))
        eq_high_mid = float(request.form.get('eq_high_mid', 0))
        eq_treble = float(request.form.get('eq_treble', 0))
        
        q_bass = float(request.form.get('q_bass', 1.0))
        q_low_mid = float(request.form.get('q_low_mid', 1.0))
        q_mid = float(request.form.get('q_mid', 0.7))
        q_high_mid = float(request.form.get('q_high_mid', 1.0))
        q_treble = float(request.form.get('q_treble', 1.0))
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, secure_filename(audio_file.filename))
            audio_file.save(audio_path)
            
            # Transform
            transformer = AudioTransformer(audio_path, sample_rate=16000)
            
            if auto_noise:
                # Auto noise detection and removal
                transformer.auto_noise_removal()
            else:
                # Apply noise reduction
                if apply_noise:
                    transformer.remove_noise(intensity=noise_intensity)
                
                # Apply gain
                if gain_db != 0:
                    transformer.amplify_gain(gain_db)
                
                # Apply compression
                if apply_compression:
                    transformer.compress(threshold_db=threshold_db, ratio=ratio)
                
                # Apply parametric EQ with Q factors
                eq_bands = [
                    {'freq': 100, 'gain': eq_bass, 'q': q_bass},
                    {'freq': 400, 'gain': eq_low_mid, 'q': q_low_mid},
                    {'freq': 1000, 'gain': eq_mid, 'q': q_mid},
                    {'freq': 3000, 'gain': eq_high_mid, 'q': q_high_mid},
                    {'freq': 8000, 'gain': eq_treble, 'q': q_treble}
                ]
                transformer.parametric_eq(eq_bands)
            
            # Normalize
            transformer.normalize()
            
            # Save transformed
            output_path = os.path.join(tmpdir, 'transformed.wav')
            transformer.save(output_path)
            
            # Generate visualizations
            visualizer = AudioVisualizer(sample_rate=16000)
            
            # Waveform comparison
            fig = visualizer.plot_waveform_comparison(
                transformer.get_original(),
                transformer.get_transformed(),
                transformer.get_transformations()
            )
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            waveform_img = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            # Frequency response
            fig = visualizer.plot_frequency_response(
                transformer.get_original(),
                transformer.get_transformed(),
                transformer.get_transformations()
            )
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            freq_img = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            # Read transformed audio as base64
            with open(output_path, 'rb') as f:
                audio_data = base64.b64encode(f.read()).decode('utf-8')
            
            return jsonify({
                'waveform': f'data:image/png;base64,{waveform_img}',
                'frequency': f'data:image/png;base64,{freq_img}',
                'audio': f'data:audio/wav;base64,{audio_data}',
                'transformations': transformer.get_transformations()
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_audio():
    if 'test_audio' not in request.files:
        return jsonify({'error': 'No test audio file provided'}), 400
    
    test_file = request.files['test_audio']
    ref_file = request.files.get('reference_audio')
    
    if test_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(test_file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            test_path = os.path.join(tmpdir, secure_filename(test_file.filename))
            test_file.save(test_path)
            
            ref_path = None
            if ref_file and ref_file.filename != '':
                if allowed_file(ref_file.filename):
                    ref_path = os.path.join(tmpdir, secure_filename(ref_file.filename))
                    ref_file.save(ref_path)
            
            # Analyze audio
            analyzer = AudioQualityAnalyzer(
                audio_path=test_path,
                reference_path=ref_path,
                sample_rate=16000
            )
            
            results = analyzer.analyze_all()
            
            # Add waveform visualization
            audio, sr = librosa.load(test_path, sr=16000)
            fig, ax = plt.subplots(figsize=(12, 4))
            time = np.arange(len(audio)) / sr
            ax.plot(time, audio, color='#667eea', linewidth=0.5)
            ax.set_xlabel('Time (seconds)')
            ax.set_ylabel('Amplitude')
            ax.set_title('Audio Waveform')
            ax.grid(True, alpha=0.3)
            ax.set_ylim([-1.1, 1.1])
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            results['waveform'] = f'data:image/png;base64,{img_base64}'
            
            return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Audio Quality Analyzer Server...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)
