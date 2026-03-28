/**
 * BOA-Tracker API Proxy - Subscriptions
 * Proxy to backend /api/subscriptions endpoint
 */

export default async function handler(req, res) {
    const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';
    
    try {
        const url = new URL(req.url, BACKEND_URL);
        const response = await fetch(url.toString(), {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
        });
        
        const data = await response.json();
        res.status(response.status).json(data);
    } catch (error) {
        console.error('Subscriptions proxy error:', error);
        res.status(500).json({ error: 'Failed to fetch subscriptions' });
    }
}
