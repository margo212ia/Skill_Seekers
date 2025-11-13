// Get all control elements
const textInput = document.getElementById('text');
const fontSizeInput = document.getElementById('fontSize');
const fontSizeValue = document.getElementById('fontSizeValue');
const textColorInput = document.getElementById('textColor');
const bgColorInput = document.getElementById('bgColor');
const useGradientCheckbox = document.getElementById('useGradient');
const gradientColorInput = document.getElementById('gradientColor');
const gradientDirectionSelect = document.getElementById('gradientDirection');
const shapeSelect = document.getElementById('shape');
const widthInput = document.getElementById('width');
const widthValue = document.getElementById('widthValue');
const heightInput = document.getElementById('height');
const heightValue = document.getElementById('heightValue');
const borderWidthInput = document.getElementById('borderWidth');
const borderWidthValue = document.getElementById('borderWidthValue');
const borderColorInput = document.getElementById('borderColor');
const shadowCheckbox = document.getElementById('shadow');
const generateBtn = document.getElementById('generateBtn');
const downloadBtn = document.getElementById('downloadBtn');
const preview = document.getElementById('preview');
const loading = document.getElementById('loading');

let currentImageData = null;

// Update range input displays
fontSizeInput.addEventListener('input', (e) => {
    fontSizeValue.textContent = e.target.value;
});

widthInput.addEventListener('input', (e) => {
    widthValue.textContent = e.target.value;
});

heightInput.addEventListener('input', (e) => {
    heightValue.textContent = e.target.value;
});

borderWidthInput.addEventListener('input', (e) => {
    borderWidthValue.textContent = e.target.value;
});

// Toggle gradient controls
useGradientCheckbox.addEventListener('change', (e) => {
    const gradientControls = document.querySelectorAll('.gradient-controls');
    gradientControls.forEach(control => {
        control.style.display = e.target.checked ? 'block' : 'none';
    });
});

// Generate sticker
generateBtn.addEventListener('click', async () => {
    try {
        // Show loading
        loading.style.display = 'block';
        preview.innerHTML = '';
        downloadBtn.disabled = true;
        generateBtn.disabled = true;

        // Gather all parameters
        const params = {
            text: textInput.value || 'Cool Sticker',
            fontSize: parseInt(fontSizeInput.value),
            textColor: textColorInput.value,
            bgColor: bgColorInput.value,
            useGradient: useGradientCheckbox.checked,
            gradientColor: gradientColorInput.value,
            gradientDirection: gradientDirectionSelect.value,
            shape: shapeSelect.value,
            width: parseInt(widthInput.value),
            height: parseInt(heightInput.value),
            borderWidth: parseInt(borderWidthInput.value),
            borderColor: borderColorInput.value,
            shadow: shadowCheckbox.checked
        };

        // Send request to backend
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });

        const data = await response.json();

        if (data.success) {
            // Display the generated image
            const img = document.createElement('img');
            img.src = data.image;
            img.alt = 'Generated Sticker';
            preview.innerHTML = '';
            preview.appendChild(img);
            
            // Store image data for download
            currentImageData = data.image;
            downloadBtn.disabled = false;
        } else {
            throw new Error(data.error || 'Failed to generate sticker');
        }

    } catch (error) {
        console.error('Error:', error);
        preview.innerHTML = `<p style="color: #ef4444;">❌ Error: ${error.message}</p>`;
    } finally {
        loading.style.display = 'none';
        generateBtn.disabled = false;
    }
});

// Download sticker
downloadBtn.addEventListener('click', async () => {
    if (!currentImageData) return;

    try {
        const response = await fetch('/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ image: currentImageData })
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'cool_sticker.png';
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            throw new Error('Failed to download sticker');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to download sticker: ' + error.message);
    }
});

// Generate initial sticker on page load
window.addEventListener('load', () => {
    setTimeout(() => {
        generateBtn.click();
    }, 500);
});

// Add keyboard shortcut for generation (Ctrl/Cmd + Enter)
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        generateBtn.click();
    }
});
