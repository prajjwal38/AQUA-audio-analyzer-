// File upload handling
const testAudioInput = document.getElementById('testAudio');
const refAudioInput = document.getElementById('refAudio');
const testFileName = document.getElementById('testFileName');
const refFileName = document.getElementById('refFileName');
const analyzeBtn = document.getElementById('analyzeBtn');
const loadingState = document.getElementById('loadingState');
const resultsSection = document.getElementById('resultsSection');
const downloadBtn = document.getElementById('downloadBtn');
const perceptualCard = document.getElementById('perceptualCard');

// Waveform and transform elements
const waveformSection = document.getElementById('waveformSection');
const waveformImage = document.getElementById('waveformImage');
const transformSection = document.getElementById('transformSection');
const applyTransformBtn = document.getElementById('applyTransformBtn');
const transformResultsSection = document.getElementById('transformResultsSection');
const gainSlider = document.getElementById('gainSlider');
const gainValue = document.getElementById('gainValue');
const noiseReduction = document.getElementById('noiseReduction');
const noiseControls = document.getElementById('noiseControls');
const noiseIntensity = document.getElementById('noiseIntensity');
const noiseIntensityValue = document.getElementById('noiseIntensityValue');
const autoNoiseBtn = document.getElementById('autoNoiseBtn');
const detectSilenceBtn = document.getElementById('detectSilenceBtn');
const silenceInfo = document.getElementById('silenceInfo');

// Compression controls
const compressionEnable = document.getElementById('compressionEnable');
const compressionControls = document.getElementById('compressionControls');
const thresholdSlider = document.getElementById('thresholdSlider');
const ratioSlider = document.getElementById('ratioSlider');
const thresholdValue = document.getElementById('thresholdValue');
const ratioValue = document.getElementById('ratioValue');

// EQ controls
const eqBass = document.getElementById('eqBass');
const eqLowMid = document.getElementById('eqLowMid');
const eqMid = document.getElementById('eqMid');
const eqHighMid = document.getElementById('eqHighMid');
const eqTreble = document.getElementById('eqTreble');
const eqBassValue = document.getElementById('eqBassValue');
const eqLowMidValue = document.getElementById('eqLowMidValue');
const eqMidValue = document.getElementById('eqMidValue');
const eqHighMidValue = document.getElementById('eqHighMidValue');
const eqTrebleValue = document.getElementById('eqTrebleValue');

// Q factor controls
const showQControls = document.getElementById('showQControls');
const qBass = document.getElementById('qBass');
const qLowMid = document.getElementById('qLowMid');
const qMid = document.getElementById('qMid');
const qHighMid = document.getElementById('qHighMid');
const qTreble = document.getElementById('qTreble');
const qBassValue = document.getElementById('qBassValue');
const qLowMidValue = document.getElementById('qLowMidValue');
const qMidValue = document.getElementById('qMidValue');
const qHighMidValue = document.getElementById('qHighMidValue');
const qTrebleValue = document.getElementById('qTrebleValue');

let testFile = null;
let refFile = null;
let resultsData = null;
let transformedAudioData = null;

// Slider value updates
gainSlider.addEventListener('input', (e) => {
    gainValue.textContent = e.target.value;
});

noiseIntensity.addEventListener('input', (e) => {
    noiseIntensityValue.textContent = e.target.value;
});

thresholdSlider.addEventListener('input', (e) => {
    thresholdValue.textContent = e.target.value;
});

ratioSlider.addEventListener('input', (e) => {
    ratioValue.textContent = parseFloat(e.target.value).toFixed(1);
});

// EQ slider updates
eqBass.addEventListener('input', (e) => {
    eqBassValue.textContent = e.target.value;
});
eqLowMid.addEventListener('input', (e) => {
    eqLowMidValue.textContent = e.target.value;
});
eqMid.addEventListener('input', (e) => {
    eqMidValue.textContent = e.target.value;
});
eqHighMid.addEventListener('input', (e) => {
    eqHighMidValue.textContent = e.target.value;
});
eqTreble.addEventListener('input', (e) => {
    eqTrebleValue.textContent = e.target.value;
});

// Q factor slider updates
qBass.addEventListener('input', (e) => {
    qBassValue.textContent = parseFloat(e.target.value).toFixed(1);
});
qLowMid.addEventListener('input', (e) => {
    qLowMidValue.textContent = parseFloat(e.target.value).toFixed(1);
});
qMid.addEventListener('input', (e) => {
    qMidValue.textContent = parseFloat(e.target.value).toFixed(1);
});
qHighMid.addEventListener('input', (e) => {
    qHighMidValue.textContent = parseFloat(e.target.value).toFixed(1);
});
qTreble.addEventListener('input', (e) => {
    qTrebleValue.textContent = parseFloat(e.target.value).toFixed(1);
});

// Toggle controls
noiseReduction.addEventListener('change', (e) => {
    noiseControls.style.display = e.target.checked ? 'flex' : 'none';
});

compressionEnable.addEventListener('change', (e) => {
    compressionControls.style.display = e.target.checked ? 'flex' : 'none';
});

showQControls.addEventListener('change', (e) => {
    const qControls = document.querySelectorAll('.q-control');
    qControls.forEach(ctrl => {
        ctrl.classList.toggle('hidden', !e.target.checked);
    });
});

// File selection handlers
testAudioInput.addEventListener('change', async (e) => {
    testFile = e.target.files[0];
    if (testFile) {
        testFileName.textContent = testFile.name;
        analyzeBtn.disabled = false;
        
        // Show waveform preview
        await showWaveformPreview(testFile);
    } else {
        testFileName.textContent = 'No file chosen';
        analyzeBtn.disabled = true;
        waveformSection.classList.add('hidden');
        transformSection.classList.add('hidden');
    }
});

refAudioInput.addEventListener('change', (e) => {
    refFile = e.target.files[0];
    if (refFile) {
        refFileName.textContent = refFile.name;
    } else {
        refFileName.textContent = 'No file chosen';
    }
});

// Detect silent sections
detectSilenceBtn.addEventListener('click', async () => {
    if (!testFile) {
        alert('Please upload audio first');
        return;
    }
    
    const formData = new FormData();
    formData.append('audio_file', testFile);
    
    try {
        const response = await fetch('/detect_silence', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            const sections = data.silent_sections;
            
            if (sections.length === 0) {
                silenceInfo.textContent = 'No silent sections detected';
            } else {
                const totalSilence = sections.reduce((sum, s) => sum + (s[1] - s[0]), 0);
                silenceInfo.textContent = `Found ${sections.length} silent sections (total: ${totalSilence.toFixed(1)}s)`;
            }
            silenceInfo.classList.remove('hidden');
        }
    } catch (error) {
        alert('Error detecting silence: ' + error.message);
    }
});

// Auto noise detection and removal
autoNoiseBtn.addEventListener('click', async () => {
    if (!testFile) {
        alert('Please upload audio first');
        return;
    }
    
    loadingState.classList.remove('hidden');
    
    const formData = new FormData();
    formData.append('audio_file', testFile);
    formData.append('auto_noise', 'true');
    
    try {
        const response = await fetch('/transform', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            
            document.getElementById('transformWaveform').src = data.waveform;
            document.getElementById('transformFrequency').src = data.frequency;
            document.getElementById('transformedAudio').src = data.audio;
            transformedAudioData = data.audio;
            
            transformResultsSection.classList.remove('hidden');
            alert('Auto noise removal complete!');
        } else {
            alert('Auto noise removal failed');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        loadingState.classList.add('hidden');
    }
});

// Show waveform preview
async function showWaveformPreview(file) {
    const formData = new FormData();
    formData.append('audio_file', file);
    
    try {
        const response = await fetch('/visualize', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            waveformImage.src = data.waveform;
            waveformSection.classList.remove('hidden');
            transformSection.classList.remove('hidden');
        }
    } catch (error) {
        console.error('Error generating waveform:', error);
    }
}

// Apply transformations
applyTransformBtn.addEventListener('click', async () => {
    if (!testFile) return;
    
    loadingState.classList.remove('hidden');
    transformResultsSection.classList.add('hidden');
    
    const formData = new FormData();
    formData.append('audio_file', testFile);
    formData.append('noise_reduction', noiseReduction.checked);
    formData.append('noise_intensity', noiseIntensity.value);
    formData.append('gain', gainSlider.value);
    
    // Compression parameters
    formData.append('compression', compressionEnable.checked);
    formData.append('threshold', thresholdSlider.value);
    formData.append('ratio', ratioSlider.value);
    
    // EQ parameters with Q factors
    formData.append('eq_bass', eqBass.value);
    formData.append('eq_low_mid', eqLowMid.value);
    formData.append('eq_mid', eqMid.value);
    formData.append('eq_high_mid', eqHighMid.value);
    formData.append('eq_treble', eqTreble.value);
    
    formData.append('q_bass', qBass.value);
    formData.append('q_low_mid', qLowMid.value);
    formData.append('q_mid', qMid.value);
    formData.append('q_high_mid', qHighMid.value);
    formData.append('q_treble', qTreble.value);
    
    try {
        const response = await fetch('/transform', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Show comparison images
            document.getElementById('transformWaveform').src = data.waveform;
            document.getElementById('transformFrequency').src = data.frequency;
            
            // Set audio player
            document.getElementById('transformedAudio').src = data.audio;
            transformedAudioData = data.audio;
            
            transformResultsSection.classList.remove('hidden');
        } else {
            alert('Transformation failed');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        loadingState.classList.add('hidden');
    }
});

// Download transformed audio
document.getElementById('downloadTransformedBtn').addEventListener('click', () => {
    if (!transformedAudioData) return;
    
    const link = document.createElement('a');
    link.href = transformedAudioData;
    link.download = 'transformed_audio.wav';
    link.click();
});

// Analyze button handler
analyzeBtn.addEventListener('click', async () => {
    if (!testFile) {
        alert('Please select a test audio file');
        return;
    }

    // Show loading, hide results
    loadingState.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    analyzeBtn.disabled = true;

    // Prepare form data
    const formData = new FormData();
    formData.append('test_audio', testFile);
    if (refFile) {
        formData.append('reference_audio', refFile);
    }

    try {
        // Send to backend
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Analysis failed');
        }

        resultsData = await response.json();
        displayResults(resultsData);

    } catch (error) {
        alert('Error analyzing audio: ' + error.message);
        console.error(error);
    } finally {
        loadingState.classList.add('hidden');
        analyzeBtn.disabled = false;
    }
});

// Display results
function displayResults(data) {
    // Metadata
    if (data.metadata) {
        document.getElementById('duration').textContent = 
            data.metadata.audio_duration_seconds?.toFixed(2) + ' sec' || 'N/A';
        document.getElementById('sampleRate').textContent = 
            data.metadata.sample_rate + ' Hz' || 'N/A';
    }

    // Signal Quality
    if (data.signal_quality) {
        const snr = data.signal_quality.snr_estimate_db;
        const dynamicRange = data.signal_quality.dynamic_range_db;
        const clipping = data.signal_quality.clipping_ratio;

        document.getElementById('snr').textContent = snr?.toFixed(2) || 'N/A';
        document.getElementById('dynamicRange').textContent = dynamicRange?.toFixed(2) || 'N/A';
        document.getElementById('clipping').textContent = clipping?.toFixed(4) || 'N/A';

        // Update progress bars
        updateProgressBar('snrBar', snr, 0, 40);
        updateProgressBar('dynamicBar', dynamicRange, 0, 80);
        updateProgressBar('clippingBar', clipping * 100, 0, 5); // Convert to percentage
    }

    // Perceptual Quality (only if reference provided)
    if (data.pesq_stoi && !data.pesq_stoi.error) {
        perceptualCard.style.display = 'block';
        
        const pesq = data.pesq_stoi.pesq_wideband || data.pesq_stoi.pesq_narrowband;
        const stoi = data.pesq_stoi.stoi;

        document.getElementById('pesq').textContent = pesq?.toFixed(2) || 'N/A';
        document.getElementById('stoi').textContent = stoi?.toFixed(4) || 'N/A';

        updateProgressBar('pesqBar', pesq, 1, 4.5);
        updateProgressBar('stoiBar', stoi, 0, 1);
    } else {
        perceptualCard.style.display = 'none';
    }

    // Basic Metrics
    if (data.basic_metrics) {
        document.getElementById('rmsEnergy').textContent = 
            data.basic_metrics.rms_energy_mean?.toFixed(4) || 'N/A';
        document.getElementById('spectralCentroid').textContent = 
            data.basic_metrics.spectral_centroid_mean?.toFixed(0) || 'N/A';
        document.getElementById('zcr').textContent = 
            data.basic_metrics.zero_crossing_rate_mean?.toFixed(4) || 'N/A';
    }

    // Show results section
    resultsSection.classList.remove('hidden');
}

// Update progress bar
function updateProgressBar(id, value, min, max) {
    const bar = document.getElementById(id);
    if (value === null || value === undefined) {
        bar.style.width = '0%';
        return;
    }
    
    const percentage = Math.min(100, Math.max(0, ((value - min) / (max - min)) * 100));
    bar.style.width = percentage + '%';
}

// Download results
downloadBtn.addEventListener('click', () => {
    if (!resultsData) {
        alert('No results to download');
        return;
    }

    const dataStr = JSON.stringify(resultsData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = 'audio_analysis_results.json';
    link.click();
    
    URL.revokeObjectURL(url);
});
