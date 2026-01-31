// SQLiLearn - Interactive JavaScript for the Platform

/**
 * Toast Notification System
 * Displays feedback messages to users
 */
function showToast(message, type = 'success') {
    // Remove any existing toasts
    const existingToast = document.querySelector('.toast');
    if (existingToast) {
        existingToast.remove();
    }

    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    // Add icon based on type
    const icon = type === 'success' ? '✓' : '✕';
    
    toast.innerHTML = `
        <span class="toast-icon">${icon}</span>
        <span>${message}</span>
    `;
    
    // Add to document
    document.body.appendChild(toast);
    
    // Auto-remove after 4 seconds
    setTimeout(() => {
        toast.classList.add('hide');
        setTimeout(() => {
            toast.remove();
        }, 300);
    }, 4000);
}

/**
 * Form Validation Utility
 * Validates email format
 */
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(String(email).toLowerCase());
}

/**
 * Form Validation Utility
 * Validates password strength
 */
function validatePassword(password) {
    if (password.length < 6) {
        return {
            valid: false,
            message: 'Password must be at least 6 characters long'
        };
    }
    return {
        valid: true,
        message: 'Password is valid'
    };
}

/**
 * Session Management
 * Check if user is authenticated
 */
function isAuthenticated() {
    return sessionStorage.getItem('userName') !== null && 
           sessionStorage.getItem('userEmail') !== null;
}

/**
 * Session Management
 * Get current user info
 */
function getCurrentUser() {
    return {
        name: sessionStorage.getItem('userName'),
        email: sessionStorage.getItem('userEmail')
    };
}

/**
 * Session Management
 * Clear user session
 */
function clearSession() {
    sessionStorage.clear();
}

/**
 * Progress Calculation
 * Calculate circular progress for SVG
 */
function setCircularProgress(completed, total) {
    const percentage = (completed / total) * 100;
    const circumference = 2 * Math.PI * 54; // radius = 54
    const offset = circumference - (percentage / 100) * circumference;
    
    const circles = document.querySelectorAll('.circular-progress .fg');
    circles.forEach(circle => {
        circle.style.strokeDashoffset = offset;
    });
}

/**
 * Tab Management
 * Switch between tabs in the lab interface
 */
function switchTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab content
    const targetContent = document.getElementById(tabName + '-content');
    if (targetContent) {
        targetContent.classList.add('active');
    }
    
    // Find and activate the clicked button
    document.querySelectorAll('.tab-btn').forEach(btn => {
        if (btn.textContent.toLowerCase().includes(tabName)) {
            btn.classList.add('active');
        }
    });
}

/**
 * Local Storage Helper
 * Save user progress
 */
function saveProgress(labId, completed = false, score = 0) {
    let progress = JSON.parse(localStorage.getItem('labProgress')) || {};
    
    if (!progress[labId]) {
        progress[labId] = {
            completed: false,
            score: 0,
            attempts: 0,
            lastAttempt: null
        };
    }
    
    progress[labId].completed = completed;
    progress[labId].score = Math.max(progress[labId].score, score);
    progress[labId].attempts += 1;
    progress[labId].lastAttempt = new Date().toISOString();
    
    localStorage.setItem('labProgress', JSON.stringify(progress));
    
    return progress[labId];
}

/**
 * Local Storage Helper
 * Get user progress for a lab
 */
function getProgress(labId) {
    const progress = JSON.parse(localStorage.getItem('labProgress')) || {};
    return progress[labId] || {
        completed: false,
        score: 0,
        attempts: 0,
        lastAttempt: null
    };
}

/**
 * Local Storage Helper
 * Get overall progress statistics
 */
function getOverallProgress() {
    const progress = JSON.parse(localStorage.getItem('labProgress')) || {};
    const labIds = Object.keys(progress);
    
    const completedLabs = labIds.filter(id => progress[id].completed).length;
    const totalScore = labIds.reduce((sum, id) => sum + progress[id].score, 0);
    const totalAttempts = labIds.reduce((sum, id) => sum + progress[id].attempts, 0);
    
    return {
        completedLabs,
        totalLabs: 10, // Total number of labs
        totalScore,
        totalAttempts,
        completionPercentage: (completedLabs / 10) * 100
    };
}

/**
 * Animation Helper
 * Animate numbers counting up
 */
function animateNumber(element, target, duration = 1000) {
    const start = 0;
    const increment = target / (duration / 16); // 60 FPS
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 16);
}

/**
 * Security Helper
 * Sanitize user input for display (prevent XSS)
 */
function sanitizeHTML(str) {
    const temp = document.createElement('div');
    temp.textContent = str;
    return temp.innerHTML;
}

/**
 * URL Helper
 * Get query parameter from URL
 */
function getQueryParam(param) {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get(param);
}

/**
 * Dark Mode Toggle (if needed in future)
 */
function toggleDarkMode() {
    document.body.classList.toggle('light-mode');
    const isDarkMode = !document.body.classList.contains('light-mode');
    localStorage.setItem('darkMode', isDarkMode);
}

/**
 * Initialize Dark Mode Preference
 */
function initDarkMode() {
    const darkMode = localStorage.getItem('darkMode');
    if (darkMode === 'false') {
        document.body.classList.add('light-mode');
    }
}

/**
 * Keyboard Shortcuts Handler
 */
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K: Focus search (if search exists)
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[type="search"]');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Esc: Close modals or clear focus
    if (e.key === 'Escape') {
        const activeElement = document.activeElement;
        if (activeElement) {
            activeElement.blur();
        }
    }
});

/**
 * Auto-save form data (for longer forms)
 */
function enableAutoSave(formId, storageKey) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    // Load saved data
    const savedData = localStorage.getItem(storageKey);
    if (savedData) {
        const data = JSON.parse(savedData);
        Object.keys(data).forEach(key => {
            const input = form.elements[key];
            if (input && input.type !== 'password') {
                input.value = data[key];
            }
        });
    }
    
    // Save on input
    form.addEventListener('input', function() {
        const formData = {};
        Array.from(form.elements).forEach(element => {
            if (element.name && element.type !== 'password') {
                formData[element.name] = element.value;
            }
        });
        localStorage.setItem(storageKey, JSON.stringify(formData));
    });
    
    // Clear on submit
    form.addEventListener('submit', function() {
        localStorage.removeItem(storageKey);
    });
}

/**
 * Loading Spinner
 * Show/hide loading state
 */
function showLoading(element, show = true) {
    if (show) {
        element.disabled = true;
        element.dataset.originalText = element.textContent;
        element.textContent = 'Loading...';
    } else {
        element.disabled = false;
        element.textContent = element.dataset.originalText;
    }
}

/**
 * Copy to Clipboard
 * Copy text to clipboard with feedback
 */
async function copyToClipboard(text, successMessage = 'Copied to clipboard!') {
    try {
        await navigator.clipboard.writeText(text);
        showToast(successMessage, 'success');
    } catch (err) {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast(successMessage, 'success');
    }
}

/**
 * Debounce Function
 * Limits the rate at which a function can fire
 */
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

/**
 * Format Date
 * Format ISO date string to readable format
 */
function formatDate(isoString) {
    const date = new Date(isoString);
    const options = { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return date.toLocaleDateString('en-US', options);
}

/**
 * Calculate Time Ago
 * Get relative time string (e.g., "2 hours ago")
 */
function timeAgo(isoString) {
    const date = new Date(isoString);
    const seconds = Math.floor((new Date() - date) / 1000);
    
    let interval = seconds / 31536000;
    if (interval > 1) return Math.floor(interval) + " years ago";
    
    interval = seconds / 2592000;
    if (interval > 1) return Math.floor(interval) + " months ago";
    
    interval = seconds / 86400;
    if (interval > 1) return Math.floor(interval) + " days ago";
    
    interval = seconds / 3600;
    if (interval > 1) return Math.floor(interval) + " hours ago";
    
    interval = seconds / 60;
    if (interval > 1) return Math.floor(interval) + " minutes ago";
    
    return "just now";
}

/**
 * Initialize tooltips (if needed)
 */
function initTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', function(e) {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.dataset.tooltip;
            tooltip.style.position = 'absolute';
            tooltip.style.background = 'var(--card-bg)';
            tooltip.style.padding = 'var(--spacing-xs) var(--spacing-sm)';
            tooltip.style.borderRadius = 'var(--radius-sm)';
            tooltip.style.fontSize = '0.85rem';
            tooltip.style.zIndex = '1000';
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.top = (rect.top - tooltip.offsetHeight - 5) + 'px';
            tooltip.style.left = (rect.left + rect.width / 2 - tooltip.offsetWidth / 2) + 'px';
            
            this.tooltipElement = tooltip;
        });
        
        element.addEventListener('mouseleave', function() {
            if (this.tooltipElement) {
                this.tooltipElement.remove();
                this.tooltipElement = null;
            }
        });
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initDarkMode();
    initTooltips();
});

// Export functions for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        showToast,
        validateEmail,
        validatePassword,
        isAuthenticated,
        getCurrentUser,
        clearSession,
        saveProgress,
        getProgress,
        getOverallProgress,
        switchTab,
        sanitizeHTML,
        copyToClipboard,
        debounce,
        formatDate,
        timeAgo
    };
}
