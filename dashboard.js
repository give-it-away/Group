const express = require('express');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();
const http = require('http');
const socketIo = require('socket.io');

const app = express();
const server = http.createServer(app);
const io = socketIo(server);

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static('public'));
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Database connection
const db = new sqlite3.Database('group_bot.db');

// Helper function to get database stats
function getStats(callback) {
    const stats = {};
    
    // Get total groups
    db.get("SELECT COUNT(*) as count FROM groups", (err, row) => {
        if (err) return callback(err);
        stats.totalGroups = row.count;
        
        // Get total warnings
        db.get("SELECT COUNT(*) as count FROM warnings", (err, row) => {
            if (err) return callback(err);
            stats.totalWarnings = row.count;
            
            // Get total notes
            db.get("SELECT COUNT(*) as count FROM notes", (err, row) => {
                if (err) return callback(err);
                stats.totalNotes = row.count;
                
                // Get total filters
                db.get("SELECT COUNT(*) as count FROM filters", (err, row) => {
                    if (err) return callback(err);
                    stats.totalFilters = row.count;
                    
                    // Get recent admin actions
                    db.all("SELECT * FROM admin_logs ORDER BY timestamp DESC LIMIT 10", (err, rows) => {
                        if (err) return callback(err);
                        stats.recentActions = rows;
                        
                        callback(null, stats);
                    });
                });
            });
        });
    });
}

// Routes
app.get('/', (req, res) => {
    getStats((err, stats) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('dashboard', { stats });
    });
});

app.get('/groups', (req, res) => {
    db.all("SELECT * FROM groups", (err, rows) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('groups', { groups: rows });
    });
});

app.get('/warnings', (req, res) => {
    db.all(`
        SELECT w.*, g.chat_id as group_name 
        FROM warnings w 
        LEFT JOIN groups g ON w.group_id = g.chat_id 
        ORDER BY w.warned_at DESC
    `, (err, rows) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('warnings', { warnings: rows });
    });
});

app.get('/notes', (req, res) => {
    db.all("SELECT * FROM notes ORDER BY created_at DESC", (err, rows) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('notes', { notes: rows });
    });
});

app.get('/filters', (req, res) => {
    db.all("SELECT * FROM filters ORDER BY created_at DESC", (err, rows) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('filters', { filters: rows });
    });
});

app.get('/logs', (req, res) => {
    db.all("SELECT * FROM admin_logs ORDER BY timestamp DESC LIMIT 100", (err, rows) => {
        if (err) {
            console.error('Database error:', err);
            return res.status(500).send('Database error');
        }
        res.render('logs', { logs: rows });
    });
});

// API endpoints for real-time updates
app.get('/api/stats', (req, res) => {
    getStats((err, stats) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json(stats);
    });
});

app.get('/api/recent-actions', (req, res) => {
    db.all("SELECT * FROM admin_logs ORDER BY timestamp DESC LIMIT 5", (err, rows) => {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json(rows);
    });
});

// Delete endpoints
app.delete('/api/warnings/:id', (req, res) => {
    const { id } = req.params;
    db.run("DELETE FROM warnings WHERE id = ?", [id], function(err) {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json({ success: true, changes: this.changes });
    });
});

app.delete('/api/notes/:id', (req, res) => {
    const { id } = req.params;
    db.run("DELETE FROM notes WHERE id = ?", [id], function(err) {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json({ success: true, changes: this.changes });
    });
});

app.delete('/api/filters/:id', (req, res) => {
    const { id } = req.params;
    db.run("DELETE FROM filters WHERE id = ?", [id], function(err) {
        if (err) {
            return res.status(500).json({ error: 'Database error' });
        }
        res.json({ success: true, changes: this.changes });
    });
});

// Group settings update
app.put('/api/groups/:chatId', (req, res) => {
    const { chatId } = req.params;
    const { welcome_message, rules, clean_mode } = req.body;
    
    db.run(
        "UPDATE groups SET welcome_message = ?, rules = ?, clean_mode = ? WHERE chat_id = ?",
        [welcome_message, rules, clean_mode ? 1 : 0, chatId],
        function(err) {
            if (err) {
                return res.status(500).json({ error: 'Database error' });
            }
            res.json({ success: true, changes: this.changes });
        }
    );
});

// Socket.IO for real-time updates
io.on('connection', (socket) => {
    console.log('Dashboard client connected');
    
    // Send initial stats
    getStats((err, stats) => {
        if (!err) {
            socket.emit('stats-update', stats);
        }
    });
    
    socket.on('disconnect', () => {
        console.log('Dashboard client disconnected');
    });
});

// Start server
const PORT = process.env.PORT || 5000;
server.listen(PORT, '0.0.0.0', () => {
    console.log(`Admin Dashboard running on http://0.0.0.0:${PORT}`);
});

module.exports = { app, io };