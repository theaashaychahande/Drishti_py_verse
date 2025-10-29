document.addEventListener('DOMContentLoaded', function() {
    const uploadModeBtn = document.getElementById('uploadMode');
    const cameraModeBtn = document.getElementById('cameraMode');
    const uploadSection = document.getElementById('uploadSection');
    const cameraSection = document.getElementById('cameraSection');
    
    uploadModeBtn.addEventListener('click', function(event) {
        uploadModeBtn.classList.add('active');
        cameraModeBtn.classList.remove('active');
        uploadSection.classList.add('active');
        cameraSection.classList.remove('active');
        
        createRippleEffect(uploadModeBtn, event);
    });
    
    cameraModeBtn.addEventListener('click', function(event) {
        cameraModeBtn.classList.add('active');
        uploadModeBtn.classList.remove('active');
        cameraSection.classList.add('active');
        uploadSection.classList.remove('active');
        
        createRippleEffect(cameraModeBtn, event);
    });
    
    const imageUpload = document.getElementById('imageUpload');
    const imagePreview = document.getElementById('imagePreview');
    const previewContainer = document.getElementById('previewContainer');
    
    imageUpload.addEventListener('change', function(e) {
        if (e.target.files && e.target.files[0]) {
            const reader = new FileReader();
            
            reader.onload = function(event) {
                imagePreview.src = event.target.result;
                previewContainer.style.display = 'block';
                
                // Show filter options
                const filterOptions = document.getElementById('filterOptions');
                if (filterOptions) {
                    filterOptions.style.display = 'block';
                }
            }
            
            reader.readAsDataURL(e.target.files[0]);
        }
    });
    
    // Drag and drop functionality
    const uploadArea = document.querySelector('.upload-area');
    
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#ff4b4b';
        uploadArea.style.backgroundColor = 'rgba(0, 0, 0, 0.5)';
    });
    
    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#5a5aaa';
        uploadArea.style.backgroundColor = 'rgba(0, 0, 0, 0.3)';
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#5a5aaa';
        uploadArea.style.backgroundColor = 'rgba(0, 0, 0, 0.3)';
        
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            imageUpload.files = e.dataTransfer.files;
            const reader = new FileReader();
            
            reader.onload = function(event) {
                imagePreview.src = event.target.result;
                previewContainer.style.display = 'block';
                
                // Show filter options
                const filterOptions = document.getElementById('filterOptions');
                if (filterOptions) {
                    filterOptions.style.display = 'block';
                }
            }
            
            reader.readAsDataURL(e.dataTransfer.files[0]);
        }
    });
    
    // Image analysis
    const analyzeBtn = document.getElementById('analyzeBtn');
    let currentFilter = 'none';
    
    // Filter buttons functionality
    const filterButtons = document.querySelectorAll('.filter-btn');
    filterButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all buttons
            filterButtons.forEach(btn => btn.classList.remove('active'));
            
            // Add active class to clicked button
            this.classList.add('active');
            
            // Get filter type
            currentFilter = this.getAttribute('data-filter');
            
            // Apply filter to image
            applyFilter(imagePreview, currentFilter);
        });
    });
    
    analyzeBtn.addEventListener('click', function() {
        if (!imagePreview.src || imagePreview.src === window.location.href) {
            alert('Please upload an image first');
            return;
        }
        
        // Show loading state
        analyzeBtn.textContent = 'Analyzing...';
        analyzeBtn.disabled = true;
        
        // Show loading spinner
        const loadingSpinner = document.getElementById('loadingSpinner');
        if (loadingSpinner) {
            loadingSpinner.style.display = 'block';
        }
        
        // Send image to backend for analysis
        fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                image: imagePreview.src,
                filter: currentFilter
            })
        })
        .then(response => response.json())
        .then(data => {
            displayResults(data);
            analyzeBtn.textContent = 'Analyze Image';
            analyzeBtn.disabled = false;
            
            // Hide loading spinner
            const loadingSpinner = document.getElementById('loadingSpinner');
            if (loadingSpinner) {
                loadingSpinner.style.display = 'none';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            document.getElementById('results').innerHTML = '<p class="error">❌ Error analyzing image. Please try again.</p>';
            analyzeBtn.textContent = 'Analyze Image';
            analyzeBtn.disabled = false;
            
            // Hide loading spinner
            const loadingSpinner = document.getElementById('loadingSpinner');
            if (loadingSpinner) {
                loadingSpinner.style.display = 'none';
            }
        });
    });
    
    // Camera functionality
    const startCameraBtn = document.getElementById('startCameraBtn');
    const stopCameraBtn = document.getElementById('stopCameraBtn');
    const videoFeed = document.getElementById('videoFeed');
    const videoContainer = document.getElementById('videoContainer');
    
    startCameraBtn.addEventListener('click', function() {
        fetch('/start_camera')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                videoFeed.src = '/video_feed';
                videoFeed.style.display = 'block';
                videoContainer.style.display = 'block';
                startCameraBtn.style.display = 'none';
                stopCameraBtn.style.display = 'inline-block';
            } else {
                alert('Failed to start camera: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to start camera. Please check console for details.');
        });
    });
    
    stopCameraBtn.addEventListener('click', function() {
        fetch('/stop_camera')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                videoFeed.src = '';
                videoFeed.style.display = 'none';
                videoContainer.style.display = 'none';
                startCameraBtn.style.display = 'inline-block';
                stopCameraBtn.style.display = 'none';
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    });
    
    // Display results with animation
    function displayResults(data) {
        const resultsContainer = document.getElementById('results');
        const resultsSection = document.querySelector('.results-container');
        
        if (data.error) {
            resultsContainer.innerHTML = `<p class="error">❌ Error: ${data.error}</p>`;
            resultsSection.classList.add('visible');
            return;
        }
        
        let resultsHTML = '';
        
        if (data.objects && data.objects.length > 0) {
            resultsHTML += `
                <div class="object-list animated fadeInUp">
                    <h3>🎯 Objects Detected:</h3>
                    <ul>
                        ${data.objects.map(obj => `<li class="animated fadeInUp">${obj}</li>`).join('')}
                    </ul>
                </div>
            `;
        } else {
            resultsHTML += '<p class="no-results animated fadeInUp">🔍 No prominent objects detected</p>';
        }
        
        if (data.text) {
            resultsHTML += `
                <div class="text-result animated fadeInUp">
                    <h3>📖 Text Found:</h3>
                    <p>${data.text}</p>
                </div>
            `;
        } else {
            resultsHTML += '<p class="no-results animated fadeInUp">📝 No text detected</p>';
        }
        
        resultsContainer.innerHTML = resultsHTML;
        
        // Animate results container
        setTimeout(() => {
            resultsSection.classList.add('visible');
        }, 100);
        
        // Add confetti effect for successful detection
        if ((data.objects && data.objects.length > 0) || data.text) {
            createConfetti();
        }
    }
    
    // Apply filter function
    function applyFilter(imageElement, filterType) {
        switch(filterType) {
            case 'grayscale':
                imageElement.style.filter = 'grayscale(100%)';
                break;
            case 'sepia':
                imageElement.style.filter = 'sepia(100%)';
                break;
            case 'invert':
                imageElement.style.filter = 'invert(100%)';
                break;
            case 'blur':
                imageElement.style.filter = 'blur(5px)';
                break;
            default:
                imageElement.style.filter = 'none';
        }
    }
    
    // Ripple effect function
    function createRippleEffect(button, event) {
        const ripple = document.createElement('span');
        ripple.classList.add('ripple');
        
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = event.clientX - rect.left - size / 2;
        const y = event.clientY - rect.top - size / 2;
        
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        
        button.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }
    
    // Confetti effect function
    function createConfetti() {
        const confettiCount = 50;
        const confettiContainer = document.createElement('div');
        confettiContainer.classList.add('confetti-container');
        
        for (let i = 0; i < confettiCount; i++) {
            const confetti = document.createElement('div');
            confetti.classList.add('confetti');
            
            // Random properties
            const colors = ['#f093fb', '#f5576c', '#42e695', '#3bb2b8', '#667eea', '#764ba2'];
            const color = colors[Math.floor(Math.random() * colors.length)];
            const left = Math.random() * 100;
            const animationDelay = Math.random() * 2;
            const animationDuration = Math.random() * 3 + 2;
            
            confetti.style.backgroundColor = color;
            confetti.style.left = left + '%';
            confetti.style.animationDelay = animationDelay + 's';
            confetti.style.animationDuration = animationDuration + 's';
            
            confettiContainer.appendChild(confetti);
        }
        
        document.body.appendChild(confettiContainer);
        
        // Remove confetti after animation completes
        setTimeout(() => {
            confettiContainer.remove();
        }, 5000);
    }
});
