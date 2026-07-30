// static/script.js

// Global variables
let currentFile = null;
let analysisResults = null;

// Document ready function
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkLocalStorage();
    initializeTooltips();
    setupDragAndDrop();
});

// Initialize all event listeners
function initializeEventListeners() {
    // File input change
    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
    }

    // Form submission
    const uploadForm = document.getElementById('uploadForm');
    if (uploadForm) {
        uploadForm.addEventListener('submit', handleFormSubmit);
    }

    // Clear file button
    const clearBtn = document.getElementById('clearFile');
    if (clearBtn) {
        clearBtn.addEventListener('click', clearFile);
    }

    // Target role change
    const targetRole = document.getElementById('targetRole');
    if (targetRole) {
        targetRole.addEventListener('change', updateRoleInfo);
    }

    // Window resize
    window.addEventListener('resize', debounce(handleResize, 250));
}

// Handle file selection
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        validateAndSetFile(file);
    }
}

// Validate and set the selected file
function validateAndSetFile(file) {
    const validTypes = [
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'text/plain'
    ];
    
    const fileExtension = file.name.split('.').pop().toLowerCase();
    const validExtensions = ['pdf', 'doc', 'docx', 'txt'];
    
    if (validTypes.includes(file.type) || validExtensions.includes(fileExtension)) {
        currentFile = file;
        updateFileInfo(file);
        enableAnalyzeButton(true);
        showNotification('File selected successfully!', 'success');
    } else {
        showNotification('Please upload a valid PDF, DOC, DOCX, or TXT file.', 'error');
        clearFile();
    }
}

// Update file info display
function updateFileInfo(file) {
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const fileSize = document.getElementById('fileSize');
    const fileIcon = document.getElementById('fileIcon');
    
    if (fileInfo && fileName) {
        fileName.textContent = file.name;
        
        if (fileSize) {
            fileSize.textContent = formatFileSize(file.size);
        }
        
        if (fileIcon) {
            const extension = file.name.split('.').pop().toLowerCase();
            setFileIcon(fileIcon, extension);
        }
        
        fileInfo.style.display = 'flex';
        fileInfo.classList.add('fadeIn');
    }
}

// Set appropriate file icon based on extension
function setFileIcon(iconElement, extension) {
    const icons = {
        pdf: 'fa-file-pdf',
        doc: 'fa-file-word',
        docx: 'fa-file-word',
        txt: 'fa-file-alt'
    };
    
    iconElement.className = `fas ${icons[extension] || 'fa-file'}`;
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Clear selected file
function clearFile() {
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    
    if (fileInput) fileInput.value = '';
    if (fileInfo) fileInfo.style.display = 'none';
    
    currentFile = null;
    enableAnalyzeButton(false);
}

// Enable/disable analyze button
function enableAnalyzeButton(enable) {
    const analyzeBtn = document.getElementById('analyzeBtn');
    if (analyzeBtn) {
        analyzeBtn.disabled = !enable;
        if (enable) {
            analyzeBtn.classList.remove('disabled');
        } else {
            analyzeBtn.classList.add('disabled');
        }
    }
}

// Handle form submission
async function handleFormSubmit(event) {
    event.preventDefault();
    
    if (!currentFile) {
        showNotification('Please select a file first.', 'warning');
        return;
    }
    
    const formData = new FormData();
    formData.append('resume', currentFile);
    
    const targetRole = document.getElementById('targetRole');
    if (targetRole) {
        formData.append('target_role', targetRole.value);
    }
    
    // Show loading
    showLoading(true);
    
    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const html = await response.text();
            document.open();
            document.write(html);
            document.close();
        } else {
            const error = await response.json();
            showNotification('Error: ' + error.error, 'error');
            showLoading(false);
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error uploading file: ' + error.message, 'error');
        showLoading(false);
    }
}

// Show/hide loading indicator
function showLoading(show) {
    const loading = document.getElementById('loading');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (loading) {
        loading.style.display = show ? 'block' : 'none';
    }
    
    if (analyzeBtn) {
        analyzeBtn.disabled = show;
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.innerHTML = `
        <i class="fas ${getNotificationIcon(type)}"></i>
        <span>${message}</span>
    `;
    
    // Style the notification
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    notification.style.animation = 'slideIn 0.3s ease';
    
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Get icon for notification type
function getNotificationIcon(type) {
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    return icons[type] || icons.info;
}

// Setup drag and drop
function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    
    if (!uploadArea) return;
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });
    
    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, unhighlight, false);
    });
    
    uploadArea.addEventListener('drop', handleDrop, false);
}

// Prevent default drag/drop behaviors
function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// Highlight drop area
function highlight() {
    const uploadArea = document.getElementById('uploadArea');
    if (uploadArea) {
        uploadArea.classList.add('dragover');
    }
}

// Unhighlight drop area
function unhighlight() {
    const uploadArea = document.getElementById('uploadArea');
    if (uploadArea) {
        uploadArea.classList.remove('dragover');
    }
}

// Handle file drop
function handleDrop(e) {
    const dt = e.dataTransfer;
    const file = dt.files[0];
    
    if (file) {
        validateAndSetFile(file);
    }
}

// Update role information
function updateRoleInfo() {
    const role = document.getElementById('targetRole').value;
    const roleInfo = document.getElementById('roleInfo');
    
    const roleDescriptions = {
        'Software Engineer': 'Design, develop, and maintain software applications',
        'Data Scientist': 'Analyze and interpret complex data to help decision-making',
        'Web Developer': 'Build and maintain websites and web applications'
    };
    
    if (roleInfo) {
        roleInfo.textContent = roleDescriptions[role] || '';
    }
}

// Initialize tooltips
function initializeTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

// Show tooltip
function showTooltip(event) {
    const element = event.target;
    const text = element.getAttribute('data-tooltip');
    
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip-popup';
    tooltip.textContent = text;
    tooltip.style.position = 'absolute';
    tooltip.style.background = '#333';
    tooltip.style.color = '#fff';
    tooltip.style.padding = '5px 10px';
    tooltip.style.borderRadius = '4px';
    tooltip.style.fontSize = '14px';
    tooltip.style.zIndex = '10000';
    
    document.body.appendChild(tooltip);
    
    const rect = element.getBoundingClientRect();
    tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
    tooltip.style.left = rect.left + (rect.width - tooltip.offsetWidth) / 2 + 'px';
    
    element._tooltip = tooltip;
}

// Hide tooltip
function hideTooltip(event) {
    const element = event.target;
    if (element._tooltip) {
        document.body.removeChild(element._tooltip);
        delete element._tooltip;
    }
}

// Check local storage for saved data
function checkLocalStorage() {
    const savedRole = localStorage.getItem('preferredRole');
    if (savedRole) {
        const roleSelect = document.getElementById('targetRole');
        if (roleSelect) {
            roleSelect.value = savedRole;
        }
    }
}

// Save to local storage
function saveToLocalStorage(key, value) {
    try {
        localStorage.setItem(key, value);
    } catch (e) {
        console.warn('Local storage is not available');
    }
}

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Handle window resize
function handleResize() {
    // Adjust UI elements on resize if needed
    console.log('Window resized');
}

// Export results as PDF
function exportAsPDF() {
    showNotification('PDF export feature coming soon!', 'info');
}

// Share results
function shareResults() {
    if (navigator.share) {
        navigator.share({
            title: 'Resume Analysis Results',
            text: 'Check out my resume analysis results!',
            url: window.location.href
        }).catch(console.error);
    } else {
        showNotification('Sharing not supported on this browser', 'warning');
    }
}

// Print results
function printResults() {
    window.print();
}

// Smooth scroll to element
function smoothScroll(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// Add animation to elements when they come into view
function observeElements() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fadeIn');
            }
        });
    });
    
    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        observer.observe(el);
    });
}

// Initialize charts if Chart.js is available
function initializeCharts(data) {
    if (typeof Chart === 'undefined') {
        console.warn('Chart.js is not loaded');
        return;
    }
    
    // Skills radar chart
    const ctx = document.getElementById('skillsChart');
    if (ctx) {
        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: data.skills.labels,
                datasets: [{
                    label: 'Your Skills',
                    data: data.skills.values,
                    backgroundColor: 'rgba(102, 126, 234, 0.2)',
                    borderColor: '#667eea',
                    pointBackgroundColor: '#667eea'
                }]
            },
            options: {
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 10
                    }
                }
            }
        });
    }
}

// Handle keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl+O to open file
    if (e.ctrlKey && e.key === 'o') {
        e.preventDefault();
        document.getElementById('fileInput')?.click();
    }
    
    // Ctrl+Enter to submit
    if (e.ctrlKey && e.key === 'Enter') {
        e.preventDefault();
        document.getElementById('analyzeBtn')?.click();
    }
});

// Export functions for use in HTML
window.resumeAnalyzer = {
    clearFile,
    exportAsPDF,
    shareResults,
    printResults,
    smoothScroll
};