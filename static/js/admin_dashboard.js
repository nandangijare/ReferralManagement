document.addEventListener('DOMContentLoaded', function () {
    loadUsers();
    loadReferrals();
    loadCounsellors();
    loadLogs();
    setupEventListeners();
});

function setupEventListeners() {
    // Add user form submission
    const addUserForm = document.getElementById('add-user-form');
    if (addUserForm) {
        addUserForm.addEventListener('submit', handleAddUser);
    }

    // Edit referral form submission
    const editReferralForm = document.getElementById('edit-referral-form');
    if (editReferralForm) {
        editReferralForm.addEventListener('submit', handleEditReferral);
    }

    // Add counsellor form submission
    const addCounsellorForm = document.getElementById('add-counsellor-form');
    if (addCounsellorForm) {
        addCounsellorForm.addEventListener('submit', handleAddCounsellor);
    }

    // Status change for admission amount field
    const statusSelect = document.getElementById('edit-status');
    if (statusSelect) {
        statusSelect.addEventListener('change', toggleAdmissionAmount);
    }

    // Upload user CSV form submission
    const uploadUserCsvForm = document.getElementById('upload-user-csv-form');
    if (uploadUserCsvForm) {
        uploadUserCsvForm.addEventListener('submit', handleUserCsvUpload);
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

async function loadUsers() {
    try {
        const response = await fetch('/api/admin/users');
        const users = await response.json();

        const tbody = document.getElementById('users-tbody');
        tbody.innerHTML = '';

        users.forEach(user => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${user.username}</td>
                <td>${user.name}</td>
                <td><span class="tier-${user.tier.toLowerCase()}">${user.tier}</span></td>
                <td>${user.points}</td>
                <td>${user.referrals ? user.referrals.length : 0}</td>
                <td>
                    <button class="action-btn btn-edit" onclick="editUserPoints('${user.username}', ${user.points})">
                        Edit Points
                    </button>
                    <button class="action-btn btn-reset-password" onclick="resetPassword('${user.username}')">
                        Reset Password
                    </button>
                    <button class="action-btn btn-delete" onclick="deleteUser('${user.username}')">
                        Delete
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

async function loadReferrals() {
    try {
        const response = await fetch('/api/admin/referrals');
        const referrals = await response.json();

        const tbody = document.getElementById('referrals-tbody');
        tbody.innerHTML = '';

        referrals.forEach(referral => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${referral.id}</td>
                <td>${referral.referrer}</td>
                <td>${referral.name}</td>
                <td>${referral.phone}</td>
                <td>${referral.course_interested}</td>
                <td><span class="status-${referral.status.toLowerCase()}">${referral.status}</span></td>
                <td>${referral.points_awarded}</td>
                <td>
                    <button class="action-btn btn-edit" onclick="editReferral('${referral.id}', '${referral.status}', ${referral.admission_amount || 0})">
                        Edit Status
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading referrals:', error);
    }
}

async function loadCounsellors() {
    try {
        const response = await fetch('/api/admin/counsellors');
        const counsellors = await response.json();

        const tbody = document.getElementById('counsellors-tbody');
        if (tbody) {
            tbody.innerHTML = '';

            counsellors.forEach(counsellor => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${counsellor.name}</td>
                    <td>${counsellor.email}</td>
                    <td>${counsellor.phone}</td>
                    <td>
                        <button class="action-btn btn-delete" onclick="deleteCounsellor('${counsellor.id}')">
                            Delete
                        </button>
                    </td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('Error loading counsellors:', error);
    }
}

async function loadLogs() {
    try {
        const response = await fetch('/data/logs.json');
        const data = await response.json();

        const logsContainer = document.getElementById('logs-content');
        logsContainer.innerHTML = '';

        if (data.logs && data.logs.length > 0) {
            // Show last 50 logs, most recent first
            const recentLogs = data.logs.slice(-50).reverse();

            recentLogs.forEach(log => {
                const logEntry = document.createElement('div');
                logEntry.className = 'log-entry';
                logEntry.innerHTML = `
                    <div class="log-timestamp">${new Date(log.timestamp).toLocaleString()}</div>
                    <div class="log-action"><strong>${log.user}:</strong> ${log.action}</div>
                `;
                logsContainer.appendChild(logEntry);
            });
        } else {
            logsContainer.innerHTML = '<p>No logs available</p>';
        }
    } catch (error) {
        console.error('Error loading logs:', error);
        document.getElementById('logs-content').innerHTML = '<p>Error loading logs</p>';
    }
}

async function handleAddUser(event) {
    event.preventDefault();

    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const response = await fetch('/api/admin/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            alert('User added successfully!');
            closeModal('addUserModal');
            event.target.reset();
            loadUsers();
        } else {
            alert(`Error: ${result.error}`);
        }
    } catch (error) {
        console.error('Error adding user:', error);
        alert('Error adding user. Please try again.');
    }
}

async function handleEditReferral(event) {
    event.preventDefault();

    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const response = await fetch('/api/admin/referrals', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            alert('Referral updated successfully!');
            closeModal('editReferralModal');
            loadReferrals();
            loadUsers(); // Reload to update points
        } else {
            alert(`Error: ${result.error}`);
        }
    } catch (error) {
        console.error('Error updating referral:', error);
        alert('Error updating referral. Please try again.');
    }
}

async function handleAddCounsellor(event) {
    event.preventDefault();

    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    try {
        const response = await fetch('/api/admin/counsellors', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            alert('Counsellor added successfully!');
            closeModal('addCounsellorModal');
            event.target.reset();
            loadCounsellors();
        } else {
            alert(`Error: ${result.error}`);
        }
    } catch (error) {
        console.error('Error adding counsellor:', error);
        alert('Error adding counsellor. Please try again.');
    }
}

function showAddUserModal() {
    // Populate counsellor dropdown
    fetch('/api/admin/counsellors')
        .then(response => response.json())
        .then(counsellors => {
            const select = document.getElementById('new-counsellor');
            if (select) {
                select.innerHTML = '<option value="">Select Counsellor</option>';
                counsellors.forEach(c => {
                    const option = document.createElement('option');
                    option.value = c.id;
                    option.textContent = c.name;
                    select.appendChild(option);
                });
            }
        })
        .catch(error => console.error('Error loading counsellors for dropdown:', error));

    document.getElementById('addUserModal').style.display = 'block';
}

function showAddCounsellorModal() {
    document.getElementById('addCounsellorModal').style.display = 'block';
}

function editReferral(id, currentStatus, admissionAmount) {
    document.getElementById('edit-referral-id').value = id;
    document.getElementById('edit-status').value = currentStatus;
    document.getElementById('edit-admission-amount').value = admissionAmount;

    toggleAdmissionAmount();
    document.getElementById('editReferralModal').style.display = 'block';
}

function toggleAdmissionAmount() {
    const status = document.getElementById('edit-status').value;
    const admissionAmountGroup = document.getElementById('admission-amount-group');

    if (status === 'Converted') {
        admissionAmountGroup.style.display = 'block';
        document.getElementById('edit-admission-amount').required = true;
    } else {
        admissionAmountGroup.style.display = 'none';
        document.getElementById('edit-admission-amount').required = false;
    }
}

async function editUserPoints(username, currentPoints) {
    const newPoints = prompt(`Edit points for ${username} (current: ${currentPoints}):`, currentPoints);

    if (newPoints !== null && !isNaN(newPoints)) {
        try {
            const response = await fetch('/api/admin/users', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: username,
                    points: parseInt(newPoints)
                })
            });

            const result = await response.json();

            if (response.ok) {
                alert('Points updated successfully!');
                loadUsers();
            } else {
                alert(`Error: ${result.error}`);
            }
        } catch (error) {
            console.error('Error updating points:', error);
            alert('Error updating points. Please try again.');
        }
    }
}

async function resetPassword(username) {
    const newPassword = prompt(`Enter new password for ${username}:`);

    if (newPassword) {
        if (newPassword.length < 8 || !/[A-Z]/.test(newPassword) || !/[a-zA-Z0-9]/.test(newPassword)) {
            alert('Password must be 8+ characters with at least 1 uppercase and alphanumeric');
            return;
        }

        try {
            const response = await fetch('/api/admin/users', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: username,
                    password: newPassword
                })
            });

            const result = await response.json();

            if (response.ok) {
                alert('Password reset successfully!');
            } else {
                alert(`Error: ${result.error}`);
            }
        } catch (error) {
            console.error('Error resetting password:', error);
            alert('Error resetting password. Please try again.');
        }
    }
}

async function deleteUser(username) {
    if (confirm(`Are you sure you want to delete user ${username}? This action cannot be undone.`)) {
        try {
            const response = await fetch('/api/admin/users', {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: username
                })
            });

            const result = await response.json();

            if (response.ok) {
                alert('User deleted successfully!');
                loadUsers();
            } else {
                alert(`Error: ${result.error}`);
            }
        } catch (error) {
            console.error('Error deleting user:', error);
            alert('Error deleting user. Please try again.');
        }
    }
}



async function deleteCounsellor(id) {
    if (confirm('Are you sure you want to delete this counsellor?')) {
        try {
            const response = await fetch('/api/admin/counsellors', {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ id: id })
            });

            if (response.ok) {
                alert('Counsellor deleted successfully!');
                loadCounsellors();
            } else {
                const result = await response.json();
                alert(`Error: ${result.error}`);
            }
        } catch (error) {
            console.error('Error deleting counsellor:', error);
            alert('Error deleting counsellor. Please try again.');
        }
    }
}

function downloadReport(reportType) {
    window.location.href = `/api/reports/${reportType}`;
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Close modal when clicking outside of it
window.onclick = function (event) {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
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

function showUploadUserCsvModal() {
    console.log('Opening upload modal');
    const modal = document.getElementById('uploadUserCsvModal');
    if (modal) {
        modal.style.display = 'block';
        document.getElementById('user-csv-results').innerHTML = '';
        document.getElementById('upload-user-csv-form').reset();
    } else {
        console.error('Upload modal not found');
    }
}

async function handleUserCsvUpload(event) {
    event.preventDefault();

    const formData = new FormData(event.target);
    const resultsDiv = document.getElementById('user-csv-results');

    try {
        resultsDiv.style.display = 'block';
        resultsDiv.className = '';
        resultsDiv.innerHTML = 'Processing CSV file...';

        const response = await fetch('/api/admin/upload/users', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            resultsDiv.className = 'success';
            let html = `<h4>Upload completed successfully!</h4>`;
            html += `<p>Successfully created: ${result.successful_imports} users</p>`;

            if (result.errors && result.errors.length > 0) {
                html += `<h5>Errors encountered:</h5><ul>`;
                result.errors.forEach(error => {
                    html += `<li>${error}</li>`;
                });
                html += `</ul>`;
            }

            resultsDiv.innerHTML = html;
            event.target.reset();

            // Reload users table
            loadUsers();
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

function downloadUserTemplate() {
    const csvContent = 'username,password,name,email,phone,counsellor_id\n' +
        'newuser1,Password123,New User One,user1@example.com,1234567890,\n' +
        'newuser2,Password123,New User Two,user2@example.com,0987654321,';

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.setAttribute('hidden', '');
    a.setAttribute('href', url);
    a.setAttribute('download', 'user_upload_template.csv');
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}