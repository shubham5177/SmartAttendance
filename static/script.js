let attendanceChart = null;
let trendChart = null;
let attendanceBarChart = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    setCurrentDate();
    loadStats();
    loadAttendance();
    loadEmployees();
    setupEventListeners();
    setupDateFilter();

    // Refresh data every 30 seconds
    setInterval(function() {
        loadStats();
        loadAttendance();
    }, 30000);
});

// Set current date
function setCurrentDate() {
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    const today = new Date();
    document.getElementById('currentDate').textContent = today.toLocaleDateString('en-US', options);

    // Set date filter to today
    const dateInput = document.getElementById('dateFilter');
    dateInput.value = today.toISOString().split('T')[0];
}

// Setup event listeners
function setupEventListeners() {
    // Mark attendance modal
    const markModal = document.getElementById('markAttendanceModal');
    markModal.addEventListener('show.bs.modal', function() {
        loadEmployeeDropdown();
    });
}

// Setup date filter
function setupDateFilter() {
    document.getElementById('dateFilter').addEventListener('change', function() {
        loadAttendance(this.value);
    });
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        // Update stat cards
        document.getElementById('totalEmployees').textContent = data.total_employees;
        document.getElementById('presentToday').textContent = data.present_today;
        document.getElementById('absentToday').textContent = data.absent_today;
        document.getElementById('attendancePercentage').textContent = data.attendance_percentage + '%';

        // Update charts
        updateAttendanceChart(data);
        updateTrendChart(data.trend);
        updateAttendanceBarChart(data.trend);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Update attendance pie chart
function updateAttendanceChart(data) {
    const ctx = document.getElementById('attendanceChart').getContext('2d');

    if (attendanceChart) {
        attendanceChart.destroy();
    }

    attendanceChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Present', 'Absent'],
            datasets: [{
                data: [data.present_today, data.absent_today],
                backgroundColor: ['#2ecc71', '#e74c3c'],
                borderColor: ['#27ae60', '#c0392b'],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: { size: 14, weight: '600' },
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.label || '';
                            if (label) label += ': ';
                            label += context.parsed + ' employees';
                            return label;
                        }
                    }
                }
            }
        }
    });
}

// Update trend chart
function updateTrendChart(trend) {
    const ctx = document.getElementById('trendChart').getContext('2d');

    if (trendChart) {
        trendChart.destroy();
    }

    const dates = trend.map(t => new Date(t.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
    const counts = trend.map(t => t.count);

    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Employees Present',
                data: counts,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 5,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        font: { size: 14, weight: '600' },
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleFont: { size: 14, weight: '600' },
                    bodyFont: { size: 13 },
                    cornerRadius: 6
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(0, 0, 0, 0.05)' },
                    ticks: { font: { size: 12 } }
                },
                x: {
                    grid: { display: false },
                    ticks: { font: { size: 12 } }
                }
            }
        }
    });
}

function updateAttendanceBarChart(trend) {
    const ctx = document.getElementById('attendanceBarChart').getContext('2d');

    if (attendanceBarChart) {
        attendanceBarChart.destroy();
    }

    const dates = trend.map(t => new Date(t.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
    const counts = trend.map(t => t.count);

    attendanceBarChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: dates,
            datasets: [{
                label: 'Present',
                data: counts,
                backgroundColor: 'rgba(54, 162, 235, 0.7)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.dataset.label}: ${context.parsed.y} attendees`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(0, 0, 0, 0.05)' },
                    ticks: { font: { size: 12 } }
                },
                x: {
                    grid: { display: false },
                    ticks: { font: { size: 12 } }
                }
            }
        }
    });
}

// Load attendance records
async function loadAttendance(date = null) {
    try {
        if (!date) {
            date = document.getElementById('dateFilter').value;
        }

        const response = await fetch(`/api/attendance?date=${date}`);
        const records = await response.json();

        const tbody = document.getElementById('attendanceTable');

        if (records.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted py-4">No attendance records for this date</td></tr>';
            return;
        }

        tbody.innerHTML = records.map((record, index) => `
            <tr>
                <td><strong>${index + 1}</strong></td>
                <td>
                    <i class="bi bi-person-circle"></i> ${record.name}
                </td>
                <td>${record.time}</td>
                <td><small class="text-muted">${record.timestamp}</small></td>
                <td>
                    <span class="badge bg-success">
                        <i class="bi bi-check-circle"></i> ${record.status}
                    </span>
                </td>
                <td>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteAttendanceRecord(${record.id})">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading attendance:', error);
    }
}

// Load employees for dropdown
async function loadEmployeeDropdown() {
    try {
        const response = await fetch('/api/employees');
        const employees = await response.json();

        const select = document.getElementById('employeeSelect');
        select.innerHTML = '<option value="">-- Select Employee --</option>';

        employees.forEach(emp => {
            if (emp.status === 'Active') {
                select.innerHTML += `<option value="${emp.name}">${emp.name}</option>`;
            }
        });
    } catch (error) {
        console.error('Error loading employees:', error);
    }
}

// Load employees list
async function loadEmployees() {
    try {
        const response = await fetch('/api/employees');
        const employees = await response.json();

        const list = document.getElementById('employeeList');

        if (employees.length === 0) {
            list.innerHTML = '<div class="text-center p-3 text-muted">No employees added</div>';
            return;
        }

        list.innerHTML = employees.map(emp => {
            const statusClass = emp.status === 'Active' ? 'text-success' : 'text-danger';
            const statusIcon = emp.status === 'Active' ? 'check-circle-fill' : 'x-circle-fill';

            return `
                <div class="list-group-item">
                    <div class="d-flex justify-content-between align-items-center">
                        <div class="flex-grow-1">
                            <p class="mb-0 fw-600">
                                <i class="bi bi-person-fill"></i> ${emp.name}
                            </p>
                            <small class="text-muted">#${emp.id} - <span class="${statusClass}">${emp.status}</span></small>
                        </div>
                        <div class="btn-group btn-group-sm">
                            <button class="btn btn-outline-warning" onclick="openEditEmployee(${emp.id}, '${emp.name}', '${emp.status}')" title="Edit">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-outline-danger" onclick="deleteEmployee(${emp.id}, '${emp.name}')" title="Delete">
                                <i class="bi bi-trash"></i>
                            </button>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading employees:', error);
    }
}

// Submit mark attendance
async function submitMarkAttendance() {
    const selectName = document.getElementById('employeeSelect').value;
    const directName = document.getElementById('directEmployeeName').value.trim();
    const name = directName || selectName;
    const alertDiv = document.getElementById('alertMessage');

    if (!name) {
        alertDiv.innerHTML = '<div class="alert alert-warning">Please select or enter an employee name</div>';
        return;
    }

    try {
        const response = await fetch('/api/mark-attendance', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: name })
        });

        const data = await response.json();

        if (data.success) {
            alertDiv.innerHTML = '<div class="alert alert-success"><i class="bi bi-check-circle"></i> ' + data.message + '</div>';
            setTimeout(() => {
                bootstrap.Modal.getInstance(document.getElementById('markAttendanceModal')).hide();
                alertDiv.innerHTML = '';
                loadStats();
                loadAttendance();
                document.getElementById('employeeSelect').value = '';
            }, 1500);
        } else {
            alertDiv.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-circle"></i> ' + data.message + '</div>';
        }
    } catch (error) {
        alertDiv.innerHTML = '<div class="alert alert-danger">Error marking attendance</div>';
        console.error('Error:', error);
    }
}

// Submit add employee
async function submitAddEmployee() {
    const name = document.getElementById('newEmployeeName').value;
    const alertDiv = document.getElementById('addEmpAlert');

    if (!name.trim()) {
        alertDiv.innerHTML = '<div class="alert alert-warning">Please enter employee name</div>';
        return;
    }

    try {
        const response = await fetch('/api/add-employee', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: name })
        });

        const data = await response.json();

        if (data.success) {
            alertDiv.innerHTML = '<div class="alert alert-success"><i class="bi bi-check-circle"></i> ' + data.message + '</div>';
            setTimeout(() => {
                bootstrap.Modal.getInstance(document.getElementById('addEmployeeModal')).hide();
                alertDiv.innerHTML = '';
                document.getElementById('newEmployeeName').value = '';
                loadEmployees();
                loadStats();
            }, 1500);
        } else {
            alertDiv.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-circle"></i> ' + data.message + '</div>';
        }
    } catch (error) {
        alertDiv.innerHTML = '<div class="alert alert-danger">Error adding employee</div>';
        console.error('Error:', error);
    }
}

// Open edit employee modal
function openEditEmployee(id, name, status) {
    document.getElementById('editEmployeeId').value = id;
    document.getElementById('editEmployeeName').value = name;
    document.getElementById('editEmployeeStatus').value = status;
    document.getElementById('editEmpAlert').innerHTML = '';

    const modal = new bootstrap.Modal(document.getElementById('editEmployeeModal'));
    modal.show();
}

// Submit edit employee
async function submitEditEmployee() {
    const id = document.getElementById('editEmployeeId').value;
    const name = document.getElementById('editEmployeeName').value.trim();
    const status = document.getElementById('editEmployeeStatus').value;
    const alertDiv = document.getElementById('editEmpAlert');

    if (!name) {
        alertDiv.innerHTML = '<div class="alert alert-warning">Please enter employee name</div>';
        return;
    }

    try {
        const response = await fetch(`/api/edit-employee/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: name, status: status })
        });

        const data = await response.json();

        if (data.success) {
            alertDiv.innerHTML = '<div class="alert alert-success"><i class="bi bi-check-circle"></i> ' + data.message + '</div>';
            setTimeout(() => {
                bootstrap.Modal.getInstance(document.getElementById('editEmployeeModal')).hide();
                alertDiv.innerHTML = '';
                loadEmployees();
                loadStats();
                loadAttendance();
            }, 1500);
        } else {
            alertDiv.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-circle"></i> ' + data.message + '</div>';
        }
    } catch (error) {
        alertDiv.innerHTML = '<div class="alert alert-danger">Error updating employee</div>';
        console.error('Error:', error);
    }
}

// Delete employee
async function deleteEmployee(id, name) {
    if (!confirm(`Are you sure you want to delete ${name}? All attendance records for this employee will also be deleted.`)) {
        return;
    }

    try {
        const response = await fetch(`/api/delete-employee/${id}`, { method: 'DELETE' });
        const data = await response.json();

        if (data.success) {
            loadEmployees();
            loadStats();
            loadAttendance();
            showNotification(data.message, 'success');
        } else {
            showNotification(data.message, 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error deleting employee', 'danger');
    }
}

// Delete attendance record
async function deleteAttendanceRecord(recordId) {
    if (!confirm('Are you sure you want to delete this record?')) return;

    try {
        const response = await fetch(`/api/delete-record/${recordId}`, { method: 'DELETE' });
        const data = await response.json();

        if (data.success) {
            loadAttendance();
            loadStats();
            showNotification('Record deleted successfully', 'success');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error deleting record', 'danger');
    }
}

// Export attendance to CSV
function exportAttendance() {
    const date = document.getElementById('dateFilter').value;
    const link = document.createElement('a');
    link.href = `/api/export-attendance?date=${date}`;
    link.download = `attendance_${date}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    showNotification('Attendance data exported successfully', 'success');
}

// Show notification
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} position-fixed top-0 start-50 translate-middle-x mt-3`;
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        <i class="bi bi-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
        ${message}
    `;

    document.body.appendChild(alertDiv);

    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + M: Open mark attendance modal
    if ((event.ctrlKey || event.metaKey) && event.key === 'm') {
        event.preventDefault();
        const modal = new bootstrap.Modal(document.getElementById('markAttendanceModal'));
        modal.show();
    }

    // Ctrl/Cmd + E: Export attendance
    if ((event.ctrlKey || event.metaKey) && event.key === 'e') {
        event.preventDefault();
        exportAttendance();
    }
});