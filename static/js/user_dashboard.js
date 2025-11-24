document.addEventListener('DOMContentLoaded', function() {
    loadTierBenefits();
    setupEventListeners();
});

function setupEventListeners() {
    // Referral form submission
    const referralForm = document.getElementById('referral-form');
    if (referralForm) {
        referralForm.addEventListener('submit', handleReferralSubmit);
    }

    // CSV upload form submission
    const csvForm = document.getElementById('csv-form');
    if (csvForm) {
        csvForm.addEventListener('submit', handleCsvUpload);
    }
}

function showTab(tabName) {
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(content => {
        content.classList.remove('active');
    });

    // Remove active class from all tab buttons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(button => {
        button.classList.remove('active');
    });

    // Show selected tab content
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }

    // Add active class to clicked button
    const clickedButton = event.target;
    clickedButton.classList.add('active');
}

async function loadTierBenefits() {
    try {
        const response = await fetch('/api/tier-benefits');
        const benefits = await response.json();
        
        const container = document.getElementById('tier-benefits-content');
        let html = '<div class="benefits-grid">';
        
        for (const [tier, data] of Object.entries(benefits)) {
            const currentUserTier = document.querySelector('.tier-bronze, .tier-silver, .tier-gold, .tier-diamond');
            const isCurrentTier = currentUserTier && currentUserTier.textContent.trim() === tier;
            
            html += `
                <div class="benefit-tier ${isCurrentTier ? 'current' : ''}">
                    <h4 class="tier-${tier.toLowerCase()}">${tier}</h4>
                    <p><strong>Points needed:</strong> ${data.points_needed}</p>
                    <p><strong>Free courses:</strong> ${data.free_courses}</p>
                    <p><strong>Product discount:</strong> ${data.discount}%</p>
                    <p><strong>Referral bonus:</strong> ${data.referral_bonus}%</p>
                </div>
            `;
        }
        
        html += '</div>';
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading tier benefits:', error);
        document.getElementById('tier-benefits-content').innerHTML = 'Error loading tier benefits';
    }
}

async function handleReferralSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    try {
        const response = await fetch('/api/referrals', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert(`Referral added successfully! Referral ID: ${result.referral_id}`);
            event.target.reset();
            // Reload page to update statistics
            window.location.reload();
        } else {
            alert(`Error: ${result.error}`);
        }
    } catch (error) {
        console.error('Error submitting referral:', error);
        alert('Error submitting referral. Please try again.');
    }
}

async function handleCsvUpload(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const resultsDiv = document.getElementById('csv-results');
    
    try {
        resultsDiv.style.display = 'block';
        resultsDiv.className = '';
        resultsDiv.innerHTML = 'Processing CSV file...';
        
        const response = await fetch('/api/upload/csv', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok) {
            resultsDiv.className = 'success';
            let html = `<h4>Upload completed successfully!</h4>`;
            html += `<p>Successfully imported: ${result.successful_imports} referrals</p>`;
            
            if (result.errors && result.errors.length > 0) {
                html += `<h5>Errors encountered:</h5><ul>`;
                result.errors.forEach(error => {
                    html += `<li>${error}</li>`;
                });
                html += `</ul>`;
            }
            
            resultsDiv.innerHTML = html;
            event.target.reset();
            
            // Reload page after 3 seconds to update statistics
            setTimeout(() => {
                window.location.reload();
            }, 3000);
        } else {
            resultsDiv.className = 'error';
            resultsDiv.innerHTML = `<h4>Upload failed</h4><p>${result.error}</p>`;
        }
    } catch (error) {
        console.error('Error uploading CSV:', error);
        resultsDiv.className = 'error';
        resultsDiv.innerHTML = '<h4>Upload failed</h4><p>Please try again.</p>';
    }
}

function downloadTemplate() {
    const csvContent = 'name,phone,city,relationship,qualification,course_interested,email\n' +
                      'John Doe,1234567890,New York,Friend,Graduate,Web Development,john@example.com\n' +
                      'Jane Smith,9876543210,Los Angeles,Colleague,MBA,Data Science,';
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.setAttribute('hidden', '');
    a.setAttribute('href', url);
    a.setAttribute('download', 'referral_template.csv');
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// Auto-logout after 15 minutes of inactivity
let lastActivity = Date.now();
let logoutTimer;

function resetLogoutTimer() {
    lastActivity = Date.now();
    clearTimeout(logoutTimer);
    logoutTimer = setTimeout(() => {
        alert('Your session has expired due to inactivity. You will be logged out.');
        window.location.href = '/logout';
    }, 15 * 60 * 1000); // 15 minutes
}

// Reset timer on user activity
document.addEventListener('click', resetLogoutTimer);
document.addEventListener('keypress', resetLogoutTimer);
document.addEventListener('scroll', resetLogoutTimer);

// Initialize logout timer
resetLogoutTimer();