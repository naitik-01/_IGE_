document.addEventListener('DOMContentLoaded', () => {
    // Mode Switcher Elements
    const tabTextToImage = document.getElementById('tabTextToImage');
    const tabImageTransform = document.getElementById('tabImageTransform');
    const uploadSection = document.getElementById('uploadSection');
    const promptStepNum = document.getElementById('promptStepNum');
    const promptOptionalTag = document.getElementById('promptOptionalTag');

    // Upload Elements
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const dropContent = document.getElementById('dropContent');
    const previewContainer = document.getElementById('previewContainer');
    const imagePreview = document.getElementById('imagePreview');
    const fileNameDisplay = document.getElementById('fileName');
    const fileMetaDisplay = document.getElementById('fileMeta');
    const removeFileBtn = document.getElementById('removeFileBtn');

    // Preset & Prompt Elements
    const presetGrid = document.getElementById('presetGrid');
    const promptInput = document.getElementById('promptInput');
    const clearPromptBtn = document.getElementById('clearPromptBtn');
    const charCount = document.getElementById('charCount');

    // Action & Progress Elements
    const generateBtn = document.getElementById('generateBtn');
    const btnText = document.getElementById('btnText');
    const loadingState = document.getElementById('loadingState');
    const loadingBarFill = document.getElementById('loadingBarFill');
    const loadingStatusText = document.getElementById('loadingStatusText');

    // Result Showcase Elements
    const resultSection = document.getElementById('resultSection');
    const resultImage = document.getElementById('resultImage');
    const downloadBtn = document.getElementById('downloadBtn');
    const copyBtn = document.getElementById('copyBtn');
    const regenerateBtn = document.getElementById('regenerateBtn');

    // View Toggles & Comparison Elements
    const viewToggles = document.getElementById('viewToggles');
    const btnShowOutput = document.getElementById('btnShowOutput');
    const btnCompare = document.getElementById('btnCompare');
    const singleViewWrapper = document.getElementById('singleViewWrapper');
    const comparisonWrapper = document.getElementById('comparisonWrapper');
    const compOriginalImage = document.getElementById('compOriginalImage');
    const compResultImage = document.getElementById('compResultImage');

    // Lightbox Modal Elements
    const openModalBtn = document.getElementById('openModalBtn');
    const imageModal = document.getElementById('imageModal');
    const modalImage = document.getElementById('modalImage');
    const modalBackdrop = document.getElementById('modalBackdrop');
    const closeModalBtn = document.getElementById('closeModalBtn');

    // Toast & Hardware Elements
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');
    const closeToastBtn = document.getElementById('closeToastBtn');
    const hardwareBadge = document.getElementById('hardwareBadge');
    const badgeText = document.getElementById('badgeText');
    const statusDot = document.getElementById('statusDot');

    // Application State Variables
    let currentMode = 'text'; // 'text' | 'image'
    let currentFile = null;
    let currentFilePreviewUrl = null;
    let lastGeneratedImageUri = null;
    let progressInterval = null;

    // Check System Hardware Engine Status
    checkEngineStatus();

    async function checkEngineStatus() {
        try {
            const res = await fetch('/api/status');
            if (res.ok) {
                const data = await res.json();
                if (data.hardware) {
                    badgeText.textContent = `CPU Engine (${data.hardware.ram_gb}GB RAM · ${data.hardware.cpu_cores} Cores)`;
                }
                if (data.is_ready) {
                    statusDot.style.backgroundColor = '#22c55e';
                    statusDot.style.boxShadow = '0 0 10px #22c55e';
                } else {
                    statusDot.style.backgroundColor = '#eab308';
                    statusDot.style.boxShadow = '0 0 10px #eab308';
                }
            }
        } catch (e) {
            console.warn('Failed to fetch system hardware status:', e);
        }
    }

    // Toast Functions
    function showToast(msg) {
        toastMessage.textContent = msg;
        toast.classList.remove('hidden');
        setTimeout(() => hideToast(), 6000);
    }

    function hideToast() {
        toast.classList.add('hidden');
    }

    closeToastBtn.addEventListener('click', hideToast);

    // Mode Switcher Tabs Logic
    tabTextToImage.addEventListener('click', () => setMode('text'));
    tabImageTransform.addEventListener('click', () => setMode('image'));

    function setMode(mode) {
        currentMode = mode;
        if (mode === 'text') {
            tabTextToImage.classList.add('active');
            tabImageTransform.classList.remove('active');
            uploadSection.classList.add('hidden');
            promptStepNum.textContent = '1';
            promptOptionalTag.textContent = '(Describe desired creation)';
            btnText.textContent = 'Generate Image';
        } else {
            tabImageTransform.classList.add('active');
            tabTextToImage.classList.remove('active');
            uploadSection.classList.remove('hidden');
            promptStepNum.textContent = '2';
            promptOptionalTag.textContent = '(Optional - empty prompt creates auto variation)';
            btnText.textContent = 'Transform Image';
        }
        hideToast();
    }

    // Preset Prompt Chips Click Handlers
    const chipBtns = presetGrid.querySelectorAll('.chip-btn');
    chipBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            chipBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const presetText = btn.getAttribute('data-prompt');
            promptInput.value = presetText;
            updateCharCount();
            promptInput.focus();
        });
    });

    clearPromptBtn.addEventListener('click', () => {
        promptInput.value = '';
        chipBtns.forEach(b => b.classList.remove('active'));
        updateCharCount();
    });

    promptInput.addEventListener('input', () => {
        updateCharCount();
        chipBtns.forEach(b => b.classList.remove('active'));
    });

    function updateCharCount() {
        const len = promptInput.value.length;
        charCount.textContent = `${len} / 300`;
    }

    // Drag & Drop File Handlers
    ['dragenter', 'dragover'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove('dragover');
        });
    });

    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files && files.length > 0) {
            handleFileSelection(files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files && fileInput.files.length > 0) {
            handleFileSelection(fileInput.files[0]);
        }
    });

    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        clearFileSelection();
    });

    function handleFileSelection(file) {
        hideToast();

        // Validate File Size (10MB limit)
        if (file.size > 10 * 1024 * 1024) {
            showToast('Image file is too large. Maximum allowed size is 10 MB.');
            return;
        }

        currentFile = file;
        fileNameDisplay.textContent = file.name;
        
        // Display size in KB/MB
        const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
        fileMetaDisplay.textContent = `${sizeMb} MB`;

        // Render Local File Preview Thumbnail
        const reader = new FileReader();
        reader.onload = (e) => {
            currentFilePreviewUrl = e.target.result;
            imagePreview.src = currentFilePreviewUrl;
            compOriginalImage.src = currentFilePreviewUrl;

            dropContent.classList.add('hidden');
            previewContainer.classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    }

    function clearFileSelection() {
        currentFile = null;
        currentFilePreviewUrl = null;
        fileInput.value = '';
        imagePreview.src = '';
        compOriginalImage.src = '';
        fileNameDisplay.textContent = '';
        previewContainer.classList.add('hidden');
        dropContent.classList.remove('hidden');
    }

    // Dynamic Loading Progress Bar
    function startProgress() {
        loadingBarFill.style.width = '0%';
        loadingStatusText.textContent = 'Initializing CPU engine...';

        let width = 5;
        progressInterval = setInterval(() => {
            if (width < 90) {
                width += (90 - width) * 0.05;
                loadingBarFill.style.width = `${width}%`;

                if (width > 20 && width < 50) {
                    loadingStatusText.textContent = 'Denoising latents on CPU...';
                } else if (width >= 50 && width < 80) {
                    loadingStatusText.textContent = 'Decoding VAE frames...';
                } else if (width >= 80) {
                    loadingStatusText.textContent = 'Finalizing PNG output...';
                }
            }
        }, 600);
    }

    function finishProgress() {
        if (progressInterval) {
            clearInterval(progressInterval);
            progressInterval = null;
        }
        loadingBarFill.style.width = '100%';
    }

    // Image Generation Execution
    generateBtn.addEventListener('click', () => runGeneration());
    regenerateBtn.addEventListener('click', () => runGeneration());

    async function runGeneration() {
        hideToast();
        const promptText = promptInput.value.trim();

        if (currentMode === 'image' && !currentFile) {
            showToast('Please select an input image first to run Image Transformation.');
            return;
        }

        if (currentMode === 'text' && !promptText) {
            showToast('Please select a preset prompt or type your custom instruction.');
            return;
        }

        // Lock UI & Show Loading State
        generateBtn.disabled = true;
        regenerateBtn.disabled = true;
        resultSection.classList.add('hidden');
        loadingState.classList.remove('hidden');
        startProgress();

        const formData = new FormData();
        if (currentFile && (currentMode === 'image' || currentFile)) {
            formData.append('image', currentFile);
        }
        if (promptText) {
            formData.append('prompt', promptText);
        }

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            finishProgress();

            setTimeout(() => {
                loadingState.classList.add('hidden');
                generateBtn.disabled = false;
                regenerateBtn.disabled = false;

                if (response.ok && data.success) {
                    lastGeneratedImageUri = data.image;

                    // Update Image Output Sources
                    resultImage.src = lastGeneratedImageUri;
                    compResultImage.src = lastGeneratedImageUri;
                    downloadBtn.href = lastGeneratedImageUri;
                    modalImage.src = lastGeneratedImageUri;

                    // Always default to showing single generated output view
                    showSingleView();
                    if (currentFilePreviewUrl) {
                        btnCompare.classList.remove('hidden');
                    } else {
                        btnCompare.classList.add('hidden');
                    }

                    resultSection.classList.remove('hidden');
                    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                } else {
                    showToast(data.error || 'Generation failed. Please try again.');
                }
            }, 400);

        } catch (err) {
            finishProgress();
            loadingState.classList.add('hidden');
            generateBtn.disabled = false;
            regenerateBtn.disabled = false;
            showToast('Network error occurred. Please check connection and try again.');
            console.error('Generation Error:', err);
        }
    }

    // Output View Switching (Single vs Comparison)
    btnShowOutput.addEventListener('click', showSingleView);
    btnCompare.addEventListener('click', showComparisonView);

    function showSingleView() {
        btnShowOutput.classList.add('active');
        btnCompare.classList.remove('active');
        singleViewWrapper.classList.remove('hidden');
        comparisonWrapper.classList.add('hidden');
    }

    function showComparisonView() {
        btnCompare.classList.add('active');
        btnShowOutput.classList.remove('active');
        comparisonWrapper.classList.remove('hidden');
        singleViewWrapper.classList.add('hidden');
    }

    // Copy Base64 / Image Data to Clipboard
    copyBtn.addEventListener('click', async () => {
        if (!lastGeneratedImageUri) return;
        try {
            const res = await fetch(lastGeneratedImageUri);
            const blob = await res.blob();
            await navigator.clipboard.write([
                new ClipboardItem({ [blob.type]: blob })
            ]);
            showToast('Image copied to clipboard! 📋');
        } catch (e) {
            showToast('Direct image copy unsupported by browser. You can use Download PNG button.');
        }
    });

    // Lightbox Modal Controls
    openModalBtn.addEventListener('click', () => {
        if (lastGeneratedImageUri) {
            imageModal.classList.remove('hidden');
        }
    });

    [closeModalBtn, modalBackdrop].forEach(el => {
        el.addEventListener('click', () => {
            imageModal.classList.add('hidden');
        });
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !imageModal.classList.contains('hidden')) {
            imageModal.classList.add('hidden');
        }
    });
});
