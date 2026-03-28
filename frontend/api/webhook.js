/**
 * BOA-Tracker API Proxy - Webhook
 * Proxy to backend /webhook/plaid endpoint
 */

export default async function handler(req, res) {
    // Get backend URL from environment
    const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';
    
    try {
        // Forward request to backend
        const response = await fetch(`${BACKEND_URL}/webhook/plaid`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: req.body,
        });
        
        const data = await response.json();
        
        // Return response
        res.status(response.status).json(data);
    } catch (error) {
        console.error('Webhook proxy error:', error);
        res.status(500).json({ error: 'Failed to process webhook' });
    }
}
