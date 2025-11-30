// Diary Functionality

let currentUser = null;

// Initialize diary page
async function initDiaryPage() {
    currentUser = await redirectIfNotAuthenticated();
    
    if (currentUser) {
        document.getElementById('username-display').textContent = currentUser.username;
        await loadBehavioralStats();
    }
    
    // Start behavioral tracking on the content textarea
    behavioralTracker.startTracking('entry-content');
    
    // Also track title field
    const titleField = document.getElementById('entry-title');
    if (titleField) {
        titleField.addEventListener('keydown', behavioralTracker.handleKeyDown.bind(behavioralTracker));
        titleField.addEventListener('keyup', behavioralTracker.handleKeyUp.bind(behavioralTracker));
    }
}

// Check behavioral authentication with ML model
async function checkBehavioralAuthentication(behavioralData) {
    try {
        console.log('🔐 Checking behavioral authentication...');
        
        const response = await apiFetch(API_ENDPOINTS.authenticateBehavior, {
            method: 'POST',
            body: JSON.stringify({
                keystroke_data: behavioralData.keystroke_data,
                mouse_data: behavioralData.mouse_data
            })
        });
        
        if (!response.ok) {
            console.warn('ML authentication endpoint failed');
            return null;
        }
        
        const result = await response.json();
        
        console.log('🔐 ML Authentication Result:');
        console.log(`   Authenticated: ${result.authenticated}`);
        console.log(`   Confidence: ${result.confidence?.toFixed(1)}%`);
        console.log(`   Method: ${result.method}`);
        
        // Show confidence indicator (optional - can be expanded)
        if (result.confidence !== undefined) {
            const confidenceLevel = result.confidence >= 80 ? 'HIGH' : 
                                   result.confidence >= 60 ? 'MEDIUM' : 'LOW';
            console.log(`   Level: ${confidenceLevel}`);
            
            // Optionally show warning if confidence is low
            if (result.confidence < 60) {
                console.warn('⚠️  Low authentication confidence detected!');
                // Could show UI warning here
            }
        }
        
        return result;
        
    } catch (error) {
        console.error('ML authentication error:', error);
        return null;
    }
}

// Save diary entry
async function saveDiaryEntry(event) {
    event.preventDefault();
    
    const title = document.getElementById('entry-title').value.trim();
    const content = document.getElementById('entry-content').value.trim();
    const saveButton = document.getElementById('save-button');
    const statusDiv = document.getElementById('status-message');
    
    // Validate input
    if (!title || !content) {
        showStatus('Please fill in both title and content', 'error');
        return;
    }
    
    // Check if we have behavioral data
    const behavioralData = behavioralTracker.getData();
    if (behavioralData.keystroke_count < 10) {
        showStatus('Please type more to collect behavioral data', 'warning');
        return;
    }
    
    saveButton.disabled = true;
    saveButton.textContent = 'Saving...';
    
    try {
        // First, save the diary entry
        const entryResponse = await apiFetch(API_ENDPOINTS.entries, {
            method: 'POST',
            body: JSON.stringify({ title, content })
        });
        
        if (!entryResponse.ok) {
            throw new Error('Failed to save entry');
        }
        
        const entryData = await entryResponse.json();
        const entryId = entryData.entry.id;
        
        // Then, save the behavioral data
        behavioralData.entry_id = entryId;
        
        const behavioralResponse = await apiFetch(API_ENDPOINTS.behavioralData, {
            method: 'POST',
            body: JSON.stringify(behavioralData)
        });
        
        if (!behavioralResponse.ok) {
            console.warn('Behavioral data save failed, but entry was saved');
        }
        
        // Call ML Authentication
        await checkBehavioralAuthentication(behavioralData);
        
        // Show success message
        showStatus('Entry saved successfully! 🎉', 'success');
        
        // Update stats
        await loadBehavioralStats();
        
        // Clear form
        document.getElementById('entry-title').value = '';
        document.getElementById('entry-content').value = '';
        
        // Reset behavioral tracker for next entry
        behavioralTracker.reset();
        
        // Re-enable button
        saveButton.disabled = false;
        saveButton.textContent = 'Save Entry';
        
    } catch (error) {
        console.error('Save failed:', error);
        showStatus('Failed to save entry. Please try again.', 'error');
        saveButton.disabled = false;
        saveButton.textContent = 'Save Entry';
    }
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('status-message');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    statusDiv.style.display = 'block';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        statusDiv.style.display = 'none';
    }, 5000);
}

// Load behavioral stats
async function loadBehavioralStats() {
    try {
        const response = await apiFetch(API_ENDPOINTS.behavioralStats);
        if (response.ok) {
            const data = await response.json();
            updateStatsDisplay(data);
        }
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Update stats display
function updateStatsDisplay(stats) {
    const statsDiv = document.getElementById('behavioral-stats');
    const progressBar = document.getElementById('data-progress-bar');
    const progressText = document.getElementById('data-progress-text');
    
    if (statsDiv) {
        const progress = Math.min((stats.total_sessions / 14) * 100, 100);
        
        if (progressBar) {
            progressBar.style.width = `${progress}%`;
        }
        
        if (progressText) {
            progressText.textContent = `${stats.total_sessions}/14 entries collected`;
        }
        
        // Show message when data is sufficient
        if (stats.data_sufficient) {
            const sufficientMsg = document.getElementById('data-sufficient-message');
            if (sufficientMsg) {
                sufficientMsg.style.display = 'block';
            }
        }
    }
}

// Update current session stats (real-time)
function updateCurrentSessionStats() {
    const stats = behavioralTracker.getStats();
    const currentStatsDiv = document.getElementById('current-session-stats');
    
    if (currentStatsDiv) {
        currentStatsDiv.innerHTML = `
            <small>
                Keystrokes: ${stats.keystroke_count} | 
                Mouse events: ${stats.mouse_event_count} | 
                Duration: ${Math.floor(stats.session_duration)}s
            </small>
        `;
    }
}

// Update stats every 2 seconds
setInterval(updateCurrentSessionStats, 2000);

// Initialize view entries page
async function initViewEntriesPage() {
    currentUser = await redirectIfNotAuthenticated();
    
    if (currentUser) {
        document.getElementById('username-display').textContent = currentUser.username;
        await loadEntries();
    }
}

// Load all entries
async function loadEntries() {
    const entriesContainer = document.getElementById('entries-container');
    const loadingDiv = document.getElementById('loading');
    
    try {
        const response = await apiFetch(API_ENDPOINTS.entries);
        
        if (!response.ok) {
            throw new Error('Failed to load entries');
        }
        
        const data = await response.json();
        const entries = data.entries;
        
        loadingDiv.style.display = 'none';
        
        if (entries.length === 0) {
            entriesContainer.innerHTML = '<p class="no-entries">No entries yet. Start writing your first diary entry!</p>';
            return;
        }
        
        entriesContainer.innerHTML = '';
        
        entries.forEach(entry => {
            const entryCard = createEntryCard(entry);
            entriesContainer.appendChild(entryCard);
        });
        
    } catch (error) {
        console.error('Failed to load entries:', error);
        loadingDiv.style.display = 'none';
        entriesContainer.innerHTML = '<p class="error">Failed to load entries. Please try again.</p>';
    }
}

// Create entry card HTML
function createEntryCard(entry) {
    const card = document.createElement('div');
    card.className = 'entry-card';
    
    const date = new Date(entry.created_at);
    const formattedDate = date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
    
    card.innerHTML = `
        <div class="entry-header">
            <h3>${escapeHtml(entry.title)}</h3>
            <span class="entry-date">${formattedDate}</span>
        </div>
        <div class="entry-content-preview">
            ${escapeHtml(entry.content.substring(0, 200))}${entry.content.length > 200 ? '...' : ''}
        </div>
        <div class="entry-actions">
            <button onclick="deleteEntry(${entry.id})" class="btn-delete">Delete</button>
        </div>
    `;
    
    return card;
}

// Delete entry
async function deleteEntry(entryId) {
    if (!confirm('Are you sure you want to delete this entry?')) {
        return;
    }
    
    try {
        const response = await apiFetch(API_ENDPOINTS.deleteEntry(entryId), {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showStatus('Entry deleted successfully', 'success');
            await loadEntries();
        } else {
            throw new Error('Failed to delete entry');
        }
    } catch (error) {
        console.error('Delete failed:', error);
        showStatus('Failed to delete entry', 'error');
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}