/**
 * BOA-Tracker API Proxy - Budget
 * Proxy to backend /api/budget endpoint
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
        console.error('Budget proxy error:', error);
        res.status(500).json({ error: 'Failed to fetch budget' });
    }
}
