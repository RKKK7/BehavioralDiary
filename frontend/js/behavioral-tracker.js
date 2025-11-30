// Behavioral Biometrics Tracker
// This captures keystroke dynamics and mouse movements

class BehavioralTracker {
    constructor() {
        this.keystrokeData = [];
        this.mouseData = [];
        this.sessionId = this.generateSessionId();
        this.sessionStartTime = Date.now();
        this.lastKeyTime = 0;
        this.isTracking = false;
    }
    
    generateSessionId() {
        return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    }
    
    startTracking(elementId) {
        if (this.isTracking) return;
        
        const element = document.getElementById(elementId);
        if (!element) {
            console.error(`Element with id '${elementId}' not found`);
            return;
        }
        
        this.isTracking = true;
        console.log('🎯 Behavioral tracking started');
        
        // Track keystrokes
        element.addEventListener('keydown', this.handleKeyDown.bind(this));
        element.addEventListener('keyup', this.handleKeyUp.bind(this));
        
        // Track mouse movements (on the whole document for better data)
        document.addEventListener('mousemove', this.handleMouseMove.bind(this));
        
        // Track mouse clicks
        document.addEventListener('click', this.handleMouseClick.bind(this));
    }
    
    stopTracking() {
        this.isTracking = false;
        console.log('🛑 Behavioral tracking stopped');
    }
    
    handleKeyDown(event) {
        const timestamp = Date.now();
        const key = event.key;
        
        // Calculate interval from last key
        const interval = this.lastKeyTime ? timestamp - this.lastKeyTime : 0;
        
        // Store key press data
        this.keystrokeData.push({
            key: key.length === 1 ? key : '[SPECIAL]', // Don't store special key names for privacy
            timestamp: timestamp,
            interval: interval,
            keyDownTime: timestamp,
            type: 'keydown'
        });
        
        this.lastKeyTime = timestamp;
    }
    
    handleKeyUp(event) {
        const timestamp = Date.now();
        const key = event.key;
        
        // Find the matching keydown event
        const keyDownEvent = [...this.keystrokeData].reverse().find(
            e => e.key === (key.length === 1 ? key : '[SPECIAL]') && e.type === 'keydown' && !e.holdTime
        );
        
        if (keyDownEvent) {
            // Calculate hold time (dwell time)
            const holdTime = timestamp - keyDownEvent.keyDownTime;
            keyDownEvent.holdTime = holdTime;
        }
    }
    
    handleMouseMove(event) {
        const timestamp = Date.now();
        
        // Sample mouse movements (not every single movement to avoid too much data)
        // Only record every 100ms to keep data manageable
        if (this.mouseData.length === 0 || timestamp - this.mouseData[this.mouseData.length - 1].timestamp > 100) {
            this.mouseData.push({
                x: event.clientX,
                y: event.clientY,
                timestamp: timestamp,
                type: 'move'
            });
        }
    }
    
    handleMouseClick(event) {
        const timestamp = Date.now();
        
        this.mouseData.push({
            x: event.clientX,
            y: event.clientY,
            timestamp: timestamp,
            type: 'click'
        });
    }
    
    getData() {
        const sessionDuration = (Date.now() - this.sessionStartTime) / 1000; // in seconds
        
        return {
            session_id: this.sessionId,
            keystroke_data: JSON.stringify(this.keystrokeData),
            mouse_data: JSON.stringify(this.mouseData),
            session_duration: sessionDuration,
            keystroke_count: this.keystrokeData.length,
            mouse_event_count: this.mouseData.length
        };
    }
    
    reset() {
        this.keystrokeData = [];
        this.mouseData = [];
        this.sessionId = this.generateSessionId();
        this.sessionStartTime = Date.now();
        this.lastKeyTime = 0;
        console.log('🔄 Behavioral tracker reset');
    }
    
    getStats() {
        return {
            keystroke_count: this.keystrokeData.length,
            mouse_event_count: this.mouseData.length,
            session_duration: (Date.now() - this.sessionStartTime) / 1000
        };
    }
}

// Create global tracker instance
const behavioralTracker = new BehavioralTracker();
